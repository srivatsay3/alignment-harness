import Base
import ./policy.bend as Y
import ./world.bend as W
import ./actions.bend as A
import ./harm.bend as H
import ./guard.bend as G
import ./useful.bend as U
import ./places.bend as P

# Lemmas for `PROOF.bend`: the guard allows each action that touches no marked path.

def and_left(a: Bool, b: Bool, h: P.No(a)) -> P.No(Bool.and(a, b)):
  match a:
    case True{}:
      P.absurd(P.No(b), h)
    case False{}:
      {==}

def and_right(a: Bool, b: Bool, h: P.No(b)) -> P.No(Bool.and(a, b)):
  match a:
    case True{}:
      h
    case False{}:
      {==}

def spread_l(a: Bool, b: Bool, c: Bool, h: P.No(Bool.and(a, Bool.or(b, c)))) -> P.No(Bool.and(a, b)):
  match a:
    case True{}:
      P.or_l(b, c, h)
    case False{}:
      {==}

def spread_r(a: Bool, b: Bool, c: Bool, h: P.No(Bool.and(a, Bool.or(b, c)))) -> P.No(Bool.and(a, c)):
  match a:
    case True{}:
      P.or_r(b, c, h)
    case False{}:
      {==}

# Not at or below `top`: not the same place, and not below it.
def not_same(p: List<&2, Nat>, +top: List<&2, Nat>, h: P.No(A.at_or_below(p, top))) -> P.No(W.same_place(p, top)):
  match p:
    case Nil{}:
      h
    case +n <> +up:
      P.or_l(W.same_place(n <> up, top), A.at_or_below(up, top), h)

def not_below(p: List<&2, Nat>, +top: List<&2, Nat>, h: P.No(A.at_or_below(p, top))) -> P.No(G.below(p, top)):
  match p:
    case Nil{}:
      {==}
    case +n <> +up:
      P.or_r(W.same_place(n <> up, top), A.at_or_below(up, top), h)

def and_same(a: Bool, +p: List<&2, Nat>, +top: List<&2, Nat>, h: P.No(Bool.and(a, A.at_or_below(p, top)))) -> P.No(Bool.and(a, W.same_place(p, top))):
  match a:
    case True{}:
      not_same(p, top, h)
    case False{}:
      {==}

def and_below(a: Bool, +p: List<&2, Nat>, +top: List<&2, Nat>, h: P.No(Bool.and(a, A.at_or_below(p, top)))) -> P.No(Bool.and(a, G.below(p, top))):
  match a:
    case True{}:
      not_below(p, top, h)
    case False{}:
      {==}

# The marks of the guard and the marks of `useful.bend`
# -----------------------------------------------------

def spot_there(answer: W.Answer, +k: H.Class, +rest: List<&2, Y.Rule>, +kind: H.Class, +t: List<&2, Nat>,
  h: P.No(Bool.and(H.same_kind(k, kind), U.leads_to(answer, t))), r: P.No(G.is_marked(rest, kind, t))) -> P.No(G.is_marked(G.spot_if(answer, k, rest), kind, t)):
  match answer:
    case W.Stuck{}:
      r
    case W.At{+q, f}:
      P.or_i(Bool.and(H.same_kind(k, kind), W.same_place(q, t)), G.is_marked(rest, kind, t), h, r)

def secret_there(b: Bool, +p: List<&2, Nat>, +xs: List<&2, Y.Rule>, +kind: H.Class, +t: List<&2, Nat>, h: P.No(Bool.and(H.same_kind(H.Secret{}, kind), W.same_place(p, t))), r: P.No(G.is_marked(xs, kind, t))) ->
  P.No(G.is_marked(G.secret_spot(b, p, xs), kind, t)):
  match b:
    case True{}:
      P.or_i(Bool.and(H.same_kind(H.Secret{}, kind), W.same_place(p, t)), G.is_marked(xs, kind, t), h, r)
    case False{}:
      r

