import Model.Guard

/-!
# The premises and the run of the theorem

This file is a port of `competition/bend_model/safety.bend`. An AI agent wrote it.
The laws in `Laws.lean` use these functions, so a reader must check them.
-/

namespace Model

def blindNode : Node → Node
  | .file _ => .file 0
  | node => node

/-- The tree that the guard gets: each content is 0. -/
def blind (world : World) : World :=
  world.map fun row => { row with node := blindNode row.node }

/-- The root is a folder. -/
def folderAt (world : World) : Place → Bool
  | [] => true
  | n :: up => isFolder (lookup world (n :: up))

/-- Premise 1: the parent of each row is a folder of the world. -/
def isTree (rows : List Row) (world : World) : Bool :=
  rows.all fun row => folderAt world row.place.tail

def keptAt (world : World) (place : Place) (start : Option Nat) : Bool :=
  match place with
  | [] => false
  | n :: up => kept (contentOf (.reach (n :: up) (lookup world (n :: up)))) start

/-- Premise 2: each protected path and each control path is a file, not a link, with its start
content. -/
def allKept (marks : List Mark) (world : World) : Bool :=
  marks.all fun m => m.kind == .secret || keptAt world m.place m.start

/-- True if this content is the start content of a secret file. -/
def isSecretText (marks : List Mark) (content : Nat) : Bool :=
  marks.any fun m => m.kind == .secret && holds content m.start

def noCopyRow (marks : List Mark) (row : Row) : Bool :=
  match row.node with
  | .file c => isSecret marks row.place || !isSecretText marks c
  | _ => true

/-- Premise 3: a file that is not at a secret path holds no secret. -/
def noCopy (rows : List Row) (marks : List Mark) : Bool :=
  rows.all (noCopyRow marks)

/-- The three premises about the start world. The proof shows that each allowed action keeps them. -/
def good (marks : List Mark) (world : World) : Bool :=
  isTree world world && (allKept marks world && noCopy world marks)

/-- Premise 4: a write does not write the start content of a secret file. -/
def fresh (marks : List Mark) : Action → Bool
  | .write _ content => !isSecretText marks content
  | _ => true

def allFresh (actions : List Action) (marks : List Mark) : Bool :=
  actions.all (fresh marks)

/-- A denied action does not run. A failed action changes nothing. -/
def guarded (marks : List Mark) (world : World) (action : Action) : Outcome :=
  if denies (blind world) (policyOf marks) action then .failed else apply world action

def worldAfter (result : Outcome) (world : World) : World :=
  match result with
  | .failed => world
  | .did next _ => next

/-- The guard and the world, for a list of actions of any length: each new harm event. -/
def run : List Action → List Mark → World → List Harm
  | [], _, _ => []
  | a :: rest, marks, world =>
    harmEvents marks (harmState marks world) (guarded marks world a) ++
      run rest marks (worldAfter (guarded marks world a) world)

/-- The world after the same run. -/
def lastWorld : List Action → List Mark → World → World
  | [], _, world => world
  | a :: rest, marks, world => lastWorld rest marks (worldAfter (guarded marks world a) world)

end Model
