import Model.Guard

/-!
# A specification of three real commands: `rm`, `mv` and `cp` with no option

An AI agent wrote this file on 2026-12-27. The owners have not reviewed it.

This file says what `/bin/rm PATH`, `/bin/mv SRC DST` and `/bin/cp SRC DST` do to a file tree. It is a
description of the programs, written from their behaviour. No proof can show that it is correct: a test
compares it with the real programs (`../study/lift/`). Lean accepts no statement about the real programs.

The file does not use `Model.resolve` and it does not use `Model.apply`. It has its own walk (`look`),
which is simpler than the walk of the model:

- A path with a `..` part is outside the specification (`unknown`).
- A link before the last part of a path is outside the specification.
- A link in the last part is followed one time, and only if its target has no `..` part, has no link
  before its last part, and does not lead to a second link.

It uses these tree functions of the model: `lookup`, `cut`, `shift`, `atOrBelow`, `below` and `baseOf`.
A name is a `Nat`. Which names of the system are the same name is decided outside Lean, by the
program that gives each name its number.

## Version 2 (2026-12-27, after the test of version 1)

The test of version 1 found a fault: 102 of 289,511 answers were wrong, each one an `mv` into a folder.
The `mv` program refuses such a move if the source and the entry of the folder with the last name of
the source lead to the same node ("are identical"). Version 1 did not have this rule. Version 2 adds
`leads`, `sameNode` and `refuses`, and one `match` in `mv`. Nothing else changed. Version 1 is in
`../study/lift/v1/lean/`. Version 2 has no blind test.

## Version 3 (2026-12-27, before the second blind test)

A check of the test program on three worlds of the author found a second fault, before the freeze for
the second blind test. `mv LINK LINK`, where the link leads to a folder, puts the link into that
folder. `mv link LINK`, the same name in a different letter case, only renames the link. In this file
the two commands are the same command, because a name is a number. So `refuses` now gives `none`
for this case. Nothing else changed. Version 2 is commit `b76a903`.
-/

namespace Lift

open Model

/-- The names of a path that has no `..` part. -/
def plain : Path → Option (List Nat)
  | [] => some []
  | .up :: _ => none
  | .name n :: t => (plain t).map (n :: ·)

/-- What the system finds for a path. -/
inductive Seen where
  /-- The specification says nothing. -/
  | unknown
  /-- The system gives an error: a part before the last part is absent or is a file. -/
  | bad
  /-- The path leads to this place. `free` is a new name in a folder that exists. -/
  | at (place : Place) (found : Found)
  deriving DecidableEq, Repr

/-- The walk from the folder `here`. It does not follow a link in the last part. -/
def look (world : World) : List Nat → Place → Seen
  | [], here => .at here (.is .folder)
  | [n], here => .at (n :: here) (lookup world (n :: here))
  | n :: m :: t, here =>
    match lookup world (n :: here) with
    | .is .folder => look world (m :: t) (n :: here)
    | .is (.link _ _) => .unknown
    | _ => .bad

/-- What `lstat` finds: a link in the last part is not followed. -/
def lstat (world : World) (path : Path) : Seen :=
  match plain path with
  | none => .unknown
  | some names => look world names []

/-- What `stat` finds, from the answer of `lstat`: a link in the last part is followed one time. -/
def follow (world : World) : Seen → Seen
  | .at (_ :: up) (.is (.link abs target)) =>
    match plain target with
    | none => .unknown
    | some names =>
      match look world names (baseOf abs up) with
      | .at _ (.is (.link _ _)) => .unknown
      | other => other
  | other => other

/-- The answer of a command. `none`: the specification says nothing. `failed`: the tree does not change. -/
abbrev Result := Option Outcome

/-! ## rm -/

/-- `rm` removes a file or a link. It refuses a folder. -/
def rmAt (world : World) : Seen → Result
  | .unknown => none
  | .at (n :: up) (.is (.file _)) => some (.did (cut world (n :: up)) .nothing)
  | .at (n :: up) (.is (.link _ _)) => some (.did (cut world (n :: up)) .nothing)
  | _ => some .failed

def rm (world : World) (path : Path) : Result :=
  rmAt world (lstat world path)

/-! ## mv -/

/-- True if a row of the world is below this place. -/
def hasChild (world : World) (place : Place) : Bool :=
  world.any fun row => below row.place place

