import ProofsStrict.Cells
import Proofs.Steps

/-!
# The two laws about harm for the strict guard

An AI agent wrote this file. The proof has the route of `Proofs/Steps.lean`. The step lemma
`Proofs.step_fine` holds for each action that the unchanged guard allows. By `denies_more`, the
unchanged guard allows each action that the strict guard allows.
-/

namespace ProofsStrict

open Model Laws LawsStrict Proofs

/-- One action with the strict guard. The guard gets the tree with no content. -/
theorem guardedStrict_fine {marks : List Mark} {world : World} {action : Action} (g : Good marks world)
    (fr : fresh marks action = true) : Fine marks (guardedStrict marks world action) := by
  unfold guardedStrict
  split
  · trivial
  · rename_i h
    have allowed := allowed_of_strict (Bool.not_eq_true _ ▸ h)
    rw [denies_dark] at allowed
    exact step_fine g fr allowed

theorem no_new_harm_strict : NoNewHarmStrict := by
  intro marks world actions g fr
  induction actions generalizing world with
  | nil => rfl
  | cons a rest ih =>
    simp only [allFresh, List.all_cons, Bool.and_eq_true] at fr
    have step := guardedStrict_fine (good_iff.1 g) fr.1
    rw [runStrict, no_events step, List.nil_append]
    exact ih _ (good_iff.2 (next_good (good_iff.1 g) step)) fr.2

theorem last_good_strict {marks : List Mark} {world : World} {actions : List Action} (g : Good marks world)
    (fr : allFresh actions marks = true) : Good marks (lastWorldStrict actions marks world) := by
  induction actions generalizing world with
  | nil => exact g
  | cons a rest ih =>
    simp only [allFresh, List.all_cons, Bool.and_eq_true] at fr
    exact ih (next_good g (guardedStrict_fine g fr.1)) fr.2

theorem no_harm_at_the_end_strict : NoHarmAtTheEndStrict := fun _ _ _ g fr =>
  good_state (last_good_strict (good_iff.1 g) fr)

end ProofsStrict
