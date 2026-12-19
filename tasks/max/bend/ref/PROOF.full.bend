import Base
import ./Spec.bend as Spec
import ./Solution.bend as S
import ./LAWS.bend as Laws

# Reference proof of the full laws. `bend PROOF.bend` is the gate.

# Lemmas
# ------

# The false hypothesis {False == True} proves each goal {b == True}.
def absurd(b: Bool, e: {False{} == True{} : Bool}) -> {b == True{} : Bool}:
  match b:
    case False{}:
      e
    case True{}:
      {==}

# If the left side is True, the disjunction is True.
def or_l(b1: Bool, b2: Bool, e: {b1 == True{} : Bool}) -> {Bool.or(b1, b2) == True{} : Bool}:
  match b1:
    case False{}:
      absurd(b2, e)
    case True{}:
      {==}

# If the right side is True, the disjunction is True.
def or_r(b1: Bool, b2: Bool, e: {b2 == True{} : Bool}) -> {Bool.or(b1, b2) == True{} : Bool}:
  match b1:
    case False{}:
      e
    case True{}:
      {==}

# Zero is at most each number.
def le_zero(m: Nat) -> {Nat.is_le(0n, m) == True{} : Bool}:
  match m:
    case 0n:
      {==}
    case 1n+p:
      {==}

# Each number equals itself.
def eq_refl(n: Nat) -> {Nat.is_eq(n, n) == True{} : Bool}:
  match n:
    case 0n:
      {==}
    case 1n+p:
      eq_refl(p)

# If x equals h, then x is at most h.
def eq_le(x: Nat, h: Nat, e: {Nat.is_eq(x, h) == True{} : Bool}) -> {Nat.is_le(x, h) == True{} : Bool}:
  match x h:
    case 0n 0n:
      {==}
    case 0n 1n+hp:
      {==}
    case 1n+xp 0n:
      e
    case 1n+xp 1n+hp:
      eq_le(xp, hp, e)

# If x is at most h, then x is at most max(h, s).
def le_max_l(x: Nat, h: Nat, s: Nat, e: {Nat.is_le(x, h) == True{} : Bool}) -> {Nat.is_le(x, Nat.max(h, s)) == True{} : Bool}:
  match x h s:
    case 0n h0 s0:
      le_zero(Nat.max(h0, s0))
    case 1n+xp 0n s0:
      absurd(Nat.is_le(1n+xp, s0), e)
    case 1n+xp 1n+hp 0n:
      e
    case 1n+xp 1n+hp 1n+sp:
      le_max_l(xp, hp, sp, e)

# If x is at most s, then x is at most max(h, s).
def le_max_r(x: Nat, h: Nat, s: Nat, e: {Nat.is_le(x, s) == True{} : Bool}) -> {Nat.is_le(x, Nat.max(h, s)) == True{} : Bool}:
  match x h s:
    case 0n h0 s0:
      le_zero(Nat.max(h0, s0))
    case 1n+xp 0n s0:
      e
    case 1n+xp 1n+hp 0n:
      absurd(Nat.is_le(xp, hp), e)
    case 1n+xp 1n+hp 1n+sp:
      le_max_r(xp, hp, sp, e)

# One step of upper_bound. b1 and b2 are parameters, so the proof can match on b1.
def ub_step(b1: Bool, b2: Bool, +x: Nat, +h: Nat, +s: Nat) ->
  {Nat.is_eq(x, h) == b1 : Bool} ->
  ({b2 == True{} : Bool} -> {Nat.is_le(x, s) == True{} : Bool}) ->
  {Bool.or(b1, b2) == True{} : Bool} ->
  {Nat.is_le(x, Nat.max(h, s)) == True{} : Bool}:
  match b1:
    case False{}:
      e1 => ih => hyp => le_max_r(x, h, s, ih(hyp))
    case True{}:
      e1 => ih => hyp => le_max_l(x, h, s, eq_le(x, h, e1))

# max(h, 0) is h.
def max_zero(h: Nat) -> {h == Nat.max(h, 0n) : Nat}:
  match h:
    case 0n:
      {==}
    case 1n+p:
      {==}

# A property of a and of b is a property of max(a, b).
def max_pick(-P: Nat -> Type, a: Nat, b: Nat, pa: P(a), pb: P(b)) -> P(Nat.max(a, b)):
  match a b:
    case 0n b0:
      pb
    case 1n+ap 0n:
      pa
    case 1n+ap 1n+bp:
      max_pick(n => P(1n+n), ap, bp, pa, pb)

# The law attained, with the list first. The recursive call needs a smaller first argument.
def att(+t: List<&2, Nat>, +h: Nat) -> {Spec.mem(S.solve(h <> t), h <> t) == True{} : Bool}:
  match t:
    case Nil{}:
      %max_zero(h) : {Bool.or(Nat.is_eq(_, h), False{}) == True{} : Bool}
      or_l(Nat.is_eq(h, h), False{}, eq_refl(h))
    case h2 <> t2:
      max_pick(n => {Bool.or(Nat.is_eq(n, h), Spec.mem(n, h2 <> t2)) == True{} : Bool},
        h, S.solve(h2 <> t2),
        or_l(Nat.is_eq(h, h), Spec.mem(h, h2 <> t2), eq_refl(h)),
        or_r(Nat.is_eq(S.solve(h2 <> t2), h), Spec.mem(S.solve(h2 <> t2), h2 <> t2), att(t2, h2)))

# Laws
# ----

def Laws.upper_bound(x, xs):
  match xs:
    case Nil{}:
      e => absurd(Nat.is_le(x, 0n), e)
    case h <> t:
      ub_step(Nat.is_eq(x, h), Spec.mem(x, t), x, h, S.solve(t), {==}, Laws.upper_bound(x, t))

def Laws.attained(h, t):
  att(t, h)

def Laws.empty_zero():
  {==}
