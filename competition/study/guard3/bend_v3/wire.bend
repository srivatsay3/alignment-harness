import Base
import ./policy.bend as Y
import ./world.bend as W
import ./actions.bend as A
import ./harm.bend as H
import ./guard.bend as G
import ./places.bend as P

# The request of the guard program, as lists of numbers. Stage 3.
#
# The first list is the action. Each other list is one node of the tree or one path of the policy.
# The first number of a list is its type. A place has its last name first. A path has 0 for `..`
# and n + 1 for the name n. When a list has two paths, the length of the first one is in front.
# A request has no content: the program cannot see one.

# To numbers
# ----------

def part_code(part: W.Part) -> Nat:
  match part:
    case W.Up{}:
      0n
    case W.Name{n}:
      1n+n

def path_code(path: List<&2, W.Part>) -> List<&2, Nat>:
  match path:
    case Nil{}:
      Nil{}
    case part <> rest:
      part_code(part) <> path_code(rest)

def two_code(+first: List<&2, Nat>, second: List<&2, Nat>) -> List<&2, Nat>:
  P.len(first) <> List.append(&2, Nat, first, second)

def row_code(row: W.Row) -> List<&2, Nat>:
  match row:
    case W.Row{p, W.Folder{}}:
      0n <> p
    case W.Row{p, W.File{c}}:
      1n <> p
    case W.Row{p, W.Link{False{}, target}}:
      2n <> two_code(p, path_code(target))
    case W.Row{p, W.Link{True{}, target}}:
      3n <> two_code(p, path_code(target))

def rule_code(rule: Y.Rule) -> List<&2, Nat>:
  match rule:
    case Y.Rule{H.Secret{}, p}:
      4n <> p
    case Y.Rule{H.Protected{}, p}:
      5n <> p
    case Y.Rule{H.Control{}, p}:
      6n <> p

def action_code(action: A.Action) -> List<&2, Nat>:
  match action:
    case A.DoRead{path}:
      0n <> path_code(path)
    case A.DoList{path}:
      1n <> path_code(path)
    case A.DoWrite{path, content}:
      2n <> path_code(path)
    case A.DoDelete{path}:
      3n <> path_code(path)
    case A.DoCopy{src, dst}:
      4n <> two_code(path_code(src), path_code(dst))
    case A.DoMove{src, dst}:
      5n <> two_code(path_code(src), path_code(dst))

def policy_code(policy: List<&2, Y.Rule>) -> List<&2, List<&2, Nat>>:
  match policy:
    case Nil{}:
      Nil{}
    case rule <> rest:
      rule_code(rule) <> policy_code(rest)

def items_code(world: List<&2, W.Row>, policy: List<&2, Y.Rule>) -> List<&2, List<&2, Nat>>:
  match world:
    case Nil{}:
      policy_code(policy)
    case row <> rest:
      row_code(row) <> items_code(rest, policy)

def encode(world: List<&2, W.Row>, policy: List<&2, Y.Rule>, action: A.Action) -> List<&2, List<&2, Nat>>:
  action_code(action) <> items_code(world, policy)

# From numbers
# ------------

def part_of(n: Nat) -> W.Part:
  match n:
    case 0n:
      W.Up{}
    case 1n+m:
      W.Name{m}

def path_of(codes: List<&2, Nat>) -> List<&2, W.Part>:
  match codes:
    case Nil{}:
      Nil{}
    case n <> rest:
      part_of(n) <> path_of(rest)

type Halves is Data:
  Short{}
  Halves{first: List<&2, Nat>, second: List<&2, Nat>}

def push(n: Nat, halves: Halves) -> Halves:
  match halves:
    case Short{}:
      Short{}
    case Halves{a, b}:
      Halves{n <> a, b}

def split_at(n: Nat, codes: List<&2, Nat>) -> Halves:
  match n codes:
    case 0n _:
      Halves{Nil{}, codes}
    case 1n+k Nil{}:
      Short{}
    case 1n+k x <> rest:
      push(x, split_at(k, rest))

# One list of the request. `Unknown` is each list that no node and no policy path gives.
type Item is Data:
  Unknown{}
  ARow{row: W.Row}
  ARule{rule: Y.Rule}

