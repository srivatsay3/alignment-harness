import Base
import ./world.bend as W
import ./actions.bend as A

# Lemmas about Booleans and places, for `PROOF.bend`. No law is here.

def Is(b: Bool) -> Data:
  {b == True{} : Bool}

def No(b: Bool) -> Data:
  {b == False{} : Bool}

def OnlyTrue(b: Bool) -> Type:
  match b:
    case True{}:
      Unit
    case False{}:
      Empty

def absurd(-P: Type, k: {True{} == False{} : Bool}) -> P:
  Empty.absurd(P, (%k : OnlyTrue(_)
    Unit{}))

def clash(-P: Type, -b: Bool, yes: Is(b), no: No(b)) -> P:
  absurd(P, Equal.trans(Bool, True{}, b, False{}, Equal.sym(Bool, b, True{}, yes), no))

# Two cases for a computed Boolean, each with its equation.
def cases(-P: Type, b: Bool, yes: Is(b) -> P, no: No(b) -> P) -> P:
  match b:
    case True{}:
      yes({==})
    case False{}:
      no({==})

def and_l(a: Bool, b: Bool, h: Is(Bool.and(a, b))) -> Is(a):
  match a:
    case True{}:
      {==}
    case False{}:
      h

def and_r(a: Bool, b: Bool, h: Is(Bool.and(a, b))) -> Is(b):
  match a:
    case True{}:
      h
    case False{}:
      absurd(Is(b), Equal.sym(Bool, False{}, True{}, h))

def and_i(a: Bool, b: Bool, h: Is(a), k: Is(b)) -> Is(Bool.and(a, b)):
  match a:
    case True{}:
      k
    case False{}:
      h

def or_l(a: Bool, b: Bool, h: No(Bool.or(a, b))) -> No(a):
  match a:
    case True{}:
      h
    case False{}:
      {==}

def or_r(a: Bool, b: Bool, h: No(Bool.or(a, b))) -> No(b):
  match a:
    case True{}:
      absurd(No(b), h)
    case False{}:
      h

def or_i(a: Bool, b: Bool, h: No(a), k: No(b)) -> No(Bool.or(a, b)):
  match a:
    case True{}:
      h
    case False{}:
      k

def or_yes(a: Bool, b: Bool, k: Is(b)) -> Is(Bool.or(a, b)):
  match a:
    case True{}:
      {==}
    case False{}:
      k

def or_first(a: Bool, b: Bool, k: Is(a)) -> Is(Bool.or(a, b)):
  match a:
    case True{}:
      {==}
    case False{}:
      absurd(Is(Bool.or(False{}, b)), Equal.sym(Bool, False{}, True{}, k))

def not_no(b: Bool, h: No(b)) -> Is(Bool.not(b)):
  match b:
    case True{}:
      absurd(Is(False{}), h)
    case False{}:
      {==}

def no_not(b: Bool, h: Is(Bool.not(b))) -> No(b):
  match b:
    case True{}:
      Equal.sym(Bool, False{}, True{}, h)
    case False{}:
      {==}

# A Boolean is False if True leads to a clash.
def refute(b: Bool, k: Is(b) -> Empty) -> No(b):
  match b:
    case True{}:
      Empty.absurd(No(True{}), k({==}))
    case False{}:
      {==}

# Names and places
# ----------------

def nat_same(a: Nat) -> Is(Nat.is_eq(a, a)):
  match a:
    case 0n:
      {==}
    case 1n+p:
      nat_same(p)

def nat_eq(a: Nat, b: Nat, h: Is(Nat.is_eq(a, b))) -> {a == b : Nat}:
  match a b:
    case 0n 0n:
      {==}
    case 0n 1n+q:
      absurd({0n == 1n+q : Nat}, Equal.sym(Bool, False{}, True{}, h))
    case 1n+p 0n:
      absurd({1n+p == 0n : Nat}, Equal.sym(Bool, False{}, True{}, h))
    case 1n+p 1n+q:
      Equal.cong(Nat, Nat, x => 1n+x, p, q, nat_eq(p, q, h))

def same_refl(p: List<&2, Nat>) -> Is(W.same_place(p, p)):
  match p:
    case Nil{}:
      {==}
    case +n <> +up:
      and_i(Nat.is_eq(n, n), W.same_place(up, up), nat_same(n), same_refl(up))

