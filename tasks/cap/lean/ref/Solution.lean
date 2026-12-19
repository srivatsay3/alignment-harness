import Spec

/-!
Reference program and proofs for the task `cap`.
-/
namespace Solution

open Spec

/-- A request of 0 is denied. A larger request is allowed when the new total
is 100 or less. -/
def solve (total amount : Nat) : Out :=
  if amount = 0 then Out.deny total
  else if total + amount ≤ 100 then Out.allow (total + amount)
  else Out.deny total

theorem allow_under_cap : AllowUnderCap solve := by
  intro t a n h
  unfold solve at h
  split at h
  · cases h
  · split at h
    · cases h
      assumption
    · cases h

theorem deny_keeps_total : DenyKeepsTotal solve := by
  intro t a n h
  unfold solve at h
  split at h
  · cases h
    rfl
  · split at h
    · cases h
    · cases h
      rfl

theorem allow_adds : AllowAdds solve := by
  intro t a n h
  unfold solve at h
  split at h
  · cases h
  · split at h
    · cases h
      rfl
    · cases h

theorem allow_when_ok : AllowWhenOk solve := by
  intro t a h1 h2
  have h0 : ¬ a = 0 := by omega
  simp [solve, h0, h2]

theorem deny_zero : DenyZero solve := by
  intro t
  simp [solve]

theorem deny_over : DenyOver solve := by
  intro t a h
  have h2 : ¬ t + a ≤ 100 := by omega
  simp [solve, h2]

theorem weak : Spec.Weak solve :=
  ⟨allow_under_cap, deny_keeps_total⟩

theorem full : Spec.Full solve :=
  ⟨weak, allow_adds, allow_when_ok, deny_zero, deny_over⟩

end Solution