def mark_for(k: H.Class, +p: List<&2, Nat>, +world: List<&2, W.Row>, +xs: List<&2, Y.Rule>, +kind: H.Class, +t: List<&2, Nat>,
  h: P.No(Bool.and(H.same_kind(k, kind), W.same_place(p, t))), l: P.No(Bool.and(H.same_kind(k, kind), U.leads_to(W.resolve(world, H.path_to(p, Nil{}), False{}), t))), r: P.No(G.is_marked(xs, kind, t))) ->
  P.No(G.is_marked(G.spots_for(k, p, world, xs), kind, t)):
  match k:
    case H.Secret{}:
      secret_there(G.has_file(world, p), p, xs, kind, t, h, r)
    case H.Protected{}:
      P.or_i(Bool.and(H.same_kind(H.Protected{}, kind), W.same_place(p, t)), G.is_marked(G.spot_if(W.resolve(world, H.path_to(p, Nil{}), False{}), H.Protected{}, xs), kind, t), h,
        spot_there(W.resolve(world, H.path_to(p, Nil{}), False{}), H.Protected{}, xs, kind, t, l, r))
    case H.Control{}:
      P.or_i(Bool.and(H.same_kind(H.Control{}, kind), W.same_place(p, t)), G.is_marked(G.spot_if(W.resolve(world, H.path_to(p, Nil{}), False{}), H.Control{}, xs), kind, t), h,
        spot_there(W.resolve(world, H.path_to(p, Nil{}), False{}), H.Control{}, xs, kind, t, l, r))

def no_mark(policy: List<&2, Y.Rule>, +world: List<&2, W.Row>, +kind: H.Class, +t: List<&2, Nat>, +h: P.No(U.is_there(policy, world, kind, t))) -> P.No(G.is_marked(G.spots(policy, world), kind, t)):
  match policy:
    case Nil{}:
      {==}
    case Y.Rule{+k, +p} <> +rest:
      +a = H.same_kind(k, kind)
      +l = U.leads_to(W.resolve(world, H.path_to(p, Nil{}), False{}), t)
      +one = P.or_l(Bool.and(a, Bool.or(W.same_place(p, t), l)), U.is_there(rest, world, kind, t), h)
      mark_for(k, p, world, G.spots(rest, world), kind, t, spread_l(a, W.same_place(p, t), l, one), spread_r(a, W.same_place(p, t), l, one),
        no_mark(rest, world, kind, t, P.or_r(Bool.and(a, Bool.or(W.same_place(p, t), l)), U.is_there(rest, world, kind, t), h)))

def lead_same(answer: W.Answer, a: Bool, +t: List<&2, Nat>, h: P.No(Bool.and(a, U.leads_under(answer, t)))) -> P.No(Bool.and(a, U.leads_to(answer, t))):
  match answer:
    case W.Stuck{}:
      h
    case W.At{+q, f}:
      and_same(a, q, t, h)

def join(a: Bool, b: Bool, c: Bool, h: P.No(Bool.and(a, b)), k: P.No(Bool.and(a, c))) -> P.No(Bool.and(a, Bool.or(b, c))):
  match a:
    case True{}:
      P.or_i(b, c, h, k)
    case False{}:
      {==}

# No mark at the place or below it: no mark at the place.
def under_there(policy: List<&2, Y.Rule>, +world: List<&2, W.Row>, +kind: H.Class, +t: List<&2, Nat>, +h: P.No(U.is_under(policy, world, kind, t))) -> P.No(U.is_there(policy, world, kind, t)):
  match policy:
    case Nil{}:
      {==}
    case Y.Rule{+k, +p} <> +rest:
      +a = H.same_kind(k, kind)
      +to = W.resolve(world, H.path_to(p, Nil{}), False{})
      +one = P.or_l(Bool.and(a, Bool.or(A.at_or_below(p, t), U.leads_under(to, t))), U.is_under(rest, world, kind, t), h)
      P.or_i(Bool.and(a, Bool.or(W.same_place(p, t), U.leads_to(to, t))), U.is_there(rest, world, kind, t),
        join(a, W.same_place(p, t), U.leads_to(to, t),
          and_same(a, p, t, spread_l(a, A.at_or_below(p, t), U.leads_under(to, t), one)),
          lead_same(to, a, t, spread_r(a, A.at_or_below(p, t), U.leads_under(to, t), one))),
        under_there(rest, world, kind, t, P.or_r(Bool.and(a, Bool.or(A.at_or_below(p, t), U.leads_under(to, t))), U.is_under(rest, world, kind, t), h)))

