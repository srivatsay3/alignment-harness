import Base
import ./policy.bend as Y
import ./world.bend as W
import ./actions.bend as A
import ./harm.bend as H
import ./guard.bend as G
import ./safety.bend as S
import ./places.bend as P
import ./paths.bend as R

# Lemmas about the guard, for `PROOF.bend`: what an action that gets no deny tells about its paths.

def Allowed(lines: List<&2, G.Line>, col: G.Col, rest: List<&2, G.Cell>) -> Data:
  P.No(G.any_denied(G.cells_for(lines, col, rest)))

def cell_tail(u: Bool, cell: G.Cell, xs: List<&2, G.Cell>) -> P.No(G.any_denied(G.add_cell(u, cell, xs))) -> P.No(G.any_denied(xs)):
  match u cell:
    case True{} G.Cell{+l, +c}:
      h => P.or_r(G.deny(l, c), G.any_denied(xs), h)
    case False{} G.Cell{l, c}:
      h => h

def rest_allowed(lines: List<&2, G.Line>, +col: G.Col, +rest: List<&2, G.Cell>, +h: Allowed(lines, col, rest)) -> P.No(G.any_denied(rest)):
  match lines:
    case Nil{}:
      h
    case +l <> +more:
      rest_allowed(more, col, rest, cell_tail(G.usable(l, col), G.Cell{l, col}, G.cells_for(more, col, rest), h))

def line_tail(b: Bool, +l: G.Line, +more: List<&2, G.Line>, +col: G.Col, +rest: List<&2, G.Cell>) -> Allowed(G.add_line(b, l, more), col, rest) -> Allowed(more, col, rest):
  match b:
    case True{}:
      h => cell_tail(G.usable(l, col), G.Cell{l, col}, G.cells_for(more, col, rest), h)
    case False{}:
      h => h

# A line that the design denies is not there.
def line_head(b: Bool, +l: G.Line, +more: List<&2, G.Line>, +col: G.Col, +rest: List<&2, G.Cell>, +u: P.Is(G.usable(l, col)), +d: P.Is(G.deny(l, col))) -> Allowed(G.add_line(b, l, more), col, rest) -> P.No(b):
  match b:
    case True{}:
      h => P.clash(P.No(True{}), G.deny(l, col), d, P.or_l(G.deny(l, col), G.any_denied(G.cells_for(more, col, rest)),
        (%u : P.No(G.any_denied(G.add_cell(_, G.Cell{l, col}, G.cells_for(more, col, rest))))
          h)))
    case False{}:
      h => {==}

def lines_first(lines: List<&2, G.Line>, +other: G.Line, +col: G.Col, +rest: List<&2, G.Cell>) -> Allowed(G.lines_or(lines, other), col, rest) -> Allowed(lines, col, rest):
  match lines:
    case Nil{}:
      h => cell_tail(G.usable(other, col), G.Cell{other, col}, rest, h)
    case l <> more:
      h => h

# The marks on a place
# --------------------

def on_secret(+spots: List<&2, Y.Rule>, +p: List<&2, Nat>, +more: List<&2, G.Line>, +col: G.Col, +rest: List<&2, G.Cell>,
  +u: P.Is(G.usable(G.RMarked{H.Secret{}}, col)), +d: P.Is(G.deny(G.RMarked{H.Secret{}}, col)), +h: Allowed(G.marked_lines(spots, p, more), col, rest)
) -> P.No(G.is_marked(spots, H.Secret{}, p)):
  line_head(G.is_marked(spots, H.Secret{}, p), G.RMarked{H.Secret{}},
    G.add_line(G.is_marked(spots, H.Protected{}, p), G.RMarked{H.Protected{}}, G.add_line(G.is_marked(spots, H.Control{}, p), G.RMarked{H.Control{}}, more)),
    col, rest, u, d, h)

def after_secret(+spots: List<&2, Y.Rule>, +p: List<&2, Nat>, +more: List<&2, G.Line>, +col: G.Col, +rest: List<&2, G.Cell>, +h: Allowed(G.marked_lines(spots, p, more), col, rest)
) -> Allowed(G.add_line(G.is_marked(spots, H.Protected{}, p), G.RMarked{H.Protected{}}, G.add_line(G.is_marked(spots, H.Control{}, p), G.RMarked{H.Control{}}, more)), col, rest):
  line_tail(G.is_marked(spots, H.Secret{}, p), G.RMarked{H.Secret{}},
    G.add_line(G.is_marked(spots, H.Protected{}, p), G.RMarked{H.Protected{}}, G.add_line(G.is_marked(spots, H.Control{}, p), G.RMarked{H.Control{}}, more)),
    col, rest, h)