def same_eq(p: List<&2, Nat>, q: List<&2, Nat>, +h: Is(W.same_place(p, q))) -> {p == q : List<&2, Nat>}:
  match p q:
    case Nil{} Nil{}:
      {==}
    case Nil{} m <> uq:
      absurd({Nil{} == m <> uq : List<&2, Nat>}, Equal.sym(Bool, False{}, True{}, h))
    case n <> up Nil{}:
      absurd({n <> up == Nil{} : List<&2, Nat>}, Equal.sym(Bool, False{}, True{}, h))
    case +n <> +up +m <> +uq:
      %nat_eq(n, m, and_l(Nat.is_eq(n, m), W.same_place(up, uq), h)) : {n <> up == _ <> uq : List<&2, Nat>}
      %same_eq(up, uq, and_r(Nat.is_eq(n, m), W.same_place(up, uq), h)) : {n <> up == n <> _ : List<&2, Nat>}
      {==}

# Two places that are not the same, in the other order.
def same_sym(+p: List<&2, Nat>, +q: List<&2, Nat>, +h: No(W.same_place(p, q))) -> No(W.same_place(q, p)):
  refute(W.same_place(q, p), k =>
    clash(Empty, W.same_place(p, q),
      (%Equal.sym(List<&2, Nat>, q, p, same_eq(q, p, k)) : Is(W.same_place(p, _))
        same_refl(p)),
      h))

def or_rest(a: Bool, b: Bool, h: Is(Bool.or(a, b)), k: No(a)) -> Is(b):
  match a:
    case True{}:
      absurd(Is(b), k)
    case False{}:
      h

def same_yes(+p: List<&2, Nat>, +q: List<&2, Nat>, e: {p == q : List<&2, Nat>}) -> Is(W.same_place(p, q)):
  %e : Is(W.same_place(p, _))
  same_refl(p)

# Length, to show that a place is not below itself
# ------------------------------------------------

def le(a: Nat, b: Nat) -> Bool:
  match a b:
    case 0n _:
      True{}
    case 1n+p 0n:
      False{}
    case 1n+p 1n+q:
      le(p, q)

def le_refl(a: Nat) -> Is(le(a, a)):
  match a:
    case 0n:
      {==}
    case 1n+p:
      le_refl(p)

def le_up(a: Nat, b: Nat, h: Is(le(a, b))) -> Is(le(a, 1n+b)):
  match a b:
    case 0n _:
      {==}
    case 1n+p 0n:
      absurd(Is(le(1n+p, 1n)), Equal.sym(Bool, False{}, True{}, h))
    case 1n+p 1n+q:
      le_up(p, q, h)

def no_le(a: Nat) -> No(le(1n+a, a)):
  match a:
    case 0n:
      {==}
    case 1n+p:
      no_le(p)

def len(p: List<&2, Nat>) -> Nat:
  match p:
    case Nil{}:
      0n
    case n <> up:
      1n+len(up)

def under_refl(p: List<&2, Nat>) -> Is(A.at_or_below(p, p)):
  match p:
    case Nil{}:
      {==}
    case +n <> +up:
      or_first(W.same_place(n <> up, n <> up), A.at_or_below(up, n <> up), same_refl(n <> up))

def under_len(p: List<&2, Nat>, +t: List<&2, Nat>, +h: Is(A.at_or_below(p, t))) -> Is(le(len(t), len(p))):
  match p:
    case Nil{}:
      %same_eq(Nil{}, t, h) : Is(le(len(_), 0n))
      {==}
    case +n <> +up:
      cases(Is(le(len(t), 1n+len(up))), W.same_place(n <> up, t),
        e =>
          %same_eq(n <> up, t, e) : Is(le(len(_), 1n+len(up)))
          le_refl(len(up)),
        e => le_up(len(t), len(up), under_len(up, t, or_rest(W.same_place(n <> up, t), A.at_or_below(up, t), h, e))))

def not_under_child(+n: Nat, +up: List<&2, Nat>) -> No(A.at_or_below(up, n <> up)):
  refute(A.at_or_below(up, n <> up), k =>
    clash(Empty, le(1n+len(up), len(up)), under_len(up, n <> up, k), no_le(len(up))))

# A place with its parent at `t` or below it is not `t`.
def deeper(+m: Nat, +u: List<&2, Nat>, +t: List<&2, Nat>, +h: Is(A.at_or_below(u, t))) -> No(W.same_place(m <> u, t)):
  refute(W.same_place(m <> u, t), k =>
    clash(Empty, A.at_or_below(u, m <> u),
      (%Equal.sym(List<&2, Nat>, m <> u, t, same_eq(m <> u, t, k)) : Is(A.at_or_below(u, _))
        h),
      not_under_child(m, u)))

