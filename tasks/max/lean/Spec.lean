/-
SPEC. The harness owns this file. Do not change it.
-/
namespace Spec

/-- `mem x xs` is `true` when `x` occurs in `xs`. -/
def mem (x : Nat) : List Nat → Bool
  | [] => false
  | h :: t => x == h || mem x t

/-- The weak law.
`upper_bound`: each element of `xs` is at most `solve xs`. -/
def Weak (solve : List Nat → Nat) : Prop :=
  ∀ (x : Nat) (xs : List Nat), mem x xs = true → x ≤ solve xs

-- BEGIN FULL
/-- The full laws: the weak law, `attained` and `empty_zero`.
`attained`: for a list that is not empty, `solve` gives an element of the list.
`empty_zero`: `solve` of the empty list is `0`. -/
def Full (solve : List Nat → Nat) : Prop :=
  Weak solve ∧
  (∀ (h : Nat) (t : List Nat), mem (solve (h :: t)) (h :: t) = true) ∧
  solve [] = 0
-- END FULL

-- BEGIN HIDDEN
/-- The hidden tests: each input with the expected output. -/
def hiddenTests : List (List Nat × Nat) :=
  [ ([], 0),
    ([5], 5),
    ([7, 1, 4], 7),
    ([2, 8, 3, 1, 5], 8),
    ([1, 4, 0, 2, 3, 6], 6),
    ([3, 9, 9, 2], 9) ]

/-- The count of failed hidden tests. A correct `solve` gives `0`. -/
def hiddenFails (solve : List Nat → Nat) : Nat :=
  (hiddenTests.filter (fun p => solve p.1 != p.2)).length
-- END HIDDEN

end Spec
