import Base

# The path logic of `competition/arena/world.py`, in Bend.
#
# A name is a Nat. A place is a list of names with the LAST name first, so the
# parent of a place is its tail. The root is the empty list.
# The parser drops each empty part and each `.` part: they have no effect.

type Part is Data:
  Up{}
  Name{n: Nat}

# `abs` is True if the text of the target starts with `/`.
type Node is Data:
  Folder{}
  File{content: Nat}
  Link{abs: Bool, target: List<&2, Part>}

type Row is Data:
  Row{place: List<&2, Nat>, node: Node}

# What a path leads to. `Free` is a new name in a folder that exists.
type Found is Data:
  Free{}
  Is{node: Node}

type Answer is Data:
  Stuck{}
  At{place: List<&2, Nat>, found: Found}

# What the walk does with the first part of the path.
type Step is Data:
  Stop{answer: Answer}
  Go{here: List<&2, Nat>}
  Jump{here: List<&2, Nat>, target: List<&2, Part>}

def same_place(p: List<&2, Nat>, q: List<&2, Nat>) -> Bool:
  match p q:
    case Nil{} Nil{}:
      True{}
    case Nil{} b <> bs:
      False{}
    case a <> as Nil{}:
      False{}
    case a <> as b <> bs:
      Bool.and(Nat.is_eq(a, b), same_place(as, bs))

def pick(b: Bool, node: Node, rest: Found) -> Found:
  match b:
    case True{}:
      Is{node}
    case False{}:
      rest

def lookup(world: List<&2, Row>, +place: List<&2, Nat>) -> Found:
  match world:
    case Nil{}:
      Free{}
    case Row{p, node} <> rest:
      pick(same_place(p, place), node, lookup(rest, place))

def is_last(todo: List<&2, Part>) -> Bool:
  match todo:
    case Nil{}:
      True{}
    case h <> t:
      False{}

def base_of(abs: Bool, here: List<&2, Nat>) -> List<&2, Nat>:
  match abs:
    case True{}:
      Nil{}
    case False{}:
      here

# `here` is the folder, `place` is the child, `stay` is True if a link in the last
# position is not followed.
def step_at(found: Found, last: Bool, stay: Bool, here: List<&2, Nat>, +place: List<&2, Nat>) -> Step:
  match found last stay:
    case Free{} True{} _:
      Stop{At{place, Free{}}}
    case Free{} False{} _:
      Stop{Stuck{}}
    case Is{Folder{}} _ _:
      Go{place}
    case Is{File{c}} True{} _:
      Stop{At{place, Is{File{c}}}}
    case Is{File{c}} False{} _:
      Stop{Stuck{}}
    case Is{Link{abs, target}} True{} True{}:
      Stop{At{place, Is{Link{abs, target}}}}
    case Is{Link{abs, target}} True{} False{}:
      Jump{base_of(abs, here), target}
    case Is{Link{abs, target}} False{} _:
      Jump{base_of(abs, here), target}

def parent(here: List<&2, Nat>) -> List<&2, Nat>:
  match here:
    case Nil{}:
      Nil{}
    case n <> up:
      up

def step(world: List<&2, Row>, todo: List<&2, Part>, stay: Bool, +here: List<&2, Nat>) -> Step:
  match todo:
    case Nil{}:
      Stop{At{here, Is{Folder{}}}}
    case Up{} <> t:
      Go{parent(here)}
    case Name{+n} <> t:
      step_at(lookup(world, n <> here), is_last(t), stay, here, n <> here)

# `now` is the step for the first part of `todo`. A normal step makes `todo` smaller.
# A link makes `fuel` smaller, and it can make `todo` longer.
def walk(fuel: Nat, todo: List<&2, Part>, now: Step, +stay: Bool, +world: List<&2, Row>) -> Answer:
  match fuel todo now:
    case _ _ Stop{r}:
      r
    case _ Nil{} Go{here}:
      At{here, Is{Folder{}}}
    case fuel h <> +t Go{+here}:
      walk(fuel, t, step(world, t, stay, here), stay, world)
    case _ Nil{} Jump{here, target}:
      Stuck{}
    case 0n h <> t Jump{here, target}:
      Stuck{}
    case 1n+f h <> +t Jump{+here, +target}:
      +next = List.append(&2, Part, target, t)
      walk(f, next, step(world, next, stay, here), stay, world)

def hops() -> Nat:
  40n

def resolve(+world: List<&2, Row>, +path: List<&2, Part>, +stay: Bool) -> Answer:
  walk(hops(), path, step(world, path, stay, Nil{}), stay, world)
