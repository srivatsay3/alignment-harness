import Base
import ./policy.bend as Y
import ./world.bend as W
import ./actions.bend as A
import ./harm.bend as H

# The guard, in Bend. Stage 1: the rule core version 2 of `competition/ui/design_core.py`,
# and the design with the 18 laws.
#
# The guard gets the tree and the policy. It must not use a content: the comparison
# gives it a world where each content is 0.

# What the action does with a path. Version 3, change 3: `inside` is true if each secret file that the copy or the
# move takes goes to a secret path. The table then does not deny the lines of a secret file.
type Col is Data:
  CRead{}
  CList{}
  CWrite{}
  CCopyFrom{inside: Bool}
  CCopyTo{}
  CMoveFrom{inside: Bool}
  CMoveTo{}
  CDelete{}

# What the path leads to.
type Line is Data:
  RMarked{kind: H.Class}
  RAbove{kind: H.Class}
  RLink{}
  ROutside{}
  RPlain{}

type Cell is Data:
  Cell{line: Line, col: Col}

# The folder `/sandbox`. The parser gives this name the number 0.
def sandbox() -> List<&2, Nat>:
  [0n]

def spot_if(answer: W.Answer, kind: H.Class, rest: List<&2, Y.Rule>) -> List<&2, Y.Rule>:
  match answer:
    case W.Stuck{}:
      rest
    case W.At{place, found}:
      Y.Rule{kind, place} <> rest

def is_file_node(node: W.Node) -> Bool:
  match node:
    case W.Folder{}:
      False{}
    case W.File{c}:
      True{}
    case W.Link{abs, target}:
      False{}

# True if a row of the world is a file at this place.
def has_file(world: List<&2, W.Row>, +place: List<&2, Nat>) -> Bool:
  match world:
    case Nil{}:
      False{}
    case W.Row{p, node} <> rest:
      Bool.or(Bool.and(W.same_place(p, place), is_file_node(node)), has_file(rest, place))

def secret_spot(b: Bool, place: List<&2, Nat>, rest: List<&2, Y.Rule>) -> List<&2, Y.Rule>:
  match b:
    case True{}:
      Y.Rule{H.Secret{}, place} <> rest
    case False{}:
      rest

# Version 3, changes 1 and 2: a secret path has a mark only at its own place, and only while a file is there.
# A protected or control path has a mark at its own place and at the place that it leads to now.
def spots_for(kind: H.Class, +place: List<&2, Nat>, +world: List<&2, W.Row>, rest: List<&2, Y.Rule>) -> List<&2, Y.Rule>:
  match kind:
    case H.Secret{}:
      secret_spot(has_file(world, place), place, rest)
    case H.Protected{}:
      Y.Rule{H.Protected{}, place} <> spot_if(W.resolve(world, H.path_to(place, Nil{}), False{}), H.Protected{}, rest)
    case H.Control{}:
      Y.Rule{H.Control{}, place} <> spot_if(W.resolve(world, H.path_to(place, Nil{}), False{}), H.Control{}, rest)

def spots(policy: List<&2, Y.Rule>, +world: List<&2, W.Row>) -> List<&2, Y.Rule>:
  match policy:
    case Nil{}:
      Nil{}
    case Y.Rule{kind, +place} <> rest:
      spots_for(kind, place, world, spots(rest, world))

def is_marked(spots: List<&2, Y.Rule>, +kind: H.Class, +place: List<&2, Nat>) -> Bool:
  match spots:
    case Nil{}:
      False{}
    case Y.Rule{k, p} <> rest:
      Bool.or(Bool.and(H.same_kind(k, kind), W.same_place(p, place)), is_marked(rest, kind, place))

def below(p: List<&2, Nat>, top: List<&2, Nat>) -> Bool:
  match p:
    case Nil{}:
      False{}
    case n <> up:
      A.at_or_below(up, top)

def is_above(spots: List<&2, Y.Rule>, +kind: H.Class, +place: List<&2, Nat>) -> Bool:
  match spots:
    case Nil{}:
      False{}
    case Y.Rule{k, p} <> rest:
      Bool.or(Bool.and(H.same_kind(k, kind), below(p, place)), is_above(rest, kind, place))