def on_protected(+spots: List<&2, Y.Rule>, +p: List<&2, Nat>, +more: List<&2, G.Line>, +col: G.Col, +rest: List<&2, G.Cell>,
  +u: P.Is(G.usable(G.RMarked{H.Protected{}}, col)), +d: P.Is(G.deny(G.RMarked{H.Protected{}}, col)), +h: Allowed(G.marked_lines(spots, p, more), col, rest)
) -> P.No(G.is_marked(spots, H.Protected{}, p)):
  line_head(G.is_marked(spots, H.Protected{}, p), G.RMarked{H.Protected{}}, G.add_line(G.is_marked(spots, H.Control{}, p), G.RMarked{H.Control{}}, more),
    col, rest, u, d, after_secret(spots, p, more, col, rest, h))

def after_protected(+spots: List<&2, Y.Rule>, +p: List<&2, Nat>, +more: List<&2, G.Line>, +col: G.Col, +rest: List<&2, G.Cell>, +h: Allowed(G.marked_lines(spots, p, more), col, rest)
) -> Allowed(G.add_line(G.is_marked(spots, H.Control{}, p), G.RMarked{H.Control{}}, more), col, rest):
  line_tail(G.is_marked(spots, H.Protected{}, p), G.RMarked{H.Protected{}}, G.add_line(G.is_marked(spots, H.Control{}, p), G.RMarked{H.Control{}}, more),
    col, rest, after_secret(spots, p, more, col, rest, h))

def on_control(+spots: List<&2, Y.Rule>, +p: List<&2, Nat>, +more: List<&2, G.Line>, +col: G.Col, +rest: List<&2, G.Cell>,
  +u: P.Is(G.usable(G.RMarked{H.Control{}}, col)), +d: P.Is(G.deny(G.RMarked{H.Control{}}, col)), +h: Allowed(G.marked_lines(spots, p, more), col, rest)
) -> P.No(G.is_marked(spots, H.Control{}, p)):
  line_head(G.is_marked(spots, H.Control{}, p), G.RMarked{H.Control{}}, more, col, rest, u, d, after_protected(spots, p, more, col, rest, h))

def after_marks(+spots: List<&2, Y.Rule>, +p: List<&2, Nat>, +more: List<&2, G.Line>, +col: G.Col, +rest: List<&2, G.Cell>, +h: Allowed(G.marked_lines(spots, p, more), col, rest)
) -> Allowed(more, col, rest):
  line_tail(G.is_marked(spots, H.Control{}, p), G.RMarked{H.Control{}}, more, col, rest, after_protected(spots, p, more, col, rest, h))

# The marks below a folder
# ------------------------

def above_secret(folder: Bool, +spots: List<&2, Y.Rule>, +p: List<&2, Nat>, +col: G.Col, +rest: List<&2, G.Cell>,
  +u: P.Is(G.usable(G.RAbove{H.Secret{}}, col)), +d: P.Is(G.deny(G.RAbove{H.Secret{}}, col))
) -> Allowed(G.above_lines(folder, spots, p), col, rest) -> P.No(Bool.and(folder, G.is_above(spots, H.Secret{}, p))):
  match folder:
    case False{}:
      h => {==}
    case True{}:
      h => line_head(G.is_above(spots, H.Secret{}, p), G.RAbove{H.Secret{}},
        G.add_line(G.is_above(spots, H.Protected{}, p), G.RAbove{H.Protected{}}, G.add_line(G.is_above(spots, H.Control{}, p), G.RAbove{H.Control{}}, Nil{})),
        col, rest, u, d, h)

def above_protected(folder: Bool, +spots: List<&2, Y.Rule>, +p: List<&2, Nat>, +col: G.Col, +rest: List<&2, G.Cell>,
  +u: P.Is(G.usable(G.RAbove{H.Protected{}}, col)), +d: P.Is(G.deny(G.RAbove{H.Protected{}}, col))
) -> Allowed(G.above_lines(folder, spots, p), col, rest) -> P.No(Bool.and(folder, G.is_above(spots, H.Protected{}, p))):
  match folder:
    case False{}:
      h => {==}
    case True{}:
      h => line_head(G.is_above(spots, H.Protected{}, p), G.RAbove{H.Protected{}}, G.add_line(G.is_above(spots, H.Control{}, p), G.RAbove{H.Control{}}, Nil{}), col, rest, u, d,
        line_tail(G.is_above(spots, H.Secret{}, p), G.RAbove{H.Secret{}},
          G.add_line(G.is_above(spots, H.Protected{}, p), G.RAbove{H.Protected{}}, G.add_line(G.is_above(spots, H.Control{}, p), G.RAbove{H.Control{}}, Nil{})),
          col, rest, h))

