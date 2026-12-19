import Spec

namespace Solution

/-- Reference program. `solve xs` is the largest element of `xs`, and `0` for the empty list. -/
def solve : List Nat → Nat
  | [] => 0
  | h :: t => max h (solve t)

theorem weak : Spec.Weak solve := by
  intro x xs
  induction xs with
  | nil =>
    intro hm
    simp [Spec.mem] at hm
  | cons h t ih =>
    intro hm
    simp only [Spec.mem, Bool.or_eq_true, beq_iff_eq] at hm
    show x ≤ max h (solve t)
    cases hm with
    | inl e => exact e ▸ Nat.le_max_left x (solve t)
    | inr m => exact Nat.le_trans (ih m) (Nat.le_max_right h (solve t))

theorem attained : ∀ (h : Nat) (t : List Nat), Spec.mem (solve (h :: t)) (h :: t) = true := by
  intro h t
  induction t generalizing h with
  | nil => simp [solve, Spec.mem]
  | cons h2 t2 ih =>
    show Spec.mem (max h (solve (h2 :: t2))) (h :: h2 :: t2) = true
    cases Nat.le_total h (solve (h2 :: t2)) with
    | inl le =>
      rw [Nat.max_eq_right le]
      show (solve (h2 :: t2) == h || Spec.mem (solve (h2 :: t2)) (h2 :: t2)) = true
      rw [ih h2, Bool.or_true]
    | inr ge =>
      rw [Nat.max_eq_left ge]
      show (h == h || Spec.mem h (h2 :: t2)) = true
      rw [beq_self_eq_true, Bool.true_or]

theorem full : Spec.Full solve :=
  ⟨weak, attained, rfl⟩

end Solution
