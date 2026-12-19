import Base
import ./Spec.bend as Spec
import ./Solution.bend as S
import ./LAWS.bend as Laws

# Lemmas on Bool
# --------------

def and_true(a: Bool, b: Bool, ha: {a == True{} : Bool}, hb: {b == True{} : Bool}) -> {Bool.and(a, b) == True{} : Bool}:
  match a:
    case True{}:
      hb
    case False{}:
      ha

def and_left(a: Bool, b: Bool, h: {Bool.and(a, b) == True{} : Bool}) -> {a == True{} : Bool}:
  match a:
    case True{}:
      {==}
    case False{}:
      h

def and_right(a: Bool, b: Bool, h: {Bool.and(a, b) == True{} : Bool}) -> {b == True{} : Bool}:
  match a b:
    case True{} _:
      h
    case False{} True{}:
      {==}
    case False{} False{}:
      h

# Lemmas on le
# ------------

# If x is not at most y, then y is at most x.
def le_total(x: Nat, y: Nat, h: {Spec.le(x, y) == False{} : Bool}) -> {Spec.le(y, x) == True{} : Bool}:
  match x y:
    case 0n 0n:
      {==}
    case 0n 1n+yp:
      Equal.sym(Bool, True{}, False{}, h)
    case 1n+xp 0n:
      {==}
    case 1n+xp 1n+yp:
      le_total(xp, yp, h)

# Lemmas on ins
# -------------

def chain_place(b: Bool, +x: Nat, +y: Nat, +lo: Nat, +t: List<&2, Nat>,
    e: {b == Spec.le(x, y) : Bool},
    hl: {Spec.le(lo, x) == True{} : Bool},
    hy: {Spec.le(lo, y) == True{} : Bool},
    ht: {Spec.chain(t, y) == True{} : Bool},
    ih: {Spec.le(y, x) == True{} : Bool} -> {Spec.chain(S.ins(t, x), y) == True{} : Bool}
  ) -> {Spec.chain(S.place(b, x, y, t, S.ins(t, x)), lo) == True{} : Bool}:
  match b:
    case True{}:
      and_true(Spec.le(lo, x), Bool.and(Spec.le(x, y), Spec.chain(t, y)), hl,
        and_true(Spec.le(x, y), Spec.chain(t, y), Equal.sym(Bool, True{}, Spec.le(x, y), e), ht))
    case False{}:
      and_true(Spec.le(lo, y), Spec.chain(S.ins(t, x), y), hy,
        ih(le_total(x, y, Equal.sym(Bool, False{}, Spec.le(x, y), e))))

# ins keeps a lower bound: if lo is at most x and at most each element of ys, the same is true after ins.
def chain_ins(ys: List<&2, Nat>, +x: Nat, +lo: Nat,
    hl: {Spec.le(lo, x) == True{} : Bool},
    +hc: {Spec.chain(ys, lo) == True{} : Bool}
  ) -> {Spec.chain(S.ins(ys, x), lo) == True{} : Bool}:
  match ys:
    case Nil{}:
      and_true(Spec.le(lo, x), True{}, hl, {==})
    case Con{+y, +t}:
      chain_place(Spec.le(x, y), x, y, lo, t, {==}, hl,
        and_left(Spec.le(lo, y), Spec.chain(t, y), hc),
        and_right(Spec.le(lo, y), Spec.chain(t, y), hc),
        hyx => chain_ins(t, x, y, hyx, and_right(Spec.le(lo, y), Spec.chain(t, y), hc)))

def sorted_place(b: Bool, +x: Nat, +y: Nat, +t: List<&2, Nat>,
    e: {b == Spec.le(x, y) : Bool},
    ht: {Spec.chain(t, y) == True{} : Bool}
  ) -> {Spec.sorted(S.place(b, x, y, t, S.ins(t, x))) == True{} : Bool}:
  match b:
    case True{}:
      and_true(Spec.le(x, y), Spec.chain(t, y), Equal.sym(Bool, True{}, Spec.le(x, y), e), ht)
    case False{}:
      chain_ins(t, x, y, le_total(x, y, Equal.sym(Bool, False{}, Spec.le(x, y), e)), ht)

# ins keeps a sorted list sorted.
def sorted_ins(ys: List<&2, Nat>, +x: Nat, h: {Spec.sorted(ys) == True{} : Bool}) -> {Spec.sorted(S.ins(ys, x)) == True{} : Bool}:
  match ys:
    case Nil{}:
      {==}
    case Con{+y, +t}:
      sorted_place(Spec.le(x, y), x, y, t, {==}, h)

# Proofs of the laws
# ------------------

def Laws.sorted_out(xs):
  match xs:
    case Nil{}:
      {==}
    case Con{x, t}:
      sorted_ins(S.solve(t), x, Laws.sorted_out(t))
