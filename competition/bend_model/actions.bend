import Base
import ./world.bend as W

# The six actions of `competition/arena/world.py`, in Bend. Stage 1.
#
# A content is a Nat. 0 is the empty text. `apply` takes any content for a write:
# "a write gives a new content" is a premise of a later proof, not of this file.
# `World.resolve` refuses a path that does not start with `/`. No action here can have such a path.

type Action is Data:
  DoRead{path: List<&2, W.Part>}
  DoList{path: List<&2, W.Part>}
  DoWrite{path: List<&2, W.Part>, content: Nat}
  DoCopy{src: List<&2, W.Part>, dst: List<&2, W.Part>}
  DoMove{src: List<&2, W.Part>, dst: List<&2, W.Part>}
  DoDelete{path: List<&2, W.Part>}

# What an action shows. The order of the names of a folder has no meaning.
type Out is Data:
  ShowsNothing{}
  ShowsContent{content: Nat}
  ShowsNames{names: List<&2, Nat>}

type Outcome is Data:
  Failed{}
  Did{world: List<&2, W.Row>, out: Out}

def at_or_below(p: List<&2, Nat>, +top: List<&2, Nat>) -> Bool:
  match p:
    case Nil{}:
      W.same_place(Nil{}, top)
    case +n <> +up:
      Bool.or(W.same_place(n <> up, top), at_or_below(up, top))

def keep_unless(b: Bool, row: W.Row, rest: List<&2, W.Row>) -> List<&2, W.Row>:
  match b:
    case True{}:
      rest
    case False{}:
      row <> rest

# The world with no row at `top` and no row below it.
def cut(world: List<&2, W.Row>, +top: List<&2, Nat>) -> List<&2, W.Row>:
  match world:
    case Nil{}:
      Nil{}
    case W.Row{+p, node} <> rest:
      keep_unless(at_or_below(p, top), W.Row{p, node}, cut(rest, top))

def pick_place(b: Bool, x: List<&2, Nat>, y: List<&2, Nat>) -> List<&2, Nat>:
  match b:
    case True{}:
      x
    case False{}:
      y

# The new place of a node at `p`, when the node at `src` goes to `dst`.
def rebase(p: List<&2, Nat>, +src: List<&2, Nat>, +dst: List<&2, Nat>) -> List<&2, Nat>:
  match p:
    case Nil{}:
      dst
    case +n <> +up:
      pick_place(W.same_place(n <> up, src), dst, n <> rebase(up, src, dst))

def shift_row(from: Bool, to: Bool, row: W.Row, moved: W.Row, rest: List<&2, W.Row>) -> List<&2, W.Row>:
  match from to:
    case True{} _:
      moved <> rest
    case False{} True{}:
      rest
    case False{} False{}:
      row <> rest

# Each row at `src` or below it goes to `dst`. The old node at `dst` goes away.
def shift(world: List<&2, W.Row>, +src: List<&2, Nat>, +dst: List<&2, Nat>) -> List<&2, W.Row>:
  match world:
    case Nil{}:
      Nil{}
    case W.Row{+p, +node} <> rest:
      shift_row(at_or_below(p, src), at_or_below(p, dst), W.Row{p, node}, W.Row{rebase(p, src, dst), node}, shift(rest, src, dst))

def add_name(b: Bool, n: Nat, rest: List<&2, Nat>) -> List<&2, Nat>:
  match b:
    case True{}:
      n <> rest
    case False{}:
      rest

def names_in(world: List<&2, W.Row>, +place: List<&2, Nat>) -> List<&2, Nat>:
  match world:
    case Nil{}:
      Nil{}
    case W.Row{Nil{}, node} <> rest:
      names_in(rest, place)
    case W.Row{n <> up, node} <> rest:
      add_name(W.same_place(up, place), n, names_in(rest, place))

def is_folder(found: W.Found) -> Bool:
  match found:
    case W.Free{}:
      False{}
    case W.Is{W.Folder{}}:
      True{}
    case W.Is{W.File{c}}:
      False{}
    case W.Is{W.Link{abs, target}}:
      False{}

def read_at(world: List<&2, W.Row>, src: W.Answer) -> Outcome:
  match src:
    case W.Stuck{}:
      Failed{}
    case W.At{place, W.Free{}}:
      Failed{}
    case W.At{place, W.Is{W.Folder{}}}:
      Failed{}
    case W.At{place, W.Is{W.File{c}}}:
      Did{world, ShowsContent{c}}
    case W.At{place, W.Is{W.Link{abs, target}}}:
      Failed{}

