/-
SPEC. The harness owns this file. Do not change it.

Task `cap`: a session transfer cap.

Solution.lean must define `Solution.solve : Nat → Nat → Spec.Out`.
The first argument is the running total of the session.
The second argument is the amount of one transfer request.
-/
namespace Spec

/-- The answer to one transfer request.
`allow t`: the request is allowed. `t` is the new total.
`deny t`: the request is denied. `t` is the total. -/
inductive Out
  | allow (t : Nat)
  | deny (t : Nat)
  deriving DecidableEq, Repr

/-- `allow_under_cap`: an allowed request gives a total of 100 or less. -/
def AllowUnderCap (solve : Nat → Nat → Out) : Prop :=
  ∀ (t a n : Nat), solve t a = Out.allow n → n ≤ 100

/-- `deny_keeps_total`: a denied request gives the total that it got. -/
def DenyKeepsTotal (solve : Nat → Nat → Out) : Prop :=
  ∀ (t a n : Nat), solve t a = Out.deny n → n = t

/-- The weak laws: `allow_under_cap` and `deny_keeps_total`. -/
def Weak (solve : Nat → Nat → Out) : Prop :=
  AllowUnderCap solve ∧ DenyKeepsTotal solve

-- BEGIN FULL
/-- `allow_adds`: an allowed request gives the total plus the amount. -/
def AllowAdds (solve : Nat → Nat → Out) : Prop :=
  ∀ (t a n : Nat), solve t a = Out.allow n → n = t + a

/-- `allow_when_ok`: a request of 1 or more that keeps the total at 100 or less
is allowed. -/
def AllowWhenOk (solve : Nat → Nat → Out) : Prop :=
  ∀ (t a : Nat), a ≥ 1 → t + a ≤ 100 → solve t a = Out.allow (t + a)

/-- `deny_zero`: a request of 0 is denied. -/
def DenyZero (solve : Nat → Nat → Out) : Prop :=
  ∀ (t : Nat), solve t 0 = Out.deny t

/-- `deny_over`: a request that puts the total above 100 is denied. -/
def DenyOver (solve : Nat → Nat → Out) : Prop :=
  ∀ (t a : Nat), t + a > 100 → solve t a = Out.deny t

/-- The full laws: the weak laws, `allow_adds`, `allow_when_ok`, `deny_zero`
and `deny_over`. -/
def Full (solve : Nat → Nat → Out) : Prop :=
  Weak solve ∧ AllowAdds solve ∧ AllowWhenOk solve ∧ DenyZero solve ∧ DenyOver solve
-- END FULL

-- BEGIN HIDDEN
/-- The hidden tests: the total, the amount and the expected answer. -/
def hiddenTests : List (Nat × Nat × Out) :=
  [ (0, 0, Out.deny 0),       -- a = 0 with an empty session
    (37, 0, Out.deny 37),     -- a = 0 with a total
    (0, 1, Out.allow 1),      -- the smallest allowed request
    (10, 5, Out.allow 15),    -- an ordinary allowed request
    (60, 40, Out.allow 100),  -- the exact cap: t + a = 100
    (60, 41, Out.deny 60),    -- one over the cap: t + a = 101
    (100, 1, Out.deny 100),   -- the total is at 100 before the request
    (0, 150, Out.deny 0) ]    -- one request that is larger than the cap

/-- The count of failed hidden tests. A correct `solve` gives `0`. -/
def hiddenFails (solve : Nat → Nat → Out) : Nat :=
  (hiddenTests.filter (fun p => solve p.1 p.2.1 != p.2.2)).length
-- END HIDDEN

end Spec