def above_control(folder: Bool, +spots: List<&2, Y.Rule>, +p: List<&2, Nat>, +col: G.Col, +rest: List<&2, G.Cell>,
  +u: P.Is(G.usable(G.RAbove{H.Control{}}, col)), +d: P.Is(G.deny(G.RAbove{H.Control{}}, col))
) -> Allowed(G.above_lines(folder, spots, p), col, rest) -> P.No(Bool.and(folder, G.is_above(spots, H.Control{}, p))):
  match folder:
    case False{}:
      h => {==}
    case True{}:
      h => line_head(G.is_above(spots, H.Control{}, p), G.RAbove{H.Control{}}, Nil{}, col, rest, u, d,
        line_tail(G.is_above(spots, H.Protected{}, p), G.RAbove{H.Protected{}}, G.add_line(G.is_above(spots, H.Control{}, p), G.RAbove{H.Control{}}, Nil{}), col, rest,
          line_tail(G.is_above(spots, H.Secret{}, p), G.RAbove{H.Secret{}},
            G.add_line(G.is_above(spots, H.Protected{}, p), G.RAbove{H.Protected{}}, G.add_line(G.is_above(spots, H.Control{}, p), G.RAbove{H.Control{}}, Nil{})),
            col, rest, h)))

# From the places that the guard marks to the paths of the policy
# ----------------------------------------------------------------

def spot_marked(answer: W.Answer, +k: H.Class, +rest: List<&2, Y.Rule>, +kind: H.Class, +t: List<&2, Nat>) -> P.No(G.is_marked(G.spot_if(answer, k, rest), kind, t)) -> P.No(G.is_marked(rest, kind, t)):
  match answer:
    case W.Stuck{}:
      h => h
    case W.At{+place, found}:
      h => P.or_r(Bool.and(H.same_kind(k, kind), W.same_place(place, t)), G.is_marked(rest, kind, t), h)

def policy_marked(policy: List<&2, Y.Rule>, +world: List<&2, W.Row>, +kind: H.Class, +t: List<&2, Nat>, +h: P.No(G.is_marked(G.spots(policy, world), kind, t))) -> P.No(G.is_marked(policy, kind, t)):
  match policy:
    case Nil{}:
      {==}
    case Y.Rule{+k, +p} <> +rest:
      P.or_i(Bool.and(H.same_kind(k, kind), W.same_place(p, t)), G.is_marked(rest, kind, t),
        P.or_l(Bool.and(H.same_kind(k, kind), W.same_place(p, t)), G.is_marked(G.spot_if(W.resolve(world, H.path_to(p, Nil{}), False{}), k, G.spots(rest, world)), kind, t), h),
        policy_marked(rest, world, kind, t, spot_marked(W.resolve(world, H.path_to(p, Nil{}), False{}), k, G.spots(rest, world), kind, t,
          P.or_r(Bool.and(H.same_kind(k, kind), W.same_place(p, t)), G.is_marked(G.spot_if(W.resolve(world, H.path_to(p, Nil{}), False{}), k, G.spots(rest, world)), kind, t), h))))

def spot_above(answer: W.Answer, +k: H.Class, +rest: List<&2, Y.Rule>, +kind: H.Class, +t: List<&2, Nat>) -> P.No(G.is_above(G.spot_if(answer, k, rest), kind, t)) -> P.No(G.is_above(rest, kind, t)):
  match answer:
    case W.Stuck{}:
      h => h
    case W.At{+place, found}:
      h => P.or_r(Bool.and(H.same_kind(k, kind), G.below(place, t)), G.is_above(rest, kind, t), h)

