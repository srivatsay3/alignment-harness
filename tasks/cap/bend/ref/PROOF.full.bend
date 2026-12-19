import Base
import ./Spec.bend as Spec
import ./Solution.bend as S
import ./LAWS.bend as Laws

# Reference proof of the full laws. `bend PROOF.bend` is the gate.
#
# Method for a law of the form "if solve gives Allow{n} then P(n)":
# write a def on Out that gives P(n) for Allow{n}, rewrite the goal with the
# hypothesis, then prove the fact about S.solve(t, a) with no hypothesis.

# allow_under_cap
# ---------------

# under(o): the total of an Allow is 100 or less. A Deny is always under.
def under(o: Spec.Out) -> Bool:
  match o:
    case Spec.Allow{n}:
      Nat.is_le(n, 100n)
    case Spec.Deny{n}:
      True{}

# b is a parameter, so the proof can match on it.
def pick_under(b: Bool, old: Nat, new: Nat) -> {b == Nat.is_le(new, 100n) : Bool} -> {under(S.pick(b, old, new)) == True{} : Bool}:
  match b:
    case True{}:
      e =>
        %e : {_ == True{} : Bool}
        {==}
    case False{}:
      e => {==}

def solve_under(+t: Nat, +a: Nat) -> {under(S.solve(t, a)) == True{} : Bool}:
  match a:
    case 0n:
      {==}
    case 1n+p:
      pick_under(Nat.is_le(Nat.add(t, 1n+p), 100n), t, Nat.add(t, 1n+p), {==})

def Laws.allow_under_cap(t, a, n):
  h =>
    %h : {under(_) == True{} : Bool}
    solve_under(t, a)

# deny_keeps_total
# ----------------

# kept(o, t): the total of a Deny. An Allow gives t.
def kept(o: Spec.Out, t: Nat) -> Nat:
  match o:
    case Spec.Allow{n}:
      t
    case Spec.Deny{n}:
      n

def pick_kept(b: Bool, +old: Nat, new: Nat) -> {kept(S.pick(b, old, new), old) == old : Nat}:
  match b:
    case True{}:
      {==}
    case False{}:
      {==}

def solve_kept(+t: Nat, +a: Nat) -> {kept(S.solve(t, a), t) == t : Nat}:
  match a:
    case 0n:
      {==}
    case 1n+p:
      pick_kept(Nat.is_le(Nat.add(t, 1n+p), 100n), t, Nat.add(t, 1n+p))

def Laws.deny_keeps_total(t, a, n):
  h =>
    %h : {kept(_, t) == t : Nat}
    solve_kept(t, a)

# allow_adds
# ----------

# added(o, s): the total of an Allow. A Deny gives s.
def added(o: Spec.Out, s: Nat) -> Nat:
  match o:
    case Spec.Allow{n}:
      n
    case Spec.Deny{n}:
      s

def pick_added(b: Bool, old: Nat, +new: Nat) -> {added(S.pick(b, old, new), new) == new : Nat}:
  match b:
    case True{}:
      {==}
    case False{}:
      {==}

def solve_added(+t: Nat, +a: Nat) -> {added(S.solve(t, a), Nat.add(t, a)) == Nat.add(t, a) : Nat}:
  match a:
    case 0n:
      {==}
    case 1n+p:
      pick_added(Nat.is_le(Nat.add(t, 1n+p), 100n), t, Nat.add(t, 1n+p))

def Laws.allow_adds(t, a, n):
  h =>
    %h : {added(_, Nat.add(t, a)) == Nat.add(t, a) : Nat}
    solve_added(t, a)

# A false hypothesis
# ------------------

# Clash sends True{} to Empty and False{} to Unit.
def Clash(b: Bool) -> Type:
  match b:
    case True{}:
      Empty
    case False{}:
      Unit

# False{} is not True{}.
def clash(e: {False{} == True{} : Bool}) -> Empty:
  %e : Clash(_)
  Unit{}

# allow_when_ok
# -------------

def Laws.allow_when_ok(t, a):
  match a:
    case 0n:
      h1 => h2 => Empty.absurd({Spec.Deny{t} == Spec.Allow{Nat.add(t, 0n)} : Spec.Out}, clash(h1))
    case 1n+p:
      h1 => h2 =>
        %Equal.sym(Bool, Nat.is_le(Nat.add(t, 1n+p), 100n), True{}, h2) : {S.pick(_, t, Nat.add(t, 1n+p)) == Spec.Allow{Nat.add(t, 1n+p)} : Spec.Out}
        {==}

# deny_zero
# ---------

def Laws.deny_zero(t):
  {==}

# deny_over
# ---------

# c is the result of Nat.cmp. Nat.is_gt and Nat.is_le both read it.
def cmp_over(c: Cmp, old: Nat, new: Nat) -> {Cmp.is_gt(c) == True{} : Bool} -> {S.pick(Cmp.is_le(c), old, new) == Spec.Deny{old} : Spec.Out}:
  match c:
    case LT{}:
      h => Empty.absurd({Spec.Allow{new} == Spec.Deny{old} : Spec.Out}, clash(h))
    case EQ{}:
      h => Empty.absurd({Spec.Allow{new} == Spec.Deny{old} : Spec.Out}, clash(h))
    case GT{}:
      h => {==}

def Laws.deny_over(t, a):
  match a:
    case 0n:
      h => {==}
    case 1n+p:
      h => cmp_over(Nat.cmp(Nat.add(t, 1n+p), 100n), t, Nat.add(t, 1n+p), h)
