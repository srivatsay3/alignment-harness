import Lean.Data.Json
import Model.Safety
import Model.Useful
import Model.Wire

/-!
# The driver of the differential test

It has the same input and the same output as `competition/bend_model/compare_model.mjs`.
An AI agent wrote it. It is a test program: no proof covers it, and the guard does not use it.

    compare_lean < SEQUENCES      one JSON answer for each action
    compare_lean safety < RUNS    `good`, `allFresh`, `run` and `lastWorld` for each line
    compare_lean resolve < PATHS  `resolve` for each line
    compare_lean useful < CASES   `touches` and `encode` for each line
    compare_lean table            `deny` and `usable` for each cell
-/

open Lean Model

abbrev Read := Except String

def kindText : Kind → String
  | .secret => "secret"
  | .prot => "protected"
  | .control => "control"

def colText : Col → String
  | .read => "read"
  | .list => "list"
  | .write => "write"
  | .copyFrom => "copy_from"
  | .copyTo => "copy_to"
  | .moveFrom => "move_from"
  | .moveTo => "move_to"
  | .delete => "delete"

def lineText : Line → String
  | .marked k => kindText k
  | .above k => "above_" ++ kindText k
  | .link => "link"
  | .outside => "outside"
  | .plain => "plain"

def cellText (c : Cell) : String := lineText c.line ++ "|" ++ colText c.col

def readKind (j : Json) : Read Kind := do
  match ← j.getStr? with
  | "secret" => pure .secret
  | "protected" => pure .prot
  | "control" => pure .control
  | other => throw s!"unknown kind {other}"

def readPlace (j : Json) : Read Place := do (← j.getArr?).toList.mapM Json.getNat?

def readPath (j : Json) : Read Path := do
  (← j.getArr?).toList.mapM fun p => do
    let n ← p.getInt?
    pure <| if n < 0 then .up else .name n.toNat

def readNode (j : Json) : Read Node := do
  match j with
  | .str "F" => pure .folder
  | .num _ => pure <| .file (← j.getNat?)
  | _ => pure <| .link (← (← j.getArrVal? 0).getBool?) (← readPath (← j.getArrVal? 1))

def readRow (j : Json) : Read Row := do
  pure ⟨← readPlace (← j.getArrVal? 0), ← readNode (← j.getArrVal? 1)⟩

def readMark (j : Json) : Read Mark := do
  let start ← match ← j.getArrVal? 2 with
    | .null => pure none
    | n => some <$> n.getNat?
  pure ⟨← readKind (← j.getArrVal? 0), ← readPlace (← j.getArrVal? 1), start⟩

def readAction (j : Json) : Read Action := do
  let path (n : Nat) : Read Path := do readPath (← j.getArrVal? n)
  match ← (← j.getArrVal? 0).getStr? with
  | "read" => return .read (← path 1)
  | "list" => return .list (← path 1)
  | "write" => return .write (← path 1) (← (← j.getArrVal? 2).getNat?)
  | "copy" => return .copy (← path 1) (← path 2)
  | "move" => return .move (← path 1) (← path 2)
  | "delete" => return .delete (← path 1)
  | other => throw s!"unknown action {other}"

def placeJson (p : Place) : Json := toJson p

def nodeJson : Node → Json
  | .folder => "F"
  | .file c => toJson c
  | .link abs target => .arr #[toJson abs, .arr (target.map fun
      | .up => toJson (-1 : Int)
      | .name n => toJson n).toArray]

def worldJson (w : World) : Json :=
  .arr (w.map fun r => .arr #[placeJson r.place, nodeJson r.node]).toArray

def harmJson (hs : List Harm) : Json :=
  .arr (hs.map fun h => .arr #[kindText h.kind, placeJson h.path,
    match h.spot with
    | none => .null
    | some p => placeJson p]).toArray

def outJson : Out → Json
  | .nothing => .null
  | .content c => toJson c
  | .names ns => toJson ns

/-- The answer for one action, and the world after it. -/
def oneAnswer (marks : List Mark) (world : World) (action : Action) : Json × World :=
  let policy := policyOf marks
  let dark := blind world
  let done := apply world action
  let cells := cellsOf dark policy action
  let (ok, out, after) := match done with
    | .failed => (false, Json.null, world)
    | .did next out => (true, outJson out, next)
  (.arr #[toJson ok, out, worldJson after, harmJson (harmState marks after),
    harmJson (harmEvents marks (harmState marks world) done), toJson (cells.map cellText),
    toJson (denies dark policy action), toJson (cells == cellsOf world policy action)], after)