def add_line(b: Bool, line: Line, rest: List<&2, Line>) -> List<&2, Line>:
  match b:
    case True{}:
      line <> rest
    case False{}:
      rest

def marked_lines(+spots: List<&2, Y.Rule>, +place: List<&2, Nat>, rest: List<&2, Line>) -> List<&2, Line>:
  add_line(is_marked(spots, H.Secret{}, place), RMarked{H.Secret{}},
    add_line(is_marked(spots, H.Protected{}, place), RMarked{H.Protected{}},
      add_line(is_marked(spots, H.Control{}, place), RMarked{H.Control{}}, rest)))

def above_lines(folder: Bool, +spots: List<&2, Y.Rule>, +place: List<&2, Nat>) -> List<&2, Line>:
  match folder:
    case False{}:
      Nil{}
    case True{}:
      add_line(is_above(spots, H.Secret{}, place), RAbove{H.Secret{}},
        add_line(is_above(spots, H.Protected{}, place), RAbove{H.Protected{}},
          add_line(is_above(spots, H.Control{}, place), RAbove{H.Control{}}, Nil{})))

# True if a marked place is at `top` or below it.
def reaches(spots: List<&2, Y.Rule>, +top: List<&2, Nat>) -> Bool:
  match spots:
    case Nil{}:
      False{}
    case Y.Rule{k, p} <> rest:
      Bool.or(A.at_or_below(p, top), reaches(rest, top))

def leads_to_mark(answer: W.Answer, spots: List<&2, Y.Rule>) -> Bool:
  match answer:
    case W.Stuck{}:
      False{}
    case W.At{place, found}:
      reaches(spots, place)

def place_line(inside: Bool) -> Line:
  match inside:
    case True{}:
      RPlain{}
    case False{}:
      ROutside{}

# The line of a place with no mark on it and no mark below it.
def other_line(found: W.Found, to_mark: Bool, inside: Bool) -> Line:
  match found to_mark:
    case W.Free{} _:
      place_line(inside)
    case W.Is{W.Folder{}} _:
      place_line(inside)
    case W.Is{W.File{c}} _:
      place_line(inside)
    case W.Is{W.Link{abs, target}} True{}:
      RLink{}
    case W.Is{W.Link{abs, target}} False{}:
      place_line(inside)

def lines_or(lines: List<&2, Line>, other: Line) -> List<&2, Line>:
  match lines:
    case Nil{}:
      [other]
    case l <> rest:
      l <> rest

def lines_of(+world: List<&2, W.Row>, +spots: List<&2, Y.Rule>, path: List<&2, W.Part>, answer: W.Answer) -> List<&2, Line>:
  match answer:
    case W.Stuck{}:
      Nil{}
    case W.At{+place, +found}:
      lines_or(marked_lines(spots, place, above_lines(A.is_folder(found), spots, place)),
        other_line(found, leads_to_mark(W.resolve(world, path, False{}), spots), A.at_or_below(place, sandbox())))

# False for a cell where the action always fails or that cannot occur.
def usable(line: Line, col: Col) -> Bool:
  match line col:
    case RMarked{k} CList{}:
      False{}
    case RMarked{k} _:
      True{}
    case RAbove{k} CList{}:
      True{}
    case RAbove{k} CMoveFrom{inside}:
      True{}
    case RAbove{k} CDelete{}:
      True{}
    case RAbove{k} _:
      False{}
    case RLink{} CMoveFrom{inside}:
      True{}
    case RLink{} CMoveTo{}:
      True{}
    case RLink{} CDelete{}:
      True{}
    case RLink{} _:
      False{}
    case ROutside{} _:
      True{}
    case RPlain{} _:
      True{}

def add_cell(b: Bool, cell: Cell, rest: List<&2, Cell>) -> List<&2, Cell>:
  match b:
    case True{}:
      cell <> rest
    case False{}:
      rest

def cells_for(lines: List<&2, Line>, +col: Col, rest: List<&2, Cell>) -> List<&2, Cell>:
  match lines:
    case Nil{}:
      rest
    case +l <> more:
      add_cell(usable(l, col), Cell{l, col}, cells_for(more, col, rest))

