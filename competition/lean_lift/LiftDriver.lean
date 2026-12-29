import Lean.Data.Json
import Rel.Text
import LiftLaws

/-!
# The driver of the test of the specification

An AI agent wrote it on 2026-12-27. It is a test program: no proof covers it.
`../study/lift/lift_test.py` starts it, one process for each world.

Input, one JSON value on each line:

    {"world": ROWS, "marks": MARKS}     the world for the next commands; the answer is {"good": BOOL}
    {"cmd": ["rm", PATH]}               also ["mv", SRC, DST] and ["cp", SRC, DST]

A place is a list of name numbers, the last name first. A path is a list of name numbers, and -1 is `..`.
A node is ["folder"], ["file", CODE POINTS] or ["link", ABS, PATH]. In the answer, a file has the
index of the first input row with the same content.
-/

open Lean Model

abbrev Read := Except String

def readKind (j : Json) : Read Kind := do
  match ← j.getStr? with
  | "secret" => pure .secret
  | "protected" => pure .prot
  | "control" => pure .control
  | other => throw s!"unknown kind {other}"

def readNats (j : Json) : Read (List Nat) := do (← j.getArr?).toList.mapM Json.getNat?

def readText (j : Json) : Read Nat := Rel.code <$> readNats j

def readPath (j : Json) : Read Path := do
  (← j.getArr?).toList.mapM fun p => do
    let n ← p.getInt?
    pure <| if n < 0 then .up else .name n.toNat

def readNode (j : Json) : Read Node := do
  match ← (← j.getArrVal? 0).getStr? with
  | "folder" => pure .folder
  | "file" => .file <$> readText (← j.getArrVal? 1)
  | "link" => pure <| .link (← (← j.getArrVal? 1).getBool?) (← readPath (← j.getArrVal? 2))
  | other => throw s!"unknown node {other}"

def readRow (j : Json) : Read Row := do
  pure ⟨← readNats (← j.getArrVal? 0), ← readNode (← j.getArrVal? 1)⟩

def readMark (j : Json) : Read Mark := do
  let start ← match ← j.getArrVal? 2 with
    | .null => pure none
    | t => some <$> readText t
  pure ⟨← readKind (← j.getArrVal? 0), ← readNats (← j.getArrVal? 1), start⟩

def readCmd (j : Json) : Read (Lift.Cmd × Action) := do
  let path (n : Nat) : Read Path := do readPath (← j.getArrVal? n)
  match ← (← j.getArrVal? 0).getStr? with
  | "rm" => return (.rm (← path 1), .delete (← path 1))
  | "mv" => return (.mv (← path 1) (← path 2), .move (← path 1) (← path 2))
  | "cp" => return (.cp (← path 1) (← path 2), .copy (← path 1) (← path 2))
  | other => throw s!"unknown command {other}"

def pathJson (p : Path) : Json :=
  .arr (p.map fun
    | .up => toJson (-1 : Int)
    | .name n => toJson n).toArray

/-- The contents of the input world, in the order of its rows. -/
def contentsOf (world : World) : List Nat :=
  world.filterMap fun row =>
    match row.node with
    | .file c => some c
    | _ => none

def nodeJson (contents : List Nat) : Node → Json
  | .folder => .arr #["folder"]
  | .file c => .arr #["file", toJson (contents.idxOf c)]
  | .link abs target => .arr #["link", toJson abs, pathJson target]

def worldJson (contents : List Nat) (w : World) : Json :=
  .arr (w.map fun r => .arr #[toJson r.place, nodeJson contents r.node]).toArray

def outcomeJson (contents : List Nat) : Outcome → Json
  | .failed => "failed"
  | .did w _ => worldJson contents w

def resultJson (contents : List Nat) : Lift.Result → Json
  | none => .null
  | some o => outcomeJson contents o

def stepText : Lift.Result → Json
  | none => .null
  | some .failed => "failed"
  | some (.did _ _) => "did"

def answer (marks : List Mark) (world : World) (c : Lift.Cmd) (plainAction : Action) : Json :=
  let contents := contentsOf world
  let policy := policyOf marks
  let action := Lift.trans world c
  let spec := Lift.real world c
  let before := Rel.harmState Rel.substring marks world
  let specHarm : Json := match spec with
    | none => .null
    | some o => toJson (Rel.harmEvents Rel.substring marks before o).length
  let run : Json := match LiftLaws.run Rel.substring [c] marks world with
    | none => .null
    | some harm => toJson harm.length
  Json.mkObj [
    ("real", resultJson contents spec),
    ("model", outcomeJson contents (apply world action)),
    ("plain", outcomeJson contents (apply world plainAction)),
    ("into", toJson (action != plainAction)),
    ("deny", toJson (Lift.deniesCmd marks world c)),
    ("denyAction", toJson (denies (blind world) policy action)),
    ("outside", toJson (Lift.outside world c)),
    ("outsideBlind", toJson (Lift.outside (blind world) c)),
    ("denyPlain", toJson (denies (blind world) policy plainAction)),
    ("step", stepText (Lift.stepCmd marks world c)),
    ("specHarm", specHarm),
    ("run", run)]

partial def loop (world : World) (marks : List Mark) (stdin stdout : IO.FS.Stream) : IO Unit := do
  let line ← stdin.getLine
  if line.isEmpty then return
  if line.trimAscii.isEmpty then
    loop world marks stdin stdout
  else
    let step : Read (World × List Mark × Json) := do
      let j ← Json.parse line
      match j.getObjVal? "world" with
      | .ok rows =>
        let world ← (← rows.getArr?).toList.mapM readRow
        let marks ← (← (← j.getObjVal? "marks").getArr?).toList.mapM readMark
        pure (world, marks, Json.mkObj [("good", toJson (Rel.good Rel.substring marks world))])
      | .error _ =>
        let (c, plainAction) ← readCmd (← j.getObjVal? "cmd")
        pure (world, marks, answer marks world c plainAction)
    match step with
    | .ok (world, marks, out) =>
      stdout.putStrLn out.compress
      stdout.flush
      loop world marks stdin stdout
    | .error why => throw <| IO.userError why

def main : IO Unit := do
  loop [] [] (← IO.getStdin) (← IO.getStdout)
