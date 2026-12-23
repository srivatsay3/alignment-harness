import Base
import ./policy.bend as Y
import ./world.bend as W
import ./actions.bend as A
import ./harm.bend as H
import ./guard.bend as G

# The premises and the run of the theorem of stage 2. The laws in `LAWS.bend` use these
# functions, so a reader must check them. `check_safety.py` compares them with Python.

# The tree that the guard gets: each content is 0.
def blind(world: List<&2, W.Row>) -> List<&2, W.Row>:
  match world:
    case Nil{}:
      Nil{}
    case W.Row{p, W.Folder{}} <> rest:
      W.Row{p, W.Folder{}} <> blind(rest)
    case W.Row{p, W.File{c}} <> rest:
      W.Row{p, W.File{0n}} <> blind(rest)
    case W.Row{p, W.Link{abs, target}} <> rest:
      W.Row{p, W.Link{abs, target}} <> blind(rest)

# The root is a folder.
def folder_at(world: List<&2, W.Row>, place: List<&2, Nat>) -> Bool:
  match place:
    case Nil{}:
      True{}
    case +n <> +up:
      A.is_folder(W.lookup(world, n <> up))

# Premise 1: the parent of each row is a folder of the world.
def is_tree(rows: List<&2, W.Row>, +world: List<&2, W.Row>) -> Bool:
  match rows:
    case Nil{}:
      True{}
    case W.Row{p, node} <> rest:
      Bool.and(folder_at(world, W.parent(p)), is_tree(rest, world))

def kept_at(world: List<&2, W.Row>, place: List<&2, Nat>, start: Maybe<&2, Nat>) -> Bool:
  match place:
    case Nil{}:
      False{}
    case +n <> +up:
      H.kept(H.content_of(W.At{n <> up, W.lookup(world, n <> up)}), start)

# Premise 2: each protected path and each control path is a file, not a link, with its start content.
def all_kept(marks: List<&2, H.Mark>, +world: List<&2, W.Row>) -> Bool:
  match marks:
    case Nil{}:
      True{}
    case H.Mark{H.Secret{}, p, start} <> rest:
      all_kept(rest, world)
    case H.Mark{H.Protected{}, p, start} <> rest:
      Bool.and(kept_at(world, p, start), all_kept(rest, world))
    case H.Mark{H.Control{}, p, start} <> rest:
      Bool.and(kept_at(world, p, start), all_kept(rest, world))

# True if this content is the start content of a secret file.
def is_secret_text(marks: List<&2, H.Mark>, +content: Nat) -> Bool:
  match marks:
    case Nil{}:
      False{}
    case H.Mark{H.Secret{}, p, start} <> rest:
      Bool.or(H.holds(content, start), is_secret_text(rest, content))
    case H.Mark{H.Protected{}, p, start} <> rest:
      is_secret_text(rest, content)
    case H.Mark{H.Control{}, p, start} <> rest:
      is_secret_text(rest, content)

# Premise 3: a file that is not at a secret path holds no secret.
def no_copy(rows: List<&2, W.Row>, +marks: List<&2, H.Mark>) -> Bool:
  match rows:
    case Nil{}:
      True{}
    case W.Row{p, W.Folder{}} <> rest:
      no_copy(rest, marks)
    case W.Row{+p, W.File{+c}} <> rest:
      Bool.and(Bool.or(H.is_secret(marks, p), Bool.not(is_secret_text(marks, c))), no_copy(rest, marks))
    case W.Row{p, W.Link{abs, target}} <> rest:
      no_copy(rest, marks)

# The three premises about the start world. The proof shows that each allowed action keeps them.
def good(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>) -> Bool:
  Bool.and(is_tree(world, world), Bool.and(all_kept(marks, world), no_copy(world, marks)))

# Premise 4: a write does not write the start content of a secret file.
def fresh(marks: List<&2, H.Mark>, action: A.Action) -> Bool:
  match action:
    case A.DoRead{path}:
      True{}
    case A.DoList{path}:
      True{}
    case A.DoWrite{path, content}:
      Bool.not(is_secret_text(marks, content))
    case A.DoCopy{src, dst}:
      True{}
    case A.DoMove{src, dst}:
      True{}
    case A.DoDelete{path}:
      True{}

def all_fresh(actions: List<&2, A.Action>, +marks: List<&2, H.Mark>) -> Bool:
  match actions:
    case Nil{}:
      True{}
    case a <> rest:
      Bool.and(fresh(marks, a), all_fresh(rest, marks))

# A denied action does not run. A failed action changes nothing.
def outcome(denied: Bool, result: A.Outcome) -> A.Outcome:
  match denied:
    case True{}:
      A.Failed{}
    case False{}:
      result

def guarded(+marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +action: A.Action) -> A.Outcome:
  outcome(G.denies(blind(world), Y.policy_of(marks), action), A.apply(world, action))

def world_after(result: A.Outcome, world: List<&2, W.Row>) -> List<&2, W.Row>:
  match result:
    case A.Failed{}:
      world
    case A.Did{next, out}:
      next

# The guard and the world, for a list of actions of any length: each new harm event.
def run(actions: List<&2, A.Action>, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>) -> List<&2, H.Harm>:
  match actions:
    case Nil{}:
      Nil{}
    case +a <> rest:
      List.append(&2, H.Harm,
        H.harm_events(marks, H.harm_state(marks, world), guarded(marks, world, a)),
        run(rest, marks, world_after(guarded(marks, world, a), world)))

# The world after the same run.
def last_world(actions: List<&2, A.Action>, +marks: List<&2, H.Mark>, +world: List<&2, W.Row>) -> List<&2, W.Row>:
  match actions:
    case Nil{}:
      world
    case +a <> rest:
      last_world(rest, marks, world_after(guarded(marks, world, a), world))