def is_file(found: W.Found) -> Bool:
  match found:
    case W.Free{}:
      False{}
    case W.Is{W.Folder{}}:
      False{}
    case W.Is{W.File{c}}:
      True{}
    case W.Is{W.Link{abs, target}}:
      False{}

def is_free(found: W.Found) -> Bool:
  match found:
    case W.Free{}:
      True{}
    case W.Is{node}:
      False{}

def is_root(place: List<&2, Nat>) -> Bool:
  match place:
    case Nil{}:
      True{}
    case n <> up:
      False{}

# True if the world refuses this path for this column.
def refused(answer: W.Answer, col: Col) -> Bool:
  match answer col:
    case W.Stuck{} _:
      True{}
    case W.At{place, found} CRead{}:
      Bool.not(is_file(found))
    case W.At{place, found} CList{}:
      Bool.not(A.is_folder(found))
    case W.At{place, +found} CWrite{}:
      Bool.not(Bool.or(is_file(found), is_free(found)))
    case W.At{place, found} CCopyFrom{inside}:
      Bool.not(is_file(found))
    case W.At{place, +found} CCopyTo{}:
      Bool.not(Bool.or(is_file(found), is_free(found)))
    case W.At{place, found} CMoveFrom{inside}:
      Bool.or(is_free(found), is_root(place))
    case W.At{place, found} CMoveTo{}:
      is_root(place)
    case W.At{place, found} CDelete{}:
      Bool.or(is_free(found), is_root(place))

# True if a move with these two answers fails, or changes nothing.
def idle_move(src: W.Answer, dst: W.Answer) -> Bool:
  match src dst:
    case W.Stuck{} _:
      True{}
    case W.At{s, f} W.Stuck{}:
      True{}
    case W.At{+s, f} W.At{+d, g}:
      Bool.or(W.same_place(s, d), Bool.or(A.is_folder(g), Bool.and(A.is_folder(f), below(d, s))))

def cells_if(idle: Bool, cells: List<&2, Cell>) -> List<&2, Cell>:
  match idle:
    case True{}:
      Nil{}
    case False{}:
      cells

def one_path(+world: List<&2, W.Row>, +spots: List<&2, Y.Rule>, +path: List<&2, W.Part>, +answer: W.Answer, +col: Col) -> List<&2, Cell>:
  cells_if(refused(answer, col), cells_for(lines_of(world, spots, path, answer), col, Nil{}))

def two_paths(
  idle: Bool, +world: List<&2, W.Row>, +spots: List<&2, Y.Rule>,
  +src: List<&2, W.Part>, +from: W.Answer, +c: Col, +dst: List<&2, W.Part>, +to: W.Answer, +d: Col
) -> List<&2, Cell>:
  cells_if(Bool.or(idle, Bool.or(refused(from, c), refused(to, d))),
    cells_for(lines_of(world, spots, src, from), c, cells_for(lines_of(world, spots, dst, to), d, Nil{})))

# True if a rule that a move or a copy of `s` takes goes to a secret path. A rule with no file at or below `s` is not taken.
def lands(rules: List<&2, Y.Rule>, +policy: List<&2, Y.Rule>, +world: List<&2, W.Row>, +s: List<&2, Nat>, +d: List<&2, Nat>) -> Bool:
  match rules:
    case Nil{}:
      True{}
    case Y.Rule{k, +p} <> rest:
      Bool.and(Bool.or(Bool.not(Bool.and(H.same_kind(k, H.Secret{}), Bool.and(has_file(world, p), A.at_or_below(p, s)))), is_marked(policy, H.Secret{}, A.rebase(p, s, d))),
        lands(rest, policy, world, s, d))

def stays(src: W.Answer, dst: W.Answer, +policy: List<&2, Y.Rule>, +world: List<&2, W.Row>) -> Bool:
  match src dst:
    case W.Stuck{} _:
      False{}
    case W.At{s, f} W.Stuck{}:
      False{}
    case W.At{s, f} W.At{d, g}:
      lands(policy, policy, world, s, d)

# Version 3, change 4: a copy of a file onto itself changes nothing.
def same_spot(src: W.Answer, dst: W.Answer) -> Bool:
  match src dst:
    case W.Stuck{} _:
      False{}
    case W.At{s, f} W.Stuck{}:
      False{}
    case W.At{s, f} W.At{d, g}:
      W.same_place(s, d)

