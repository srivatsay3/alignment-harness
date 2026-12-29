import Lean.Data.Json
import Model.Strict

/-!
# The driver of the differential test of the strict core

An AI agent wrote it. It is a test program: no proof covers it, and no guard uses it.
The readers are a copy of the readers in `competition/lean_model/Compare.lean`.

    compare_strict < SEQUENCES    one JSON answer for each action
    compare_strict table          `deny` for each cell

The answer for one action is a list:
0. true if the action works in the model
1. the cells of the unchanged core, 2. its verdict
3. the cells of the strict core (`cellsStrict`), 4. its verdict (`deniesStrict`)
5. true if the strict core gives the same cells for the world with its contents
6. for each planted fault of `faults`, in order: its cells and its verdict

The planted faults are wrong variants of the strict core. They are in this file only.
`compare_strict.py` must find each one.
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

/-- One wrong variant of the strict core. With no field set it must be equal to `cellsStrictWith`. -/
structure Fault where
  /-- The stop at an action that fails is back: the unchanged core. -/
  failStop : Bool := false
  /-- A move to the same place has cells. -/
  noSameStop : Bool := false
  /-- A path that does not resolve removes the cells of the other path. -/
  stuckSilences : Bool := false
  /-- The `usable` filter is back. This changes cells only, not a verdict. -/
  usableBack : Bool := false
  /-- A move follows a link in the last position. -/
  moveFollows : Bool := false
  /-- A delete follows a link in the last position. -/
  deleteFollows : Bool := false
  /-- A move onto a folder has no cell, as in the unchanged core. -/
  folderStop : Bool := false
  /-- The stop for the same place is also there for a copy. -/
  copySameStop : Bool := false
  /-- A read of a place that is not a file has no cell, as in the unchanged core. -/
  readStop : Bool := false

def cellsFault (f : Fault) (world : World) (spots : List Rule) (action : Action) : List Cell :=
  let one (path : Path) (answer : Answer) (col : Col) : List Cell :=
    let lines := linesOf world spots path answer
    (if f.usableBack then lines.filter (usable · col) else lines).map fun l => ⟨l, col⟩
  let two (stop : Bool) (src : Path) (a : Answer) (c : Col) (dst : Path) (b : Answer) (d : Col) : List Cell :=
    if stop then []
    else if f.stuckSilences && (a == .stuck || b == .stuck) then []
    else one src a c ++ one dst b d
  let ontoFolder (b : Answer) : Bool :=
    match b with
    | .reach _ found => isFolder found
    | .stuck => false
  if f.failStop then cellsWith world spots action
  else match action with
    | .read path =>
      if f.readStop && refused (resolve world path false) .read then []
      else one path (resolve world path false) .read
    | .list path => one path (resolve world path false) .list
    | .write path _ => one path (resolve world path false) .write
    | .copy src dst =>
      let a := resolve world src false
      let b := resolve world dst false
      two (f.copySameStop && samePlace a b) src a .copyFrom dst b .copyTo
    | .move src dst =>
      let a := resolve world src !f.moveFollows
      let b := resolve world dst !f.moveFollows
      two ((!f.noSameStop && samePlace a b) || (f.folderStop && ontoFolder b)) src a .moveFrom dst b .moveTo
    | .delete path => one path (resolve world path !f.deleteFollows) .delete

/-- The first entry has no fault: the test checks that it is equal to the strict core. -/
def faults : List (String × Fault) := [
  ("no fault", {}),
  ("the stop at an action that fails is back", { failStop := true }),
  ("a move to the same place has cells", { noSameStop := true }),
  ("a path that does not resolve removes the cells of the other path", { stuckSilences := true }),
  ("the usable filter is back (cells only)", { usableBack := true }),
  ("a move follows a last link", { moveFollows := true }),
  ("a delete follows a last link", { deleteFollows := true }),
  ("a move onto a folder has no cell", { folderStop := true }),
  ("a copy to the same place has no cell", { copySameStop := true }),
  ("a read of a place that is not a file has no cell", { readStop := true })]

def cellsJson (cells : List Cell) : Json := toJson (cells.map cellText)

/-- The answer for one action, and the world after it. -/
def oneAnswer (marks : List Mark) (world : World) (action : Action) : Json × World :=
  let policy := policyOf marks
  let dark := blind world
  let (ok, after) := match apply world action with
    | .failed => (false, world)
    | .did next _ => (true, next)
  let strict := cellsStrict dark policy action
  let wrong := faults.map fun (_, f) =>
    let cells := cellsFault f dark (spots policy dark) action
    Json.arr #[cellsJson cells, toJson (anyDenied cells)]
  (.arr #[toJson ok, cellsJson (cellsOf dark policy action), toJson (denies dark policy action),
    cellsJson strict, toJson (deniesStrict dark policy action),
    toJson (strict == cellsStrict world policy action), .arr wrong.toArray], after)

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
  Json.mkObj <| lines.flatMap fun l => cols.map fun c => (cellText ⟨l, c⟩, toJson (deny l c))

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
  | ["faults"] => IO.println (toJson (faults.map (·.1))).compress
  | _ => loop runLine (← IO.getStdin)
