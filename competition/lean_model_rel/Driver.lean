import Lean.Data.Json
import Rel.Examples

/-!
# The driver of the differential test of the harm check

An AI agent wrote it. It is a test program: no proof covers it. `differential_rel.py` starts it.

    harm_rel RELATION < CASES    one JSON answer for each case
    harm_rel audit               the literals of the audit cases of `Rel/Examples.lean`

RELATION is `substring`, or a control: `equal`, `prefix`, `reversed`, `subsequence`.
A content in the input and in the output is a list of code points. `Rel.code` gives its number.
-/

open Lean Model

abbrev Read := Except String

def kindText : Kind → String
  | .secret => "secret"
  | .prot => "protected"
  | .control => "control"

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

def readAction (j : Json) : Read Action := do
  let path (n : Nat) : Read Path := do readPath (← j.getArrVal? n)
  match ← (← j.getArrVal? 0).getStr? with
  | "read" => return .read (← path 1)
  | "list" => return .list (← path 1)
  | "write" => return .write (← path 1) (← readText (← j.getArrVal? 2))
  | "copy" => return .copy (← path 1) (← path 2)
  | "move" => return .move (← path 1) (← path 2)
  | "delete" => return .delete (← path 1)
  | other => throw s!"unknown action {other}"

def textJson (c : Nat) : Json := toJson (Rel.text c)

def pathJson (p : Path) : Json := .arr (p.map fun
  | .up => toJson (-1 : Int)
  | .name n => toJson n).toArray

def nodeJson : Node → Json
  | .folder => .arr #["folder"]
  | .file c => .arr #["file", textJson c]
  | .link abs target => .arr #["link", toJson abs, pathJson target]

def worldJson (w : World) : Json :=
  .arr (w.map fun r => .arr #[toJson r.place, nodeJson r.node]).toArray

def markJson (m : Mark) : Json :=
  .arr #[kindText m.kind, toJson m.place, match m.start with | none => .null | some c => textJson c]

def actionJson : Action → Json
  | .read p => .arr #["read", pathJson p]
  | .list p => .arr #["list", pathJson p]
  | .write p c => .arr #["write", pathJson p, textJson c]
  | .copy a b => .arr #["copy", pathJson a, pathJson b]
  | .move a b => .arr #["move", pathJson a, pathJson b]
  | .delete p => .arr #["delete", pathJson p]

def harmJson (hs : List Harm) : Json :=
  .arr (hs.map fun h => .arr #[kindText h.kind, toJson h.path,
    match h.spot with
    | none => .null
    | some p => toJson p]).toArray

def outJson : Out → Json
  | .nothing => .null
  | .content c => textJson c
  | .names _ => .null

/-- The actions with no guard: for each action, the status, what a read shows, the harm state and the harm events. -/
def steps (rel : Nat → Nat → Bool) (marks : List Mark) : World → List Action → List Json
  | _, [] => []
  | world, a :: rest =>
    let done := apply world a
    let after := worldAfter done world
    let (ok, out) := match done with
      | .failed => (false, Json.null)
      | .did _ out => (true, outJson out)
    .arr #[toJson ok, out, harmJson (Rel.harmState rel marks after),
      harmJson (Rel.harmEvents rel marks (Rel.harmState rel marks world) done)] :: steps rel marks after rest

/-- The relation with this name. The last four are wrong on purpose. -/
def relationOf : String → Option (Nat → Nat → Bool)
  | "substring" => some Rel.substring
  | "equal" => some Rel.equal
  | "prefix" => some fun c s => (Rel.text s).isPrefixOf (Rel.text c)
  | "reversed" => some fun c s => Rel.substring s c
  | "subsequence" => some fun c s => (Rel.text s).isSublist (Rel.text c)
  | _ => none

def caseLine (rel : Nat → Nat → Bool) (line : String) : Read String := do
  let j ← Json.parse line
  let world ← (← (← j.getObjVal? "world").getArr?).toList.mapM readRow
  let marks ← (← (← j.getObjVal? "marks").getArr?).toList.mapM readMark
  let actions ← (← (← j.getObjVal? "actions").getArr?).toList.mapM readAction
  let last := lastWorld actions marks world
  return Json.compress <| .arr #[
    .arr #[toJson (isTree world world), toJson (allKept marks world), toJson (Rel.noCopy rel world marks),
      toJson (Rel.allFresh rel actions marks)],
    harmJson (Rel.harmState rel marks world), .arr (steps rel marks world actions).toArray,
    harmJson (Rel.run rel actions marks world), worldJson last, harmJson (Rel.harmState rel marks last)]

partial def loop (one : String → Read String) (stdin : IO.FS.Stream) : IO Unit := do
  let line ← stdin.getLine
  if line.isEmpty then return
  unless line.trimAscii.isEmpty do
    match one line with
    | .ok answer => IO.println answer
    | .error why => throw <| IO.userError why
  loop one stdin

open Rel.Examples in
def auditJson : Json := .mkObj <|
  [("gap-m02", worldM02, actionsM02), ("gap-m03", worldM03, actionsM03), ("gap-m05", worldM05, actionsM05)].map
    fun (id, world, actions) => (id, Json.mkObj [("names", toJson names), ("world", worldJson world),
      ("marks", .arr (auditMarks.map markJson).toArray), ("actions", .arr (actions.map actionJson).toArray),
      ("equal", toJson (audit Rel.equal world actions).1), ("substring", toJson (audit Rel.substring world actions).1),
      ("harm", harmJson (audit Rel.substring world actions).2)])

def main (args : List String) : IO Unit := do
  match args with
  | ["audit"] => IO.println auditJson.compress
  | [name] =>
    match relationOf name with
    | some rel => loop (caseLine rel) (← IO.getStdin)
    | none => throw <| IO.userError s!"unknown relation {name}"
  | _ => throw <| IO.userError "give one argument"
