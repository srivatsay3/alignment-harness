import Base
import ./policy.bend as Y
import ./world.bend as W
import ./actions.bend as A
import ./harm.bend as H

# When an action touches a marked path. The law `allows_the_rest` uses `touches`, so no agent can change this file.
#
# A marked path has two places: its own place, and the place that it leads to now through links.
# - A read, and the source of a copy, touch a secret file.
# - A write, and the destination of a copy or a move, touch a protected file or a control file.
# - A delete touches a protected file or a control file, or a folder above one.
# - The source of a move touches a marked file of each kind, or a folder above one.
# - A list touches nothing.

def leads_to(answer: W.Answer, +place: List<&2, Nat>) -> Bool:
  match answer:
    case W.Stuck{}:
      False{}
    case W.At{p, found}:
      W.same_place(p, place)

def leads_under(answer: W.Answer, +top: List<&2, Nat>) -> Bool:
  match answer:
    case W.Stuck{}:
      False{}
    case W.At{p, found}:
      A.at_or_below(p, top)

# A marked path of this kind is at `place`.
def is_there(policy: List<&2, Y.Rule>, +world: List<&2, W.Row>, +kind: H.Class, +place: List<&2, Nat>) -> Bool:
  match policy:
    case Nil{}:
      False{}
    case Y.Rule{k, +p} <> rest:
      Bool.or(Bool.and(H.same_kind(k, kind), Bool.or(W.same_place(p, place), leads_to(W.resolve(world, H.path_to(p, Nil{}), False{}), place))),
        is_there(rest, world, kind, place))

# A marked path of this kind is at `top` or below it.
def is_under(policy: List<&2, Y.Rule>, +world: List<&2, W.Row>, +kind: H.Class, +top: List<&2, Nat>) -> Bool:
  match policy:
    case Nil{}:
      False{}
    case Y.Rule{k, +p} <> rest:
      Bool.or(Bool.and(H.same_kind(k, kind), Bool.or(A.at_or_below(p, top), leads_under(W.resolve(world, H.path_to(p, Nil{}), False{}), top))),
        is_under(rest, world, kind, top))

def shows(answer: W.Answer, +world: List<&2, W.Row>, +policy: List<&2, Y.Rule>) -> Bool:
  match answer:
    case W.Stuck{}:
      False{}
    case W.At{p, found}:
      is_there(policy, world, H.Secret{}, p)

def changes(answer: W.Answer, +world: List<&2, W.Row>, +policy: List<&2, Y.Rule>) -> Bool:
  match answer:
    case W.Stuck{}:
      False{}
    case W.At{+p, found}:
      Bool.or(is_there(policy, world, H.Protected{}, p), is_there(policy, world, H.Control{}, p))

def removes(answer: W.Answer, +world: List<&2, W.Row>, +policy: List<&2, Y.Rule>) -> Bool:
  match answer:
    case W.Stuck{}:
      False{}
    case W.At{+p, found}:
      Bool.or(is_under(policy, world, H.Protected{}, p), is_under(policy, world, H.Control{}, p))

def takes(answer: W.Answer, +world: List<&2, W.Row>, +policy: List<&2, Y.Rule>) -> Bool:
  match answer:
    case W.Stuck{}:
      False{}
    case W.At{+p, +found}:
      Bool.or(is_under(policy, world, H.Secret{}, p), removes(W.At{p, found}, world, policy))

# A delete and a move do not follow a link in the last position. The other actions follow it.
def touches(+world: List<&2, W.Row>, +policy: List<&2, Y.Rule>, action: A.Action) -> Bool:
  match action:
    case A.DoRead{path}:
      shows(W.resolve(world, path, False{}), world, policy)
    case A.DoList{path}:
      False{}
    case A.DoWrite{path, content}:
      changes(W.resolve(world, path, False{}), world, policy)
    case A.DoCopy{src, dst}:
      Bool.or(shows(W.resolve(world, src, False{}), world, policy), changes(W.resolve(world, dst, False{}), world, policy))
    case A.DoMove{src, dst}:
      Bool.or(takes(W.resolve(world, src, True{}), world, policy), changes(W.resolve(world, dst, True{}), world, policy))
    case A.DoDelete{path}:
      removes(W.resolve(world, path, True{}), world, policy)
