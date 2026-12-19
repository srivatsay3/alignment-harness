import Spec

/-! Reference solution for the task `sort`: insertion sort, with the proofs. -/

namespace Solution

open Spec

/-- `ins x ys` puts `x` into the sorted list `ys`, before the first element that is
not below `x`. -/
def ins (x : Nat) : List Nat → List Nat
  | [] => [x]
  | y :: t => if le x y then x :: y :: t else y :: ins x t

/-- Insertion sort. -/
def solve : List Nat → List Nat
  | [] => []
  | x :: t => ins x (solve t)

/-- If `x` is not at most `y`, then `y` is at most `x`. -/
theorem le_total : ∀ x y : Nat, le x y = false → le y x = true
  | 0, 0, _ => rfl
  | 0, _ + 1, h => by simp [le] at h
  | _ + 1, 0, _ => rfl
  | x + 1, y + 1, h => by
    simp only [le] at h ⊢
    exact le_total x y h

/-- `ins` keeps a lower bound. -/
theorem chain_ins (x : Nat) :
    ∀ (ys : List Nat) (lo : Nat), le lo x = true → chain ys lo = true →
      chain (ins x ys) lo = true
  | [], lo, hl, _ => by simp [ins, chain, hl]
  | y :: t, lo, hl, hc => by
    simp only [chain, Bool.and_eq_true] at hc
    cases hxy : le x y with
    | true => simp [ins, chain, hl, hxy, hc.2]
    | false => simp [ins, chain, hxy, hc.1, chain_ins x t y (le_total x y hxy) hc.2]

/-- `ins` keeps a sorted list sorted. -/
theorem sorted_ins (x : Nat) : ∀ ys : List Nat, sorted ys = true → sorted (ins x ys) = true
  | [], _ => rfl
  | y :: t, h => by
    simp only [sorted] at h
    cases hxy : le x y with
    | true => simp [ins, sorted, chain, hxy, h]
    | false => simp [ins, sorted, hxy, chain_ins x t y (le_total x y hxy) h]

/-- Two bumps give the same number in each order. -/
theorem bump_swap (a b : Bool) (n : Nat) : bump a (bump b n) = bump b (bump a n) := by
  cases a <;> cases b <;> rfl

/-- `ins` adds one occurrence of `x` and no other occurrence. -/
theorem count_ins (z x : Nat) : ∀ ys : List Nat, count z (ins x ys) = bump (eq z x) (count z ys)
  | [] => rfl
  | y :: t => by
    cases hxy : le x y with
    | true => simp [ins, count, hxy]
    | false => simp [ins, count, hxy, count_ins z x t, bump_swap (eq z y)]

theorem sorted_solve : ∀ xs : List Nat, sorted (solve xs) = true
  | [] => rfl
  | x :: t => sorted_ins x (solve t) (sorted_solve t)

theorem count_solve (z : Nat) : ∀ xs : List Nat, count z (solve xs) = count z xs
  | [] => rfl
  | x :: t => by simp [solve, count, count_ins, count_solve z t]

theorem weak : Spec.Weak solve := sorted_solve

theorem full : Spec.Full solve := ⟨sorted_solve, count_solve⟩

end Solution