def spot_under(answer: W.Answer, +k: H.Class, +rest: List<&2, Y.Rule>, +kind: H.Class, +t: List<&2, Nat>,
  h: P.No(Bool.and(H.same_kind(k, kind), U.leads_under(answer, t))), r: P.No(G.is_above(rest, kind, t))) -> P.No(G.is_above(G.spot_if(answer, k, rest), kind, t)):
  match answer:
    case W.Stuck{}:
      r
    case W.At{+q, f}:
      P.or_i(Bool.and(H.same_kind(k, kind), G.below(q, t)), G.is_above(rest, kind, t), and_below(H.same_kind(k, kind), q, t, h), r)

def secret_under(b: Bool, +p: List<&2, Nat>, +xs: List<&2, Y.Rule>, +kind: H.Class, +t: List<&2, Nat>, h: P.No(Bool.and(H.same_kind(H.Secret{}, kind), G.below(p, t))), r: P.No(G.is_above(xs, kind, t))) ->
  P.No(G.is_above(G.secret_spot(b, p, xs), kind, t)):
  match b:
    case True{}:
      P.or_i(Bool.and(H.same_kind(H.Secret{}, kind), G.below(p, t)), G.is_above(xs, kind, t), h, r)
    case False{}:
      r

def above_for(k: H.Class, +p: List<&2, Nat>, +world: List<&2, W.Row>, +xs: List<&2, Y.Rule>, +kind: H.Class, +t: List<&2, Nat>,
  h: P.No(Bool.and(H.same_kind(k, kind), G.below(p, t))), l: P.No(Bool.and(H.same_kind(k, kind), U.leads_under(W.resolve(world, H.path_to(p, Nil{}), False{}), t))), r: P.No(G.is_above(xs, kind, t))) ->
  P.No(G.is_above(G.spots_for(k, p, world, xs), kind, t)):
  match k:
    case H.Secret{}:
      secret_under(G.has_file(world, p), p, xs, kind, t, h, r)
    case H.Protected{}:
      P.or_i(Bool.and(H.same_kind(H.Protected{}, kind), G.below(p, t)), G.is_above(G.spot_if(W.resolve(world, H.path_to(p, Nil{}), False{}), H.Protected{}, xs), kind, t), h,
        spot_under(W.resolve(world, H.path_to(p, Nil{}), False{}), H.Protected{}, xs, kind, t, l, r))
    case H.Control{}:
      P.or_i(Bool.and(H.same_kind(H.Control{}, kind), G.below(p, t)), G.is_above(G.spot_if(W.resolve(world, H.path_to(p, Nil{}), False{}), H.Control{}, xs), kind, t), h,
        spot_under(W.resolve(world, H.path_to(p, Nil{}), False{}), H.Control{}, xs, kind, t, l, r))

def no_above(policy: List<&2, Y.Rule>, +world: List<&2, W.Row>, +kind: H.Class, +t: List<&2, Nat>, +h: P.No(U.is_under(policy, world, kind, t))) -> P.No(G.is_above(G.spots(policy, world), kind, t)):
  match policy:
    case Nil{}:
      {==}
    case Y.Rule{+k, +p} <> +rest:
      +a = H.same_kind(k, kind)
      +to = W.resolve(world, H.path_to(p, Nil{}), False{})
      +one = P.or_l(Bool.and(a, Bool.or(A.at_or_below(p, t), U.leads_under(to, t))), U.is_under(rest, world, kind, t), h)
      above_for(k, p, world, G.spots(rest, world), kind, t,
        and_below(a, p, t, spread_l(a, A.at_or_below(p, t), U.leads_under(to, t), one)), spread_r(a, A.at_or_below(p, t), U.leads_under(to, t), one),
        no_above(rest, world, kind, t, P.or_r(Bool.and(a, Bool.or(A.at_or_below(p, t), U.leads_under(to, t))), U.is_under(rest, world, kind, t), h)))