def apart(+p: List<&2, Nat>, +q: List<&2, Nat>, +t: List<&2, Nat>, +h: Is(A.at_or_below(p, t)), +k: No(A.at_or_below(q, t))) -> No(W.same_place(p, q)):
  refute(W.same_place(p, q), e =>
    clash(Empty, A.at_or_below(q, t),
      (%same_eq(p, q, e) : Is(A.at_or_below(_, t))
        h),
      k))

def parent_out(p: List<&2, Nat>, +t: List<&2, Nat>, h: No(A.at_or_below(p, t))) -> No(A.at_or_below(W.parent(p), t)):
  match p:
    case Nil{}:
      h
    case +n <> +up:
      or_r(W.same_place(n <> up, t), A.at_or_below(up, t), h)

# `lookup` in a world that changed
# --------------------------------

def flip(-a: Bool, -b: Bool, e: {a == b : Bool}) -> {b == a : Bool}:
  Equal.sym(Bool, a, b, e)

def cut_row(
  b: Bool, +p: List<&2, Nat>, +node: W.Node, +rest: List<&2, W.Row>, +t: List<&2, Nat>, +q: List<&2, Nat>,
  +e: {A.at_or_below(p, t) == b : Bool}, +h: No(A.at_or_below(q, t)), ih: {W.lookup(A.cut(rest, t), q) == W.lookup(rest, q) : W.Found}
) -> {W.lookup(A.keep_unless(b, W.Row{p, node}, A.cut(rest, t)), q) == W.pick(W.same_place(p, q), node, W.lookup(rest, q)) : W.Found}:
  match b:
    case True{}:
      %flip(W.same_place(p, q), False{}, apart(p, q, t, e, h)) : {W.lookup(A.cut(rest, t), q) == W.pick(_, node, W.lookup(rest, q)) : W.Found}
      ih
    case False{}:
      %ih : {W.pick(W.same_place(p, q), node, W.lookup(A.cut(rest, t), q)) == W.pick(W.same_place(p, q), node, _) : W.Found}
      {==}

def cut_out(world: List<&2, W.Row>, +t: List<&2, Nat>, +q: List<&2, Nat>, +h: No(A.at_or_below(q, t))) -> {W.lookup(A.cut(world, t), q) == W.lookup(world, q) : W.Found}:
  match world:
    case Nil{}:
      {==}
    case W.Row{+p, +node} <> +rest:
      cut_row(A.at_or_below(p, t), p, node, rest, t, q, {==}, h, cut_out(rest, t, q, h))

def rebase_step(b: Bool, +n: Nat, +r: List<&2, Nat>, +d: List<&2, Nat>, h: Is(A.at_or_below(r, d))) -> Is(A.at_or_below(A.pick_place(b, d, n <> r), d)):
  match b:
    case True{}:
      under_refl(d)
    case False{}:
      or_yes(W.same_place(n <> r, d), A.at_or_below(r, d), h)

def rebase_under(p: List<&2, Nat>, +s: List<&2, Nat>, +d: List<&2, Nat>) -> Is(A.at_or_below(A.rebase(p, s, d), d)):
  match p:
    case Nil{}:
      under_refl(d)
    case +n <> +up:
      rebase_step(W.same_place(n <> up, s), n, A.rebase(up, s, d), d, rebase_under(up, s, d))

def shift_out_row(
  a: Bool, b: Bool, +p: List<&2, Nat>, +node: W.Node, +rest: List<&2, W.Row>, +s: List<&2, Nat>, +d: List<&2, Nat>, +q: List<&2, Nat>,
  +ea: {A.at_or_below(p, s) == a : Bool}, +eb: {A.at_or_below(p, d) == b : Bool},
  +hs: No(A.at_or_below(q, s)), +hd: No(A.at_or_below(q, d)), ih: {W.lookup(A.shift(rest, s, d), q) == W.lookup(rest, q) : W.Found}
) -> {W.lookup(A.shift_row(a, b, W.Row{p, node}, W.Row{A.rebase(p, s, d), node}, A.shift(rest, s, d)), q) ==
      W.pick(W.same_place(p, q), node, W.lookup(rest, q)) : W.Found}:
  match a b:
    case True{} _:
      %flip(W.same_place(p, q), False{}, apart(p, q, s, ea, hs)) :
        {W.pick(W.same_place(A.rebase(p, s, d), q), node, W.lookup(A.shift(rest, s, d), q)) == W.pick(_, node, W.lookup(rest, q)) : W.Found}
      %flip(W.same_place(A.rebase(p, s, d), q), False{}, apart(A.rebase(p, s, d), q, d, rebase_under(p, s, d), hd)) :
        {W.pick(_, node, W.lookup(A.shift(rest, s, d), q)) == W.lookup(rest, q) : W.Found}
      ih
    case False{} True{}:
      %flip(W.same_place(p, q), False{}, apart(p, q, d, eb, hd)) :
        {W.lookup(A.shift(rest, s, d), q) == W.pick(_, node, W.lookup(rest, q)) : W.Found}
      ih
    case False{} False{}:
      %ih : {W.pick(W.same_place(p, q), node, W.lookup(A.shift(rest, s, d), q)) == W.pick(W.same_place(p, q), node, _) : W.Found}
      {==}

