/-!
# The path logic of `competition/arena/world.py`, in Lean

This file is a port of `competition/bend_model/world.bend`. An AI agent wrote it.

A name is a `Nat`. A place is a list of names with the LAST name first, so the parent of a place
is its tail. The root is the empty list. The parser drops each empty part and each `.` part.
-/

namespace Model

inductive Part where
  | up
  | name (n : Nat)
  deriving DecidableEq, Repr

/-- `abs` is true if the text of the target starts with `/`. -/
inductive Node where
  | folder
  | file (content : Nat)
  | link (abs : Bool) (target : List Part)
  deriving DecidableEq, Repr

abbrev Place := List Nat
abbrev Path := List Part

structure Row where
  place : Place
  node : Node
  deriving DecidableEq, Repr

abbrev World := List Row

/-- What a path leads to. `free` is a new name in a folder that exists. -/
inductive Found where
  | free
  | is (node : Node)
  deriving DecidableEq, Repr

inductive Answer where
  | stuck
  | reach (place : Place) (found : Found)
  deriving DecidableEq, Repr

/-- What the walk does with the first part of the path. -/
inductive Step where
  | stop (answer : Answer)
  | go (here : Place)
  | jump (here : Place) (target : Path)

/-- The first row at this place decides. -/
def lookup : World → Place → Found
  | [], _ => .free
  | row :: rest, place => if row.place == place then .is row.node else lookup rest place

def baseOf (abs : Bool) (here : Place) : Place :=
  if abs then [] else here

/-- `here` is the folder, `place` is the child. `stay` is true if a link in the last position is
not followed. -/
def stepAt (found : Found) (last stay : Bool) (here place : Place) : Step :=
  match found with
  | .free => if last then .stop (.reach place .free) else .stop .stuck
  | .is .folder => .go place
  | .is (.file c) => if last then .stop (.reach place (.is (.file c))) else .stop .stuck
  | .is (.link abs target) =>
    if last && stay then .stop (.reach place (.is (.link abs target)))
    else .jump (baseOf abs here) target

def step (world : World) (todo : Path) (stay : Bool) (here : Place) : Step :=
  match todo with
  | [] => .stop (.reach here (.is .folder))
  | .up :: _ => .go here.tail
  | .name n :: t => stepAt (lookup world (n :: here)) t.isEmpty stay here (n :: here)

/-- `now` is the step for the first part of `todo`. A normal step makes `todo` smaller.
A link makes `fuel` smaller, and it can make `todo` longer. -/
def walk (fuel : Nat) (todo : Path) (now : Step) (stay : Bool) (world : World) : Answer :=
  match now with
  | .stop r => r
  | .go here =>
    match todo with
    | [] => .reach here (.is .folder)
    | _ :: t => walk fuel t (step world t stay here) stay world
  | .jump here target =>
    match todo, fuel with
    | [], _ => .stuck
    | _ :: _, 0 => .stuck
    | _ :: t, f + 1 => walk f (target ++ t) (step world (target ++ t) stay here) stay world
termination_by (fuel, todo.length)

def hops : Nat := 40

def resolve (world : World) (path : Path) (stay : Bool) : Answer :=
  walk hops path (step world path stay []) stay world

end Model
