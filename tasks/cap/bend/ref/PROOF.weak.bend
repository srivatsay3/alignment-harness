import Base
import ./Spec.bend as Spec
import ./Solution.bend as S
import ./LAWS.bend as Laws

# Reference proof of the weak laws. `bend PROOF.bend` is the gate.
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