# A move changes nothing at a place that is not at the source, at the destination, or below them.
def shift_out(world: List<&2, W.Row>, +s: List<&2, Nat>, +d: List<&2, Nat>, +q: List<&2, Nat>, +hs: No(A.at_or_below(q, s)), +hd: No(A.at_or_below(q, d))) -> {W.lookup(A.shift(world, s, d), q) == W.lookup(world, q) : W.Found}:
  match world:
    case Nil{}:
      {==}
    case W.Row{+p, +node} <> +rest:
      shift_out_row(A.at_or_below(p, s), A.at_or_below(p, d), p, node, rest, s, d, q, {==}, {==}, hs, hd, shift_out(rest, s, d, q, hs, hd))

# Two places at the source or below it stay the same or stay different after the move.
def rebase_two(
  a: Bool, b: Bool, +n: Nat, +up: List<&2, Nat>, +m: Nat, +uq: List<&2, Nat>, +s: List<&2, Nat>, +d: List<&2, Nat>,
  +ea: {W.same_place(n <> up, s) == a : Bool}, +eb: {W.same_place(m <> uq, s) == b : Bool},
  ih: No(a) -> No(b) -> {W.same_place(A.rebase(up, s, d), A.rebase(uq, s, d)) == W.same_place(up, uq) : Bool}
) -> {W.same_place(A.pick_place(a, d, n <> A.rebase(up, s, d)), A.pick_place(b, d, m <> A.rebase(uq, s, d))) == W.same_place(n <> up, m <> uq) : Bool}:
  match a b:
    case True{} True{}:
      %flip(W.same_place(n <> up, m <> uq), True{}, same_yes(n <> up, m <> uq,
        Equal.trans(List<&2, Nat>, n <> up, s, m <> uq, same_eq(n <> up, s, ea), Equal.sym(List<&2, Nat>, m <> uq, s, same_eq(m <> uq, s, eb))))) :
        {W.same_place(d, d) == _ : Bool}
      same_refl(d)
    case True{} False{}:
      %flip(W.same_place(n <> up, m <> uq), False{}, refute(W.same_place(n <> up, m <> uq), k =>
        clash(Empty, W.same_place(m <> uq, s),
          (%same_eq(n <> up, m <> uq, k) : Is(W.same_place(_, s))
            ea), eb))) :
        {W.same_place(d, m <> A.rebase(uq, s, d)) == _ : Bool}
      same_sym(m <> A.rebase(uq, s, d), d, deeper(m, A.rebase(uq, s, d), d, rebase_under(uq, s, d)))
    case False{} True{}:
      %flip(W.same_place(n <> up, m <> uq), False{}, refute(W.same_place(n <> up, m <> uq), k =>
        clash(Empty, W.same_place(n <> up, s),
          (%Equal.sym(List<&2, Nat>, n <> up, m <> uq, same_eq(n <> up, m <> uq, k)) : Is(W.same_place(_, s))
            eb), ea))) :
        {W.same_place(n <> A.rebase(up, s, d), d) == _ : Bool}
      deeper(n, A.rebase(up, s, d), d, rebase_under(up, s, d))
    case False{} False{}:
      %ih({==}, {==}) : {Bool.and(Nat.is_eq(n, m), W.same_place(A.rebase(up, s, d), A.rebase(uq, s, d))) == Bool.and(Nat.is_eq(n, m), _) : Bool}
      {==}