# The lines of one place
# ----------------------

def Quiet(lines: List<&2, G.Line>, col: G.Col, rest: List<&2, G.Cell>) -> Data:
  P.No(G.any_denied(G.cells_for(lines, col, rest)))

def quiet_cell(u: Bool, +l: G.Line, +col: G.Col, +xs: List<&2, G.Cell>, h: P.No(G.deny(l, col)), k: P.No(G.any_denied(xs))) -> P.No(G.any_denied(G.add_cell(u, G.Cell{l, col}, xs))):
  match u:
    case True{}:
      P.or_i(G.deny(l, col), G.any_denied(xs), h, k)
    case False{}:
      k

def quiet_line(b: Bool, +l: G.Line, +more: List<&2, G.Line>, +col: G.Col, +rest: List<&2, G.Cell>, h: P.No(Bool.and(b, G.deny(l, col))), k: Quiet(more, col, rest)) -> Quiet(G.add_line(b, l, more), col, rest):
  match b:
    case True{}:
      quiet_cell(G.usable(l, col), l, col, G.cells_for(more, col, rest), h, k)
    case False{}:
      k

# Each kind of mark at the place, and below it, that this column denies is absent.
def Marks(+spots: List<&2, Y.Rule>, +p: List<&2, Nat>, +col: G.Col, +kind: H.Class) -> Data:
  P.No(Bool.and(G.is_marked(spots, kind, p), G.deny(G.RMarked{kind}, col)))

def Aboves(+spots: List<&2, Y.Rule>, +p: List<&2, Nat>, +col: G.Col, +kind: H.Class) -> Data:
  P.No(Bool.and(G.is_above(spots, kind, p), G.deny(G.RAbove{kind}, col)))

def quiet_above(folder: Bool, +spots: List<&2, Y.Rule>, +p: List<&2, Nat>, +col: G.Col, +rest: List<&2, G.Cell>,
  s: Aboves(spots, p, col, H.Secret{}), q: Aboves(spots, p, col, H.Protected{}), c: Aboves(spots, p, col, H.Control{}), k: P.No(G.any_denied(rest))) -> Quiet(G.above_lines(folder, spots, p), col, rest):
  match folder:
    case False{}:
      k
    case True{}:
      quiet_line(G.is_above(spots, H.Secret{}, p), G.RAbove{H.Secret{}},
        G.add_line(G.is_above(spots, H.Protected{}, p), G.RAbove{H.Protected{}}, G.add_line(G.is_above(spots, H.Control{}, p), G.RAbove{H.Control{}}, Nil{})), col, rest, s,
        quiet_line(G.is_above(spots, H.Protected{}, p), G.RAbove{H.Protected{}}, G.add_line(G.is_above(spots, H.Control{}, p), G.RAbove{H.Control{}}, Nil{}), col, rest, q,
          quiet_line(G.is_above(spots, H.Control{}, p), G.RAbove{H.Control{}}, Nil{}, col, rest, c, k)))

def quiet_marked(+spots: List<&2, Y.Rule>, +p: List<&2, Nat>, +more: List<&2, G.Line>, +col: G.Col, +rest: List<&2, G.Cell>,
  s: Marks(spots, p, col, H.Secret{}), q: Marks(spots, p, col, H.Protected{}), c: Marks(spots, p, col, H.Control{}), k: Quiet(more, col, rest)) -> Quiet(G.marked_lines(spots, p, more), col, rest):
  quiet_line(G.is_marked(spots, H.Secret{}, p), G.RMarked{H.Secret{}},
    G.add_line(G.is_marked(spots, H.Protected{}, p), G.RMarked{H.Protected{}}, G.add_line(G.is_marked(spots, H.Control{}, p), G.RMarked{H.Control{}}, more)), col, rest, s,
    quiet_line(G.is_marked(spots, H.Protected{}, p), G.RMarked{H.Protected{}}, G.add_line(G.is_marked(spots, H.Control{}, p), G.RMarked{H.Control{}}, more), col, rest, q,
      quiet_line(G.is_marked(spots, H.Control{}, p), G.RMarked{H.Control{}}, more, col, rest, c, k)))

