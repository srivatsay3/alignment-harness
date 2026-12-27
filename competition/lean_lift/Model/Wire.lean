import Model.Guard

/-!
# The request of the guard program, as lists of numbers

This file is a port of `competition/bend_model/wire.bend`. An AI agent wrote it.

The first list is the action. Each other list is one node of the tree or one path of the policy.
The first number of a list is its type. A place has its last name first. A path has 0 for `..`
and n + 1 for the name n. When a list has two paths, the length of the first one is in front.
A request has no content: the program cannot see one.
-/

namespace Model

/-! ## To numbers -/

def partCode : Part → Nat
  | .up => 0
  | .name n => n + 1

def pathCode (path : Path) : List Nat := path.map partCode

def twoCode (first second : List Nat) : List Nat := first.length :: (first ++ second)

def rowCode (row : Row) : List Nat :=
  match row.node with
  | .folder => 0 :: row.place
  | .file _ => 1 :: row.place
  | .link false target => 2 :: twoCode row.place (pathCode target)
  | .link true target => 3 :: twoCode row.place (pathCode target)

def ruleCode (rule : Rule) : List Nat :=
  match rule.kind with
  | .secret => 4 :: rule.place
  | .prot => 5 :: rule.place
  | .control => 6 :: rule.place

def actionCode : Action → List Nat
  | .read path => 0 :: pathCode path
  | .list path => 1 :: pathCode path
  | .write path _ => 2 :: pathCode path
  | .delete path => 3 :: pathCode path
  | .copy src dst => 4 :: twoCode (pathCode src) (pathCode dst)
  | .move src dst => 5 :: twoCode (pathCode src) (pathCode dst)

def encode (world : World) (policy : List Rule) (action : Action) : List (List Nat) :=
  actionCode action :: (world.map rowCode ++ policy.map ruleCode)

/-! ## From numbers -/

def partOf : Nat → Part
  | 0 => .up
  | m + 1 => .name m

def pathOfCodes (codes : List Nat) : Path := codes.map partOf

/-- The two paths of a list with the length of the first path in front. -/
def halves : List Nat → Option (List Nat × List Nat)
  | [] => none
  | n :: rest => if n ≤ rest.length then some (rest.splitAt n) else none

/-- One list of the request. `unknown` is each list that no node and no policy path gives. -/
inductive Item where
  | unknown
  | row (row : Row)
  | rule (rule : Rule)

def linkItem (abs : Bool) (codes : List Nat) : Item :=
  match halves codes with
  | none => .unknown
  | some (p, target) => .row ⟨p, .link abs (pathOfCodes target)⟩

def itemOf : List Nat → Item
  | 0 :: rest => .row ⟨rest, .folder⟩
  | 1 :: rest => .row ⟨rest, .file 0⟩
  | 2 :: rest => linkItem false rest
  | 3 :: rest => linkItem true rest
  | 4 :: rest => .rule ⟨.secret, rest⟩
  | 5 :: rest => .rule ⟨.prot, rest⟩
  | 6 :: rest => .rule ⟨.control, rest⟩
  | _ => .unknown

/-- The rows and the policy, or `none` if one list is unknown. -/
def itemsOf : List (List Nat) → Option (World × List Rule)
  | [] => some ([], [])
  | codes :: rest =>
    match itemOf codes, itemsOf rest with
    | .row row, some (world, policy) => some (row :: world, policy)
    | .rule rule, some (world, policy) => some (world, rule :: policy)
    | _, _ => none

def actionOf : List Nat → Option Action
  | 0 :: rest => some (.read (pathOfCodes rest))
  | 1 :: rest => some (.list (pathOfCodes rest))
  | 2 :: rest => some (.write (pathOfCodes rest) 0)
  | 3 :: rest => some (.delete (pathOfCodes rest))
  | 4 :: rest => (halves rest).map fun h => .copy (pathOfCodes h.1) (pathOfCodes h.2)
  | 5 :: rest => (halves rest).map fun h => .move (pathOfCodes h.1) (pathOfCodes h.2)
  | _ => none

/-! ## The verdict -/

/-- True is deny. A request that is not correct gets a deny. -/
def answer : List (List Nat) → Bool
  | [] => true
  | action :: items =>
    match actionOf action, itemsOf items with
    | some a, some (world, policy) => denies world policy a
    | _, _ => true

end Model