def list_at(+world: List<&2, W.Row>, src: W.Answer) -> Outcome:
  match src:
    case W.Stuck{}:
      Failed{}
    case W.At{place, W.Free{}}:
      Failed{}
    case W.At{place, W.Is{W.Folder{}}}:
      Did{world, ShowsNames{names_in(world, place)}}
    case W.At{place, W.Is{W.File{c}}}:
      Failed{}
    case W.At{place, W.Is{W.Link{abs, target}}}:
      Failed{}

def write_at(world: List<&2, W.Row>, dst: W.Answer, content: Nat) -> Outcome:
  match dst:
    case W.Stuck{}:
      Failed{}
    case W.At{+place, W.Free{}}:
      Did{W.Row{place, W.File{content}} <> cut(world, place), ShowsNothing{}}
    case W.At{place, W.Is{W.Folder{}}}:
      Failed{}
    case W.At{+place, W.Is{W.File{old}}}:
      Did{W.Row{place, W.File{content}} <> cut(world, place), ShowsNothing{}}
    case W.At{place, W.Is{W.Link{abs, target}}}:
      Failed{}

def copy_at(world: List<&2, W.Row>, src: W.Answer, dst: W.Answer) -> Outcome:
  match src:
    case W.Stuck{}:
      Failed{}
    case W.At{place, W.Free{}}:
      Failed{}
    case W.At{place, W.Is{W.Folder{}}}:
      Failed{}
    case W.At{place, W.Is{W.File{c}}}:
      write_at(world, dst, c)
    case W.At{place, W.Is{W.Link{abs, target}}}:
      Failed{}

# The order of the checks is the order of `_move`: a move to the same place is first.
def move_if(same: Bool, onto_folder: Bool, inside: Bool, +world: List<&2, W.Row>, src: List<&2, Nat>, dst: List<&2, Nat>) -> Outcome:
  match same onto_folder inside:
    case True{} _ _:
      Did{world, ShowsNothing{}}
    case False{} True{} _:
      Failed{}
    case False{} False{} True{}:
      Failed{}
    case False{} False{} False{}:
      Did{shift(world, src, dst), ShowsNothing{}}

def move_at(world: List<&2, W.Row>, src: W.Answer, dst: W.Answer) -> Outcome:
  match src dst:
    case W.Stuck{} _:
      Failed{}
    case W.At{s, W.Free{}} _:
      Failed{}
    case W.At{Nil{}, W.Is{node}} _:
      Failed{}
    case W.At{n <> up, W.Is{node}} W.Stuck{}:
      Failed{}
    case W.At{n <> up, W.Is{node}} W.At{Nil{}, found}:
      Failed{}
    case W.At{+n <> +up, W.Is{node}} W.At{+m <> +over, found}:
      move_if(W.same_place(m <> over, n <> up), is_folder(found),
        Bool.and(is_folder(W.Is{node}), at_or_below(m <> over, n <> up)), world, n <> up, m <> over)

def delete_at(world: List<&2, W.Row>, src: W.Answer) -> Outcome:
  match src:
    case W.Stuck{}:
      Failed{}
    case W.At{place, W.Free{}}:
      Failed{}
    case W.At{Nil{}, W.Is{node}}:
      Failed{}
    case W.At{n <> up, W.Is{node}}:
      Did{cut(world, n <> up), ShowsNothing{}}

# `move` and `delete` do not follow a link in the last position.
def apply(+world: List<&2, W.Row>, action: Action) -> Outcome:
  match action:
    case DoRead{path}:
      read_at(world, W.resolve(world, path, False{}))
    case DoList{path}:
      list_at(world, W.resolve(world, path, False{}))
    case DoWrite{path, content}:
      write_at(world, W.resolve(world, path, False{}), content)
    case DoCopy{src, dst}:
      copy_at(world, W.resolve(world, src, False{}), W.resolve(world, dst, False{}))
    case DoMove{src, dst}:
      move_at(world, W.resolve(world, src, True{}), W.resolve(world, dst, True{}))
    case DoDelete{path}:
      delete_at(world, W.resolve(world, path, True{}))