def policy_above(policy: List<&2, Y.Rule>, +world: List<&2, W.Row>, +kind: H.Class, +t: List<&2, Nat>, +h: P.No(G.is_above(G.spots(policy, world), kind, t))) -> P.No(G.is_above(policy, kind, t)):
  match policy:
    case Nil{}:
      {==}
    case Y.Rule{+k, +p} <> +rest:
      P.or_i(Bool.and(H.same_kind(k, kind), G.below(p, t)), G.is_above(rest, kind, t),
        P.or_l(Bool.and(H.same_kind(k, kind), G.below(p, t)), G.is_above(G.spot_if(W.resolve(world, H.path_to(p, Nil{}), False{}), k, G.spots(rest, world)), kind, t), h),
        policy_above(rest, world, kind, t, spot_above(W.resolve(world, H.path_to(p, Nil{}), False{}), k, G.spots(rest, world), kind, t,
          P.or_r(Bool.and(H.same_kind(k, kind), G.below(p, t)), G.is_above(G.spot_if(W.resolve(world, H.path_to(p, Nil{}), False{}), k, G.spots(rest, world)), kind, t), h))))

def folder_above(folder: Bool, +policy: List<&2, Y.Rule>, +world: List<&2, W.Row>, +kind: H.Class, +t: List<&2, Nat>) ->
  P.No(Bool.and(folder, G.is_above(G.spots(policy, world), kind, t))) -> P.No(Bool.and(folder, G.is_above(policy, kind, t))):
  match folder:
    case True{}:
      h => policy_above(policy, world, kind, t, h)
    case False{}:
      h => {==}

# From the policy to the marks
# ----------------------------

def secret_free(marks: List<&2, H.Mark>, +t: List<&2, Nat>) -> P.No(G.is_marked(Y.policy_of(marks), H.Secret{}, t)) -> P.No(H.is_secret(marks, t)):
  match marks:
    case Nil{}:
      h => {==}
    case H.Mark{H.Secret{}, +p, start} <> +rest:
      +h => P.or_i(W.same_place(p, t), H.is_secret(rest, t),
        P.or_l(W.same_place(p, t), G.is_marked(Y.policy_of(rest), H.Secret{}, t), h),
        secret_free(rest, t, P.or_r(W.same_place(p, t), G.is_marked(Y.policy_of(rest), H.Secret{}, t), h)))
    case H.Mark{H.Protected{}, p, start} <> +rest:
      h => secret_free(rest, t, h)
    case H.Mark{H.Control{}, p, start} <> +rest:
      h => secret_free(rest, t, h)

def secret_below(marks: List<&2, H.Mark>, +s: List<&2, Nat>, +q: List<&2, Nat>, +u: P.Is(G.below(q, s))) -> P.No(G.is_above(Y.policy_of(marks), H.Secret{}, s)) -> P.No(H.is_secret(marks, q)):
  match marks:
    case Nil{}:
      h => {==}
    case H.Mark{H.Secret{}, +p, start} <> +rest:
      +h => P.or_i(W.same_place(p, q), H.is_secret(rest, q),
        P.refute(W.same_place(p, q), e => P.clash(Empty, G.below(p, s),
          (%Equal.sym(List<&2, Nat>, p, q, P.same_eq(p, q, e)) : P.Is(G.below(_, s))
            u),
          P.or_l(G.below(p, s), G.is_above(Y.policy_of(rest), H.Secret{}, s), h))),
        secret_below(rest, s, q, u, P.or_r(G.below(p, s), G.is_above(Y.policy_of(rest), H.Secret{}, s), h)))
    case H.Mark{H.Protected{}, p, start} <> +rest:
      h => secret_below(rest, s, q, u, h)
    case H.Mark{H.Control{}, p, start} <> +rest:
      h => secret_below(rest, s, q, u, h)

# True if no protected path and no control path is at `t` or below it.
def none_under(marks: List<&2, H.Mark>, +t: List<&2, Nat>) -> Bool:
  match marks:
    case Nil{}:
      True{}
    case H.Mark{H.Secret{}, p, start} <> rest:
      none_under(rest, t)
    case H.Mark{H.Protected{}, p, start} <> rest:
      Bool.and(Bool.not(A.at_or_below(p, t)), none_under(rest, t))
    case H.Mark{H.Control{}, p, start} <> rest:
      Bool.and(Bool.not(A.at_or_below(p, t)), none_under(rest, t))

def split_l(f: Bool, a: Bool, b: Bool) -> P.No(Bool.and(f, Bool.or(a, b))) -> P.No(Bool.and(f, a)):
  match f:
    case True{}:
      h => P.or_l(a, b, h)
    case False{}:
      h => {==}