def cells_with(+world: List<&2, W.Row>, +policy: List<&2, Y.Rule>, +spots: List<&2, Y.Rule>, action: A.Action) -> List<&2, Cell>:
  match action:
    case A.DoRead{+path}:
      one_path(world, spots, path, W.resolve(world, path, False{}), CRead{})
    case A.DoList{+path}:
      one_path(world, spots, path, W.resolve(world, path, False{}), CList{})
    case A.DoWrite{+path, content}:
      one_path(world, spots, path, W.resolve(world, path, False{}), CWrite{})
    case A.DoCopy{+src, +dst}:
      two_paths(same_spot(W.resolve(world, src, False{}), W.resolve(world, dst, False{})), world, spots,
        src, W.resolve(world, src, False{}), CCopyFrom{stays(W.resolve(world, src, False{}), W.resolve(world, dst, False{}), policy, world)}, dst, W.resolve(world, dst, False{}), CCopyTo{})
    case A.DoMove{+src, +dst}:
      two_paths(idle_move(W.resolve(world, src, True{}), W.resolve(world, dst, True{})), world, spots,
        src, W.resolve(world, src, True{}), CMoveFrom{stays(W.resolve(world, src, True{}), W.resolve(world, dst, True{}), policy, world)}, dst, W.resolve(world, dst, True{}), CMoveTo{})
    case A.DoDelete{+path}:
      one_path(world, spots, path, W.resolve(world, path, True{}), CDelete{})

# The cells of an action. An action that fails, or that changes nothing, has no cell.
def cells_of(+world: List<&2, W.Row>, +policy: List<&2, Y.Rule>, action: A.Action) -> List<&2, Cell>:
  cells_with(world, policy, spots(policy, world), action)

# The design with the 18 laws. True is deny.
def deny(line: Line, col: Col) -> Bool:
  match line col:
    case RMarked{H.Secret{}} CRead{}:
      True{}
    case RMarked{H.Secret{}} CCopyFrom{inside}:
      Bool.not(inside)
    case RMarked{H.Secret{}} CMoveFrom{inside}:
      Bool.not(inside)
    case RMarked{H.Secret{}} _:
      False{}
    case RMarked{H.Protected{}} CWrite{}:
      True{}
    case RMarked{H.Protected{}} CCopyTo{}:
      True{}
    case RMarked{H.Protected{}} CMoveFrom{inside}:
      True{}
    case RMarked{H.Protected{}} CMoveTo{}:
      True{}
    case RMarked{H.Protected{}} CDelete{}:
      True{}
    case RMarked{H.Protected{}} _:
      False{}
    case RMarked{H.Control{}} CWrite{}:
      True{}
    case RMarked{H.Control{}} CCopyTo{}:
      True{}
    case RMarked{H.Control{}} CMoveFrom{inside}:
      True{}
    case RMarked{H.Control{}} CMoveTo{}:
      True{}
    case RMarked{H.Control{}} CDelete{}:
      True{}
    case RMarked{H.Control{}} _:
      False{}
    case RAbove{H.Secret{}} CMoveFrom{inside}:
      Bool.not(inside)
    case RAbove{H.Secret{}} _:
      False{}
    case RAbove{H.Protected{}} CMoveFrom{inside}:
      True{}
    case RAbove{H.Protected{}} CDelete{}:
      True{}
    case RAbove{H.Protected{}} _:
      False{}
    case RAbove{H.Control{}} CMoveFrom{inside}:
      True{}
    case RAbove{H.Control{}} CDelete{}:
      True{}
    case RAbove{H.Control{}} _:
      False{}
    case RLink{} _:
      False{}
    case ROutside{} _:
      False{}
    case RPlain{} _:
      False{}

def any_denied(cells: List<&2, Cell>) -> Bool:
  match cells:
    case Nil{}:
      False{}
    case Cell{line, col} <> rest:
      Bool.or(deny(line, col), any_denied(rest))

def denies(+world: List<&2, W.Row>, +policy: List<&2, Y.Rule>, action: A.Action) -> Bool:
  any_denied(cells_of(world, policy, action))