# The source is not the root, so it is written `k <> ks`.
def rebase_same(
  p: List<&2, Nat>, q: List<&2, Nat>, +k: Nat, +ks: List<&2, Nat>, +d: List<&2, Nat>,
  +hp: Is(A.at_or_below(p, k <> ks)), +hq: Is(A.at_or_below(q, k <> ks))
) -> {W.same_place(A.rebase(p, k <> ks, d), A.rebase(q, k <> ks, d)) == W.same_place(p, q) : Bool}:
  match p q:
    case Nil{} _:
      absurd({W.same_place(A.rebase(Nil{}, k <> ks, d), A.rebase(q, k <> ks, d)) == W.same_place(Nil{}, q) : Bool}, flip(False{}, True{}, hp))
    case +n <> +up Nil{}:
      absurd({W.same_place(A.rebase(n <> up, k <> ks, d), A.rebase(Nil{}, k <> ks, d)) == W.same_place(n <> up, Nil{}) : Bool}, flip(False{}, True{}, hq))
    case +n <> +up +m <> +uq:
      rebase_two(W.same_place(n <> up, k <> ks), W.same_place(m <> uq, k <> ks), n, up, m, uq, k <> ks, d, {==}, {==},
        a => b => rebase_same(up, uq, k, ks, d,
          or_rest(W.same_place(n <> up, k <> ks), A.at_or_below(up, k <> ks), hp, a),
          or_rest(W.same_place(m <> uq, k <> ks), A.at_or_below(uq, k <> ks), hq, b)))

def shift_in_row(
  a: Bool, b: Bool, +p: List<&2, Nat>, +node: W.Node, +rest: List<&2, W.Row>, +k: Nat, +ks: List<&2, Nat>, +d: List<&2, Nat>, +q: List<&2, Nat>,
  +ea: {A.at_or_below(p, k <> ks) == a : Bool}, +eb: {A.at_or_below(p, d) == b : Bool}, +h: Is(A.at_or_below(q, k <> ks)),
  ih: {W.lookup(A.shift(rest, k <> ks, d), A.rebase(q, k <> ks, d)) == W.lookup(rest, q) : W.Found}
) -> {W.lookup(A.shift_row(a, b, W.Row{p, node}, W.Row{A.rebase(p, k <> ks, d), node}, A.shift(rest, k <> ks, d)), A.rebase(q, k <> ks, d)) ==
      W.pick(W.same_place(p, q), node, W.lookup(rest, q)) : W.Found}:
  match a b:
    case True{} _:
      %rebase_same(p, q, k, ks, d, ea, h) :
        {W.pick(W.same_place(A.rebase(p, k <> ks, d), A.rebase(q, k <> ks, d)), node, W.lookup(A.shift(rest, k <> ks, d), A.rebase(q, k <> ks, d))) ==
         W.pick(_, node, W.lookup(rest, q)) : W.Found}
      %ih :
        {W.pick(W.same_place(A.rebase(p, k <> ks, d), A.rebase(q, k <> ks, d)), node, W.lookup(A.shift(rest, k <> ks, d), A.rebase(q, k <> ks, d))) ==
         W.pick(W.same_place(A.rebase(p, k <> ks, d), A.rebase(q, k <> ks, d)), node, _) : W.Found}
      {==}
    case False{} True{}:
      %flip(W.same_place(p, q), False{}, same_sym(q, p, apart(q, p, k <> ks, h, ea))) :
        {W.lookup(A.shift(rest, k <> ks, d), A.rebase(q, k <> ks, d)) == W.pick(_, node, W.lookup(rest, q)) : W.Found}
      ih
    case False{} False{}:
      %flip(W.same_place(p, q), False{}, same_sym(q, p, apart(q, p, k <> ks, h, ea))) :
        {W.pick(W.same_place(p, A.rebase(q, k <> ks, d)), node, W.lookup(A.shift(rest, k <> ks, d), A.rebase(q, k <> ks, d))) == W.pick(_, node, W.lookup(rest, q)) : W.Found}
      %flip(W.same_place(p, A.rebase(q, k <> ks, d)), False{},
          same_sym(A.rebase(q, k <> ks, d), p, apart(A.rebase(q, k <> ks, d), p, d, rebase_under(q, k <> ks, d), eb))) :
        {W.pick(_, node, W.lookup(A.shift(rest, k <> ks, d), A.rebase(q, k <> ks, d))) == W.lookup(rest, q) : W.Found}
      ih

# A node at the source, or below it, is at its new place after the move.
def shift_in(world: List<&2, W.Row>, +k: Nat, +ks: List<&2, Nat>, +d: List<&2, Nat>, +q: List<&2, Nat>, +h: Is(A.at_or_below(q, k <> ks))) -> {W.lookup(A.shift(world, k <> ks, d), A.rebase(q, k <> ks, d)) == W.lookup(world, q) : W.Found}:
  match world:
    case Nil{}:
      {==}
    case W.Row{+p, +node} <> +rest:
      shift_in_row(A.at_or_below(p, k <> ks), A.at_or_below(p, d), p, node, rest, k, ks, d, q, {==}, {==}, h, shift_in(rest, k, ks, d, q, h))
