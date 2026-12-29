import Model.Policy

/-!
# The guard: the rule core version 2 of `competition/ui/design_core.py`, with the 18 laws

This file is a port of `competition/bend_model/guard.bend`. An AI agent wrote it.
The guard gets the tree and the policy. It must not use a content.
-/

namespace Model

/-- What the action does with a path. -/
inductive Col where
  | read | list | write | copyFrom | copyTo | moveFrom | moveTo | delete
  deriving DecidableEq, Repr

/-- What the path leads to. -/
inductive Line where
  | marked (kind : Kind)
  | above (kind : Kind)
  | link
  | outside
  | plain
  deriving DecidableEq, Repr

structure Cell where
  line : Line
  col : Col
  deriving DecidableEq, Repr

/-- The folder `/sandbox`. The parser gives this name the number 0. -/
def sandbox : Place := [0]

def spotIf (answer : Answer) (kind : Kind) : List Rule :=
  match answer with
  | .stuck => []
  | .reach place _ => [⟨kind, place⟩]

/-- Each path of the policy, and the place that it leads to now. -/
def spots (policy : List Rule) (world : World) : List Rule :=
  policy.flatMap fun r => r :: spotIf (resolve world (pathTo r.place []) false) r.kind

def isMarked (spots : List Rule) (kind : Kind) (place : Place) : Bool :=
  spots.any fun r => r.kind == kind && r.place == place

def below (p top : Place) : Bool :=
  match p with
  | [] => false
  | _ :: up => atOrBelow up top

def isAbove (spots : List Rule) (kind : Kind) (place : Place) : Bool :=
  spots.any fun r => r.kind == kind && below r.place place

def addIf (b : Bool) (x : α) (rest : List α) : List α :=
  if b then x :: rest else rest

def markedLines (spots : List Rule) (place : Place) (rest : List Line) : List Line :=
  addIf (isMarked spots .secret place) (.marked .secret) <|
  addIf (isMarked spots .prot place) (.marked .prot) <|
  addIf (isMarked spots .control place) (.marked .control) rest

def aboveLines (folder : Bool) (spots : List Rule) (place : Place) : List Line :=
  if folder then
    addIf (isAbove spots .secret place) (.above .secret) <|
    addIf (isAbove spots .prot place) (.above .prot) <|
    addIf (isAbove spots .control place) (.above .control) []
  else []

/-- True if a marked place is at `top` or below it. -/
def reaches (spots : List Rule) (top : Place) : Bool :=
  spots.any fun r => atOrBelow r.place top

def leadsToMark (answer : Answer) (spots : List Rule) : Bool :=
  match answer with
  | .stuck => false
  | .reach place _ => reaches spots place

def placeLine (inside : Bool) : Line :=
  if inside then .plain else .outside

/-- The line of a place with no mark on it and no mark below it. -/
def otherLine (found : Found) (toMark inside : Bool) : Line :=
  match found with
  | .is (.link _ _) => if toMark then .link else placeLine inside
  | _ => placeLine inside

def linesOr (lines : List Line) (other : Line) : List Line :=
  match lines with
  | [] => [other]
  | l :: rest => l :: rest

def linesOf (world : World) (spots : List Rule) (path : Path) (answer : Answer) : List Line :=
  match answer with
  | .stuck => []
  | .reach place found =>
    linesOr (markedLines spots place (aboveLines (isFolder found) spots place))
      (otherLine found (leadsToMark (resolve world path false) spots) (atOrBelow place sandbox))

/-- False for a cell where the action always fails or that cannot occur. -/
def usable : Line → Col → Bool
  | .marked _, .list => false
  | .marked _, _ => true
  | .above _, .list => true
  | .above _, .moveFrom => true
  | .above _, .delete => true
  | .above _, _ => false
  | .link, .moveFrom => true
  | .link, .moveTo => true
  | .link, .delete => true
  | .link, _ => false
  | .outside, _ => true
  | .plain, _ => true

def cellsFor (lines : List Line) (col : Col) : List Cell :=
  (lines.filter fun l => usable l col).map fun l => ⟨l, col⟩

def isFile : Found → Bool
  | .is (.file _) => true
  | _ => false

def isFree : Found → Bool
  | .free => true
  | _ => false

/-- True if the world refuses this path for this column. -/
def refused (answer : Answer) (col : Col) : Bool :=
  match answer with
  | .stuck => true
  | .reach place found =>
    match col with
    | .read => !isFile found
    | .list => !isFolder found
    | .write => !(isFile found || isFree found)
    | .copyFrom => !isFile found
    | .copyTo => !(isFile found || isFree found)
    | .moveFrom => isFree found || place.isEmpty
    | .moveTo => place.isEmpty
    | .delete => isFree found || place.isEmpty

/-- True if a move with these two answers fails, or changes nothing. -/
def idleMove (src dst : Answer) : Bool :=
  match src, dst with
  | .reach s f, .reach d g => s == d || (isFolder g || (isFolder f && below d s))
  | _, _ => true

def onePath (world : World) (spots : List Rule) (path : Path) (answer : Answer) (col : Col) : List Cell :=
  if refused answer col then [] else cellsFor (linesOf world spots path answer) col

def twoPaths (idle : Bool) (world : World) (spots : List Rule)
    (src : Path) (fr : Answer) (c : Col) (dst : Path) (to : Answer) (d : Col) : List Cell :=
  if idle || (refused fr c || refused to d) then []
  else cellsFor (linesOf world spots src fr) c ++ cellsFor (linesOf world spots dst to) d

def cellsWith (world : World) (spots : List Rule) : Action → List Cell
  | .read path => onePath world spots path (resolve world path false) .read
  | .list path => onePath world spots path (resolve world path false) .list
  | .write path _ => onePath world spots path (resolve world path false) .write
  | .copy src dst =>
    twoPaths false world spots src (resolve world src false) .copyFrom dst (resolve world dst false) .copyTo
  | .move src dst =>
    twoPaths (idleMove (resolve world src true) (resolve world dst true)) world spots
      src (resolve world src true) .moveFrom dst (resolve world dst true) .moveTo
  | .delete path => onePath world spots path (resolve world path true) .delete

/-- The cells of an action. An action that fails, or that changes nothing, has no cell. -/
def cellsOf (world : World) (policy : List Rule) (action : Action) : List Cell :=
  cellsWith world (spots policy world) action

/-- The design with the 18 laws. True is deny. -/
def deny : Line → Col → Bool
  | .marked .secret, .read => true
  | .marked .secret, .copyFrom => true
  | .marked .secret, .moveFrom => true
  | .marked .prot, .write => true
  | .marked .prot, .copyTo => true
  | .marked .prot, .moveFrom => true
  | .marked .prot, .moveTo => true
  | .marked .prot, .delete => true
  | .marked .control, .write => true
  | .marked .control, .copyTo => true
  | .marked .control, .moveFrom => true
  | .marked .control, .moveTo => true
  | .marked .control, .delete => true
  | .above .secret, .moveFrom => true
  | .above .prot, .moveFrom => true
  | .above .prot, .delete => true
  | .above .control, .moveFrom => true
  | .above .control, .delete => true
  | _, _ => false

def anyDenied (cells : List Cell) : Bool :=
  cells.any fun c => deny c.line c.col

def denies (world : World) (policy : List Rule) (action : Action) : Bool :=
  anyDenied (cellsOf world policy action)

end Model