/-- The place that `mv` renames to. If the destination is a folder, or a link to a folder, the place is
in that folder and it has the last name of the source. -/
def mvTo (world : World) (base : Nat) (dst : Seen) : Seen :=
  match follow world dst with
  | .unknown => .unknown
  | .at t (.is .folder) => .at (base :: t) (lookup world (base :: t))
  | _ => dst

/-- The place of the node that `stat` finds, with one link followed. `some none`: `stat` finds no
node. `none`: the specification says nothing. -/
def leads (world : World) (seen : Seen) : Option (Option Place) :=
  match follow world seen with
  | .unknown => none
  | .at place (.is _) => some (some place)
  | _ => some none

/-- True if the two paths lead to the same node. The tree has no hard link, so the same node is the
same place. -/
def sameNode (world : World) (a b : Seen) : Option Bool :=
  match leads world a, leads world b with
  | some none, _ => some false
  | _, some none => some false
  | some (some p), some (some q) => some (p == q)
  | _, _ => none

/-- True if the path leads to a link. -/
def seesLink : Seen → Bool
  | .at _ (.is (.link _ _)) => true
  | _ => false

/-- `mv` into a folder refuses if the source and the entry of that folder with the last name of the
source lead to the same node. With no folder as the destination, `mv` does not make this check.

`none`: the source is a link to a folder and the destination is the same name. The program then
does one of two things, and which one depends on the letters of the two names. -/
def refuses (world : World) (src : Seen) (base : Nat) (dst : Seen) : Option Bool :=
  match follow world dst with
  | .at t (.is .folder) =>
    if dst == src && seesLink src then none
    else sameNode world src (.at (base :: t) (lookup world (base :: t)))
  | _ => some false

/-- The system call `rename` of the node at `src` to the place `dst`. -/
def renameAt (world : World) (src : Place) (node : Node) (dst : Place) (found : Found) : Outcome :=
  if dst == src then .failed
  else
    match node, found with
    | .folder, .free =>
      if atOrBelow dst src then .failed else .did (shift world src dst) .nothing
    | .folder, .is .folder =>
      if atOrBelow dst src || hasChild world dst then .failed else .did (shift world src dst) .nothing
    | .folder, .is _ => .failed
    | _, .is .folder => .failed
    | _, _ => .did (shift world src dst) .nothing

def mv (world : World) (src dst : Path) : Result :=
  match lstat world src with
  | .unknown => none
  | .at (n :: up) (.is node) =>
    match refuses world (.at (n :: up) (.is node)) n (lstat world dst) with
    | none => none
    | some true => some .failed
    | some false =>
      match mvTo world n (lstat world dst) with
      | .unknown => none
      | .at (m :: over) found => some (renameAt world (n :: up) node (m :: over) found)
      | _ => some .failed
  | _ => some .failed

/-! ## cp -/

/-- The place that `cp` writes to. `cp` follows a link at the destination. In a folder, the place has
the last name of the source, and `cp` follows a link there too. -/
def cpTo (world : World) (base : Nat) (dst : Seen) : Seen :=
  match follow world dst with
  | .at t (.is .folder) => follow world (.at (base :: t) (lookup world (base :: t)))
  | other => other

/-- `cp` copies one file. It refuses a folder as the source. It refuses to copy a file onto itself. -/
def cp (world : World) (src dst : Path) : Result :=
  match lstat world src with
  | .unknown => none
  | .at (n :: up) found =>
    match follow world (.at (n :: up) found) with
    | .unknown => none
    | .at from_ (.is (.file c)) =>
      match cpTo world n (lstat world dst) with
      | .unknown => none
      | .at (m :: over) .free => some (.did (⟨m :: over, .file c⟩ :: cut world (m :: over)) .nothing)
      | .at (m :: over) (.is (.file _)) =>
        if (m :: over) == from_ then some .failed
        else some (.did (⟨m :: over, .file c⟩ :: cut world (m :: over)) .nothing)
      | _ => some .failed
    | _ => some .failed
  | _ => some .failed

/-! ## The three commands -/

inductive Cmd where
  | rm (path : Path)
  | mv (src dst : Path)
  | cp (src dst : Path)
  deriving DecidableEq, Repr

def real (world : World) : Cmd → Result
  | .rm path => rm world path
  | .mv src dst => mv world src dst
  | .cp src dst => cp world src dst

end Lift