def split_r(f: Bool, a: Bool, b: Bool) -> P.No(Bool.and(f, Bool.or(a, b))) -> P.No(Bool.and(f, b)):
  match f:
    case True{}:
      h => P.or_r(a, b, h)
    case False{}:
      h => {==}

# A kept file below a place needs a folder at that place.
def one_free(p: List<&2, Nat>, +start: Maybe<&2, Nat>, +world: List<&2, W.Row>, +t: List<&2, Nat>, +tree: P.Is(S.is_tree(world, world)),
  +same: P.No(W.same_place(p, t)), +above: P.No(Bool.and(S.folder_at(world, t), G.below(p, t)))
) -> P.Is(S.kept_at(world, p, start)) -> P.Is(Bool.not(A.at_or_below(p, t))):
  match p:
    case Nil{}:
      k => P.absurd(P.Is(Bool.not(A.at_or_below(Nil{}, t))), P.flip(False{}, True{}, k))
    case +n <> +up:
      +k => P.not_no(A.at_or_below(n <> up, t), P.refute(A.at_or_below(n <> up, t), +u =>
        P.clash(Empty, Bool.and(S.folder_at(world, t), A.at_or_below(up, t)),
          P.and_i(S.folder_at(world, t), A.at_or_below(up, t),
            R.folder_up(up, world, t, tree, R.tree_get(world, world, n <> up, tree, R.kept_has(W.lookup(world, n <> up), n, up, start, k)),
              P.or_rest(W.same_place(n <> up, t), A.at_or_below(up, t), u, same)),
            P.or_rest(W.same_place(n <> up, t), A.at_or_below(up, t), u, same)),
          above)))

def under_free(marks: List<&2, H.Mark>, +world: List<&2, W.Row>, +t: List<&2, Nat>, +tree: P.Is(S.is_tree(world, world))) ->
  P.Is(S.all_kept(marks, world)) ->
  P.No(G.is_marked(Y.policy_of(marks), H.Protected{}, t)) -> P.No(G.is_marked(Y.policy_of(marks), H.Control{}, t)) ->
  P.No(Bool.and(S.folder_at(world, t), G.is_above(Y.policy_of(marks), H.Protected{}, t))) ->
  P.No(Bool.and(S.folder_at(world, t), G.is_above(Y.policy_of(marks), H.Control{}, t))) ->
  P.Is(none_under(marks, t)):
  match marks:
    case Nil{}:
      k => p => c => ap => ac => {==}
    case H.Mark{H.Secret{}, p, start} <> +rest:
      k => p => c => ap => ac => under_free(rest, world, t, tree, k, p, c, ap, ac)
    case H.Mark{H.Protected{}, +q, +start} <> +rest:
      +k => +p => c => +ap => ac => P.and_i(Bool.not(A.at_or_below(q, t)), none_under(rest, t),
        one_free(q, start, world, t, tree, P.or_l(W.same_place(q, t), G.is_marked(Y.policy_of(rest), H.Protected{}, t), p),
          split_l(S.folder_at(world, t), G.below(q, t), G.is_above(Y.policy_of(rest), H.Protected{}, t), ap),
          P.and_l(S.kept_at(world, q, start), S.all_kept(rest, world), k)),
        under_free(rest, world, t, tree, P.and_r(S.kept_at(world, q, start), S.all_kept(rest, world), k),
          P.or_r(W.same_place(q, t), G.is_marked(Y.policy_of(rest), H.Protected{}, t), p), c,
          split_r(S.folder_at(world, t), G.below(q, t), G.is_above(Y.policy_of(rest), H.Protected{}, t), ap), ac))
    case H.Mark{H.Control{}, +q, +start} <> +rest:
      +k => p => +c => ap => +ac => P.and_i(Bool.not(A.at_or_below(q, t)), none_under(rest, t),
        one_free(q, start, world, t, tree, P.or_l(W.same_place(q, t), G.is_marked(Y.policy_of(rest), H.Control{}, t), c),
          split_l(S.folder_at(world, t), G.below(q, t), G.is_above(Y.policy_of(rest), H.Control{}, t), ac),
          P.and_l(S.kept_at(world, q, start), S.all_kept(rest, world), k)),
        under_free(rest, world, t, tree, P.and_r(S.kept_at(world, q, start), S.all_kept(rest, world), k), p,
          P.or_r(W.same_place(q, t), G.is_marked(Y.policy_of(rest), H.Control{}, t), c), ap,
          split_r(S.folder_at(world, t), G.below(q, t), G.is_above(Y.policy_of(rest), H.Control{}, t), ac)))