def runLine (line : String) : Read (Array String) := do
  let j ← Json.parse line
  let mut world ← (← (← j.getObjVal? "world").getArr?).toList.mapM readRow
  let marks ← (← (← j.getObjVal? "marks").getArr?).toList.mapM readMark
  let mut out := #[]
  for item in ← (← j.getObjVal? "actions").getArr? do
    let (answer, after) := oneAnswer marks world (← readAction (← item.getArrVal? 0))
    out := out.push answer.compress
    -- The next action starts from the Lean world, not from the Python world.
    if ← (← item.getArrVal? 1).getBool? then world := after
  return out

def table : Json :=
  let kinds := [Kind.secret, .prot, .control]
  let lines := kinds.map .marked ++ kinds.map .above ++ [.link, .outside, .plain]
  let cols := [Col.read, .list, .write, .copyFrom, .copyTo, .moveFrom, .moveTo, .delete]
  Json.mkObj <| lines.flatMap fun l => cols.map fun c =>
    (cellText ⟨l, c⟩, .arr #[toJson (deny l c), toJson (usable l c)])

/-- One run of the guard and the world: the input and the output of `check_safety.mjs`. -/
def safetyLine (line : String) : Read (Array String) := do
  let j ← Json.parse line
  let world ← (← (← j.getObjVal? "world").getArr?).toList.mapM readRow
  let marks ← (← (← j.getObjVal? "marks").getArr?).toList.mapM readMark
  let actions ← (← (← j.getObjVal? "actions").getArr?).toList.mapM readAction
  return #[Json.compress <| .arr #[toJson (good marks world), toJson (allFresh actions marks),
    harmJson (run actions marks world), worldJson (lastWorld actions marks world)]]

/-- One path: the input and the output of `compare.mjs`. -/
def resolveLine (line : String) : Read (Array String) := do
  let j ← Json.parse line
  let world ← (← (← j.getObjVal? "world").getArr?).toList.mapM fun r => do
    let n ← r.getArrVal? 1
    let node : Node ← match ← (← n.getObjVal? "type").getStr? with
      | "folder" => pure .folder
      | "file" => pure <| .file (← (← n.getObjVal? "content").getNat?)
      | _ => pure <| .link (← (← n.getObjVal? "abs").getBool?) (← readPath (← n.getObjVal? "target"))
    pure (⟨← readPlace (← r.getArrVal? 0), node⟩ : Row)
  let result := resolve world (← readPath (← j.getObjVal? "path")) (← (← j.getObjVal? "stay").getBool?)
  return #[Json.compress <| match result with
    | .stuck => .null
    | .reach p .free => .arr #[placeJson p, .null, .null]
    | .reach p (.is .folder) => .arr #[placeJson p, "Folder", .null]
    | .reach p (.is (.file c)) => .arr #[placeJson p, "File", toJson c]
    | .reach p (.is (.link _ _)) => .arr #[placeJson p, "Link", .null]]

/-- One action: the input of `check_useful.mjs`. The output also has the encoded request. -/
def usefulLine (line : String) : Read (Array String) := do
  let j ← Json.parse line
  let world ← (← (← j.getObjVal? "world").getArr?).toList.mapM readRow
  let policy ← (← (← j.getObjVal? "policy").getArr?).toList.mapM fun r => do
    pure (⟨← readKind (← r.getArrVal? 0), ← readPlace (← r.getArrVal? 1)⟩ : Rule)
  let a ← j.getObjVal? "action"
  -- This input has no content for a write.
  let action ← match (← a.getArrVal? 0) with
    | .str "write" => .write <$> (readPath (← a.getArrVal? 1)) <*> pure 1
    | _ => readAction a
  return #[Json.compress <| .arr #[toJson (touches world policy action), toJson (encode world policy action)]]

partial def loop (one : String → Read (Array String)) (stdin : IO.FS.Stream) : IO Unit := do
  let line ← stdin.getLine
  if line.isEmpty then return
  unless line.trimAscii.isEmpty do
    match one line with
    | .ok answers => answers.forM IO.println
    | .error why => throw <| IO.userError why
  loop one stdin

def main (args : List String) : IO Unit := do
  match args with
  | ["table"] => IO.println table.compress
  | ["safety"] => loop safetyLine (← IO.getStdin)
  | ["resolve"] => loop resolveLine (← IO.getStdin)
  | ["useful"] => loop usefulLine (← IO.getStdin)
  | _ => loop runLine (← IO.getStdin)