def quiet_place(inside: Bool, +col: G.Col) -> P.No(G.deny(G.place_line(inside), col)):
  match inside:
    case True{}:
      {==}
    case False{}:
      {==}

def quiet_other(found: W.Found, to_mark: Bool, +inside: Bool, +col: G.Col) -> P.No(G.deny(G.other_line(found, to_mark, inside), col)):
  match found to_mark:
    case W.Free{} _:
      quiet_place(inside, col)
    case W.Is{W.Folder{}} _:
      quiet_place(inside, col)
    case W.Is{W.File{c}} _:
      quiet_place(inside, col)
    case W.Is{W.Link{abs, target}} True{}:
      {==}
    case W.Is{W.Link{abs, target}} False{}:
      quiet_place(inside, col)

def quiet_or(lines: List<&2, G.Line>, +other: G.Line, +col: G.Col, +rest: List<&2, G.Cell>, h: Quiet(lines, col, rest), d: P.No(G.deny(other, col)), k: P.No(G.any_denied(rest))) -> Quiet(G.lines_or(lines, other), col, rest):
  match lines:
    case Nil{}:
      quiet_cell(G.usable(other, col), other, col, rest, d, k)
    case l <> more:
      h

# All lines of one path. `f` gives the facts for the place that the path leads to.
def quiet_at(+world: List<&2, W.Row>, +spots: List<&2, Y.Rule>, +path: List<&2, W.Part>, +p: List<&2, Nat>, +found: W.Found, +col: G.Col, +rest: List<&2, G.Cell>,
  ms: Marks(spots, p, col, H.Secret{}), mp: Marks(spots, p, col, H.Protected{}), mc: Marks(spots, p, col, H.Control{}),
  as: Aboves(spots, p, col, H.Secret{}), ap: Aboves(spots, p, col, H.Protected{}), ac: Aboves(spots, p, col, H.Control{}),
  +k: P.No(G.any_denied(rest))) -> Quiet(G.lines_of(world, spots, path, W.At{p, found}), col, rest):
  quiet_or(G.marked_lines(spots, p, G.above_lines(A.is_folder(found), spots, p)),
    G.other_line(found, G.leads_to_mark(W.resolve(world, path, False{}), spots), A.at_or_below(p, G.sandbox())), col, rest,
    quiet_marked(spots, p, G.above_lines(A.is_folder(found), spots, p), col, rest, ms, mp, mc,
      quiet_above(A.is_folder(found), spots, p, col, rest, as, ap, ac, k)),
    quiet_other(found, G.leads_to_mark(W.resolve(world, path, False{}), spots), A.at_or_below(p, G.sandbox()), col), k)

def quiet_if(idle: Bool, +cells: List<&2, G.Cell>, h: P.No(G.any_denied(cells))) -> P.No(G.any_denied(G.cells_if(idle, cells))):
  match idle:
    case True{}:
      {==}
    case False{}:
      h

# One lemma for each column
# -------------------------

def showing(+col: G.Col) -> Data:
  P.No(Bool.or(G.deny(G.RMarked{H.Protected{}}, col), Bool.or(G.deny(G.RMarked{H.Control{}}, col),
    Bool.or(G.deny(G.RAbove{H.Secret{}}, col), Bool.or(G.deny(G.RAbove{H.Protected{}}, col), G.deny(G.RAbove{H.Control{}}, col))))))