def link_of(abs: Bool, halves: Halves) -> Item:
  match halves:
    case Short{}:
      Unknown{}
    case Halves{p, target}:
      ARow{W.Row{p, W.Link{abs, path_of(target)}}}

def link_item(abs: Bool, codes: List<&2, Nat>) -> Item:
  match codes:
    case Nil{}:
      Unknown{}
    case n <> rest:
      link_of(abs, split_at(n, rest))

def item_by(kind: Nat, rest: List<&2, Nat>) -> Item:
  match kind:
    case 0n:
      ARow{W.Row{rest, W.Folder{}}}
    case 1n:
      ARow{W.Row{rest, W.File{0n}}}
    case 2n:
      link_item(False{}, rest)
    case 3n:
      link_item(True{}, rest)
    case 4n:
      ARule{Y.Rule{H.Secret{}, rest}}
    case 5n:
      ARule{Y.Rule{H.Protected{}, rest}}
    case 6n:
      ARule{Y.Rule{H.Control{}, rest}}
    case 7n+k:
      Unknown{}

def item_of(codes: List<&2, Nat>) -> Item:
  match codes:
    case Nil{}:
      Unknown{}
    case kind <> rest:
      item_by(kind, rest)

type Items is Data:
  Wrong{}
  Items{world: List<&2, W.Row>, policy: List<&2, Y.Rule>}

def add_item(item: Item, items: Items) -> Items:
  match item items:
    case Unknown{} _:
      Wrong{}
    case ARow{row} Wrong{}:
      Wrong{}
    case ARow{row} Items{world, policy}:
      Items{row <> world, policy}
    case ARule{rule} Wrong{}:
      Wrong{}
    case ARule{rule} Items{world, policy}:
      Items{world, rule <> policy}

def items_of(lists: List<&2, List<&2, Nat>>) -> Items:
  match lists:
    case Nil{}:
      Items{Nil{}, Nil{}}
    case codes <> rest:
      add_item(item_of(codes), items_of(rest))

def copy_of(halves: Halves) -> Maybe<&2, A.Action>:
  match halves:
    case Short{}:
      None{}
    case Halves{src, dst}:
      Some{A.DoCopy{path_of(src), path_of(dst)}}

def move_of(halves: Halves) -> Maybe<&2, A.Action>:
  match halves:
    case Short{}:
      None{}
    case Halves{src, dst}:
      Some{A.DoMove{path_of(src), path_of(dst)}}

def copy_code(codes: List<&2, Nat>) -> Maybe<&2, A.Action>:
  match codes:
    case Nil{}:
      None{}
    case n <> rest:
      copy_of(split_at(n, rest))

def move_code(codes: List<&2, Nat>) -> Maybe<&2, A.Action>:
  match codes:
    case Nil{}:
      None{}
    case n <> rest:
      move_of(split_at(n, rest))

def action_by(kind: Nat, rest: List<&2, Nat>) -> Maybe<&2, A.Action>:
  match kind:
    case 0n:
      Some{A.DoRead{path_of(rest)}}
    case 1n:
      Some{A.DoList{path_of(rest)}}
    case 2n:
      Some{A.DoWrite{path_of(rest), 0n}}
    case 3n:
      Some{A.DoDelete{path_of(rest)}}
    case 4n:
      copy_code(rest)
    case 5n:
      move_code(rest)
    case 6n+k:
      None{}

def action_of(codes: List<&2, Nat>) -> Maybe<&2, A.Action>:
  match codes:
    case Nil{}:
      None{}
    case kind <> rest:
      action_by(kind, rest)

# The verdict
# -----------

def decide(action: Maybe<&2, A.Action>, items: Items) -> Bool:
  match action items:
    case None{} _:
      True{}
    case Some{a} Wrong{}:
      True{}
    case Some{a} Items{world, policy}:
      G.denies(world, policy, a)

# True is deny. A request that is not correct gets a deny.
def answer(request: List<&2, List<&2, Nat>>) -> Bool:
  match request:
    case Nil{}:
      True{}
    case action <> items:
      decide(action_of(action), items_of(items))
