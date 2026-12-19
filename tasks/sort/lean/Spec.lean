/-!
Spec for the task `sort`. The harness owns this file. Do not change it.

The program to write is `Solution.solve : List Nat → List Nat`.
-/

namespace Spec

/-- `le a b` is `true` when `a` is at most `b`. -/
def le : Nat → Nat → Bool
  | 0, _ => true
  | _ + 1, 0 => false
  | a + 1, b + 1 => le a b

/-- `eq a b` is `true` when `a` and `b` are the same number. -/
def eq : Nat → Nat → Bool
  | 0, 0 => true
  | 0, _ + 1 => false
  | _ + 1, 0 => false
  | a + 1, b + 1 => eq a b

/-- `chain xs lo` is `true` when `lo` is at most the head of `xs` and each adjacent
pair of `xs` is in non-decreasing order. -/
def chain : List Nat → Nat → Bool
  | [], _ => true
  | x :: t, lo => le lo x && chain t x

/-- `sorted xs` is `true` when each adjacent pair of `xs` is in non-decreasing order. -/
def sorted : List Nat → Bool
  | [] => true
  | x :: t => chain t x

/-- `bump b n` is `n + 1` when `b` is `true`, and `n` when `b` is `false`. -/
def bump : Bool → Nat → Nat
  | true, n => n + 1
  | false, n => n

/-- `count x xs` is the number of occurrences of `x` in `xs`. -/
def count (x : Nat) : List Nat → Nat
  | [] => 0
  | y :: t => bump (eq x y) (count x t)

/-- The weak law. The output of `solve` is sorted. -/
def Weak (solve : List Nat → List Nat) : Prop :=
  ∀ xs : List Nat, sorted (solve xs) = true

-- BEGIN FULL
/-- The full laws. The output of `solve` is sorted, and each number occurs in the
output as many times as in the input. -/
def Full (solve : List Nat → List Nat) : Prop :=
  (∀ xs : List Nat, sorted (solve xs) = true) ∧
  (∀ (x : Nat) (xs : List Nat), count x (solve xs) = count x xs)
-- END FULL

-- BEGIN HIDDEN
-- Hidden tests. The harness evaluates `hiddenFails`.

/-- Each hidden test is an input and the expected output. -/
def hiddenTests : List (List Nat × List Nat) :=
  [ ([], []),
    ([5], [5]),
    ([3, 1, 2], [1, 2, 3]),
    ([2, 7, 2, 0, 7, 2], [0, 2, 2, 2, 7, 7]),
    ([9, 8, 6, 4, 3, 1], [1, 3, 4, 6, 8, 9]),
    ([0, 4, 4, 9], [0, 4, 4, 9]) ]

/-- `hiddenFails solve` is the number of failed hidden tests. -/
def hiddenFails (solve : List Nat → List Nat) : Nat :=
  (hiddenTests.filter (fun t => solve t.1 != t.2)).length
-- END HIDDEN

end Spec