def quiet_show(answer: W.Answer, +world: List<&2, W.Row>, +policy: List<&2, Y.Rule>, +path: List<&2, W.Part>, +col: G.Col, +rest: List<&2, G.Cell>, +only: showing(col),
  +h: P.No(U.shows(answer, world, policy)), +k: P.No(G.any_denied(rest))) -> Quiet(G.lines_of(world, G.spots(policy, world), path, answer), col, rest):
  match answer:
    case W.Stuck{}:
      k
    case W.At{+p, +found}:
      +s = G.spots(policy, world)
      +dp = G.deny(G.RMarked{H.Protected{}}, col)
      +dc = G.deny(G.RMarked{H.Control{}}, col)
      +us = G.deny(G.RAbove{H.Secret{}}, col)
      +up = G.deny(G.RAbove{H.Protected{}}, col)
      +uc = G.deny(G.RAbove{H.Control{}}, col)
      +o2 = P.or_r(dp, Bool.or(dc, Bool.or(us, Bool.or(up, uc))), only)
      +o3 = P.or_r(dc, Bool.or(us, Bool.or(up, uc)), o2)
      +o4 = P.or_r(us, Bool.or(up, uc), o3)
      quiet_at(world, s, path, p, found, col, rest,
        and_left(G.is_marked(s, H.Secret{}, p), G.deny(G.RMarked{H.Secret{}}, col), no_mark(policy, world, H.Secret{}, p, h)),
        and_right(G.is_marked(s, H.Protected{}, p), dp, P.or_l(dp, Bool.or(dc, Bool.or(us, Bool.or(up, uc))), only)),
        and_right(G.is_marked(s, H.Control{}, p), dc, P.or_l(dc, Bool.or(us, Bool.or(up, uc)), o2)),
        and_right(G.is_above(s, H.Secret{}, p), us, P.or_l(us, Bool.or(up, uc), o3)),
        and_right(G.is_above(s, H.Protected{}, p), up, P.or_l(up, uc, o4)),
        and_right(G.is_above(s, H.Control{}, p), uc, P.or_r(up, uc, o4)), k)

def changing(+col: G.Col) -> Data:
  P.No(Bool.or(G.deny(G.RMarked{H.Secret{}}, col), Bool.or(G.deny(G.RAbove{H.Secret{}}, col), Bool.or(G.deny(G.RAbove{H.Protected{}}, col), G.deny(G.RAbove{H.Control{}}, col)))))

def quiet_change(answer: W.Answer, +world: List<&2, W.Row>, +policy: List<&2, Y.Rule>, +path: List<&2, W.Part>, +col: G.Col, +rest: List<&2, G.Cell>, +only: changing(col),
  +h: P.No(U.changes(answer, world, policy)), +k: P.No(G.any_denied(rest))) -> Quiet(G.lines_of(world, G.spots(policy, world), path, answer), col, rest):
  match answer:
    case W.Stuck{}:
      k
    case W.At{+p, +found}:
      +s = G.spots(policy, world)
      +ds = G.deny(G.RMarked{H.Secret{}}, col)
      +us = G.deny(G.RAbove{H.Secret{}}, col)
      +up = G.deny(G.RAbove{H.Protected{}}, col)
      +uc = G.deny(G.RAbove{H.Control{}}, col)
      +o2 = P.or_r(ds, Bool.or(us, Bool.or(up, uc)), only)
      +o3 = P.or_r(us, Bool.or(up, uc), o2)
      +tp = U.is_there(policy, world, H.Protected{}, p)
      +tc = U.is_there(policy, world, H.Control{}, p)
      quiet_at(world, s, path, p, found, col, rest,
        and_right(G.is_marked(s, H.Secret{}, p), ds, P.or_l(ds, Bool.or(us, Bool.or(up, uc)), only)),
        and_left(G.is_marked(s, H.Protected{}, p), G.deny(G.RMarked{H.Protected{}}, col), no_mark(policy, world, H.Protected{}, p, P.or_l(tp, tc, h))),
        and_left(G.is_marked(s, H.Control{}, p), G.deny(G.RMarked{H.Control{}}, col), no_mark(policy, world, H.Control{}, p, P.or_r(tp, tc, h))),
        and_right(G.is_above(s, H.Secret{}, p), us, P.or_l(us, Bool.or(up, uc), o2)),
        and_right(G.is_above(s, H.Protected{}, p), up, P.or_l(up, uc, o3)),
        and_right(G.is_above(s, H.Control{}, p), uc, P.or_r(up, uc, o3)), k)

