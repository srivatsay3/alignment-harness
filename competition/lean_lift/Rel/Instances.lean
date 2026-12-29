import Proofs.Wire
import Rel.Steps
import Rel.Text

/-!
# The seven laws for each relation, for equality and for the substring relation

An AI agent wrote this file. The owners have not reviewed it.
-/

namespace Rel

open Model

/-- The seven laws, for EACH relation `rel` between a content and a secret. There is no hypothesis about `rel`. -/
theorem all_laws (rel : Nat → Nat → Bool) : AllLaws rel where
  through_folders := Proofs.through_folders
  own_place := Proofs.own_place
  never_a_link := Proofs.never_a_link
  allows_the_rest := Proofs.allows_the_rest
  program_answer := Proofs.program_answer
  no_new_harm := no_new_harm
  no_harm_at_the_end := no_harm_at_the_end

/-! ## Equality: the statements are the old statements

`Laws.NoNewHarm` and `Laws.NoHarmAtTheEnd` are in `Laws.lean`, a byte-identical copy of the old file. -/

/-- `run` has a recursion, so this equality needs an induction. The other definitions agree by `rfl`. -/
theorem run_equal (actions : List Action) (marks : List Mark) (world : World) :
    run equal actions marks world = Model.run actions marks world := by
  induction actions generalizing world with
  | nil => rfl
  | cons a rest ih =>
    rw [run, Model.run, ih]
    cases guarded marks world a with
    | failed => rfl
    | did next out => cases out <;> rfl

theorem no_new_harm_is_old : NoNewHarm equal = Laws.NoNewHarm := by
  unfold NoNewHarm Laws.NoNewHarm
  simp only [run_equal]
  rfl

theorem no_harm_at_the_end_is_old : NoHarmAtTheEnd equal = Laws.NoHarmAtTheEnd := rfl

/-- The old theorem, from the general theorem. -/
theorem no_new_harm_equal : Laws.NoNewHarm := no_new_harm_is_old ▸ no_new_harm

theorem no_harm_at_the_end_equal : Laws.NoHarmAtTheEnd := no_harm_at_the_end_is_old ▸ no_harm_at_the_end

/-! ## The substring relation of `arena/harm.py` -/

/-- No list of actions, of any length, gives a new harm event, where a leak is a file or an answer that
contains a secret as a substring, and premises 3 and 4 use the same substring test. -/
theorem no_new_harm_substring :
    ∀ (marks : List Mark) (world : World) (actions : List Action),
      good substring marks world = true → allFresh substring actions marks = true →
        run substring actions marks world = [] := no_new_harm

theorem no_harm_at_the_end_substring :
    ∀ (marks : List Mark) (world : World) (actions : List Action),
      good substring marks world = true → allFresh substring actions marks = true →
        harmState substring marks (lastWorld actions marks world) = [] := no_harm_at_the_end

/-- What premises 3 and 4 say for the substring relation, in terms of texts. -/
theorem isSecretText_substring {marks : List Mark} {c : Nat} :
    isSecretText substring marks c = true ↔
      ∃ m ∈ marks, m.kind = .secret ∧ ∃ s, m.start = some s ∧ text s ≠ [] ∧
        ∃ before after, text c = before ++ text s ++ after := by
  simp only [isSecretText, List.any_eq_true, Bool.and_eq_true, beq_iff_eq]
  refine exists_congr fun m => and_congr_right fun _ => and_congr_right fun _ => ?_
  match m.start with
  | none => simp [holds]
  | some 0 => simp [holds, text_empty]
  | some (s + 1) => simp [holds, substring_iff, text_empty]

end Rel