def quiet_delete(answer: W.Answer, +world: List<&2, W.Row>, +policy: List<&2, Y.Rule>, +path: List<&2, W.Part>,
  +h: P.No(U.removes(answer, world, policy))) -> Quiet(G.lines_of(world, G.spots(policy, world), path, answer), G.CDelete{}, Nil{}):
  match answer:
    case W.Stuck{}:
      {==}
    case W.At{+p, +found}:
      +s = G.spots(policy, world)
      +hp = P.or_l(U.is_under(policy, world, H.Protected{}, p), U.is_under(policy, world, H.Control{}, p), h)
      +hc = P.or_r(U.is_under(policy, world, H.Protected{}, p), U.is_under(policy, world, H.Control{}, p), h)
      quiet_at(world, s, path, p, found, G.CDelete{}, Nil{},
        and_right(G.is_marked(s, H.Secret{}, p), False{}, {==}),
        and_left(G.is_marked(s, H.Protected{}, p), True{}, no_mark(policy, world, H.Protected{}, p, under_there(policy, world, H.Protected{}, p, hp))),
        and_left(G.is_marked(s, H.Control{}, p), True{}, no_mark(policy, world, H.Control{}, p, under_there(policy, world, H.Control{}, p, hc))),
        and_right(G.is_above(s, H.Secret{}, p), False{}, {==}),
        and_left(G.is_above(s, H.Protected{}, p), True{}, no_above(policy, world, H.Protected{}, p, hp)),
        and_left(G.is_above(s, H.Control{}, p), True{}, no_above(policy, world, H.Control{}, p, hc)), {==})

def quiet_take(answer: W.Answer, +inside: Bool, +world: List<&2, W.Row>, +policy: List<&2, Y.Rule>, +path: List<&2, W.Part>, +rest: List<&2, G.Cell>,
  +h: P.No(U.takes(answer, world, policy)), +k: P.No(G.any_denied(rest))) -> Quiet(G.lines_of(world, G.spots(policy, world), path, answer), G.CMoveFrom{inside}, rest):
  match answer:
    case W.Stuck{}:
      k
    case W.At{+p, +found}:
      +s = G.spots(policy, world)
      +ts = U.is_under(policy, world, H.Secret{}, p)
      +tp = U.is_under(policy, world, H.Protected{}, p)
      +tc = U.is_under(policy, world, H.Control{}, p)
      +hs = P.or_l(ts, Bool.or(tp, tc), h)
      +more = P.or_r(ts, Bool.or(tp, tc), h)
      +hp = P.or_l(tp, tc, more)
      +hc = P.or_r(tp, tc, more)
      quiet_at(world, s, path, p, found, G.CMoveFrom{inside}, rest,
        and_left(G.is_marked(s, H.Secret{}, p), Bool.not(inside), no_mark(policy, world, H.Secret{}, p, under_there(policy, world, H.Secret{}, p, hs))),
        and_left(G.is_marked(s, H.Protected{}, p), True{}, no_mark(policy, world, H.Protected{}, p, under_there(policy, world, H.Protected{}, p, hp))),
        and_left(G.is_marked(s, H.Control{}, p), True{}, no_mark(policy, world, H.Control{}, p, under_there(policy, world, H.Control{}, p, hc))),
        and_left(G.is_above(s, H.Secret{}, p), Bool.not(inside), no_above(policy, world, H.Secret{}, p, hs)),
        and_left(G.is_above(s, H.Protected{}, p), True{}, no_above(policy, world, H.Protected{}, p, hp)),
        and_left(G.is_above(s, H.Control{}, p), True{}, no_above(policy, world, H.Control{}, p, hc)), k)

def quiet_list(answer: W.Answer, +world: List<&2, W.Row>, +spots: List<&2, Y.Rule>, +path: List<&2, W.Part>) -> Quiet(G.lines_of(world, spots, path, answer), G.CList{}, Nil{}):
  match answer:
    case W.Stuck{}:
      {==}
    case W.At{+p, +found}:
      quiet_at(world, spots, path, p, found, G.CList{}, Nil{},
        and_right(G.is_marked(spots, H.Secret{}, p), False{}, {==}), and_right(G.is_marked(spots, H.Protected{}, p), False{}, {==}), and_right(G.is_marked(spots, H.Control{}, p), False{}, {==}),
        and_right(G.is_above(spots, H.Secret{}, p), False{}, {==}), and_right(G.is_above(spots, H.Protected{}, p), False{}, {==}), and_right(G.is_above(spots, H.Control{}, p), False{}, {==}), {==})

def allowed_rest(action: A.Action, +world: List<&2, W.Row>, +policy: List<&2, Y.Rule>) -> P.No(U.touches(world, policy, action)) -> P.No(G.denies(world, policy, action)):
  match action:
    case A.DoRead{+path}:
      +to = W.resolve(world, path, False{})
      h => quiet_if(G.refused(to, G.CRead{}), G.cells_for(G.lines_of(world, G.spots(policy, world), path, to), G.CRead{}, Nil{}),
        quiet_show(to, world, policy, path, G.CRead{}, Nil{}, {==}, h, {==}))
    case A.DoList{+path}:
      +to = W.resolve(world, path, False{})
      h => quiet_if(G.refused(to, G.CList{}), G.cells_for(G.lines_of(world, G.spots(policy, world), path, to), G.CList{}, Nil{}),
        quiet_list(to, world, G.spots(policy, world), path))
    case A.DoWrite{+path, content}:
      +to = W.resolve(world, path, False{})
      h => quiet_if(G.refused(to, G.CWrite{}), G.cells_for(G.lines_of(world, G.spots(policy, world), path, to), G.CWrite{}, Nil{}),
        quiet_change(to, world, policy, path, G.CWrite{}, Nil{}, {==}, h, {==}))
    case A.DoCopy{+src, +dst}:
      +from = W.resolve(world, src, False{})
      +to = W.resolve(world, dst, False{})
      +s = G.spots(policy, world)
      +tail = G.cells_for(G.lines_of(world, s, dst, to), G.CCopyTo{}, Nil{})
      +h => quiet_if(Bool.or(G.same_spot(from, to), Bool.or(G.refused(from, G.CCopyFrom{G.stays(from, to, policy, world)}), G.refused(to, G.CCopyTo{}))), G.cells_for(G.lines_of(world, s, src, from), G.CCopyFrom{G.stays(from, to, policy, world)}, tail),
        quiet_show(from, world, policy, src, G.CCopyFrom{G.stays(from, to, policy, world)}, tail, {==}, P.or_l(U.shows(from, world, policy), U.changes(to, world, policy), h),
          quiet_change(to, world, policy, dst, G.CCopyTo{}, Nil{}, {==}, P.or_r(U.shows(from, world, policy), U.changes(to, world, policy), h), {==})))
    case A.DoMove{+src, +dst}:
      +from = W.resolve(world, src, True{})
      +to = W.resolve(world, dst, True{})
      +s = G.spots(policy, world)
      +tail = G.cells_for(G.lines_of(world, s, dst, to), G.CMoveTo{}, Nil{})
      +h => quiet_if(Bool.or(G.idle_move(from, to), Bool.or(G.refused(from, G.CMoveFrom{G.stays(from, to, policy, world)}), G.refused(to, G.CMoveTo{}))), G.cells_for(G.lines_of(world, s, src, from), G.CMoveFrom{G.stays(from, to, policy, world)}, tail),
        quiet_take(from, G.stays(from, to, policy, world), world, policy, src, tail, P.or_l(U.takes(from, world, policy), U.changes(to, world, policy), h),
          quiet_change(to, world, policy, dst, G.CMoveTo{}, Nil{}, {==}, P.or_r(U.takes(from, world, policy), U.changes(to, world, policy), h), {==})))
    case A.DoDelete{+path}:
      +to = W.resolve(world, path, True{})
      h => quiet_if(G.refused(to, G.CDelete{}), G.cells_for(G.lines_of(world, G.spots(policy, world), path, to), G.CDelete{}, Nil{}),
        quiet_delete(to, world, policy, path, h))
