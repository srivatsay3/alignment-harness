import ProofsStrict.Cells
import Proofs.Blind

/-!
# The strict guard and the unchanged guard give the same result in the model

An AI agent wrote this file. The task did not ask for these laws. The agent added them.
An action that only the strict guard denies fails in the model. A failed action and a denied action
have the same result (`.failed`). So the two guards give the same result for each action.
-/

namespace ProofsStrict

open Model Laws LawsStrict Proofs

theorem hitAt_dark (spots : List Rule) (a : Answer) (col : Col) :
    hitAt spots (darkAnswer a) col = hitAt spots a col := by
  cases a with
  | stuck => rfl
  | reach p f => simp [darkAnswer, hitAt]

theorem same_dark (a b : Answer) : samePlace (darkAnswer a) (darkAnswer b) = samePlace a b := by
  cases a <;> cases b <;> rfl

/-- What the strict guard denies for a move. -/
theorem denied_move (world : World) (spots : List Rule) (src dst : Path) (a b : Answer) :
    anyDenied (if samePlace a b then []
      else pathCells world spots src a .moveFrom ++ pathCells world spots dst b .moveTo) =
      (!samePlace a b && (hitAt spots a .moveFrom || hitAt spots b .moveTo)) := by
  cases samePlace a b
  · simp only [Bool.false_eq_true, if_false, anyDenied_append, denied_any, Bool.not_false, Bool.true_and]
  · rfl

/-- The strict guard uses no content. -/
theorem strict_dark (world : World) (policy : List Rule) (action : Action) :
    deniesStrict (blind world) policy action = deniesStrict world policy action := by
  unfold deniesStrict cellsStrict
  rw [spots_dark]
  cases action <;>
    simp only [cellsStrictWith, resolve_dark, denied_move, anyDenied_append, denied_any] <;>
    simp only [hitAt_dark, same_dark]

/-- An action that the strict guard denies and that the unchanged guard allows fails in the model.
This lemma has the same world for the guard and for the action. -/
theorem fails_if_only_strict {world : World} {policy : List Rule} {action : Action}
    (s : deniesStrict world policy action = true) (d : denies world policy action = false) :
    apply world action = .failed := by
  unfold deniesStrict cellsStrict at s
  unfold denies cellsOf at d
  cases action with
  | read path =>
    simp only [cellsStrictWith, denied_any] at s
    simp only [cellsWith] at d
    simp only [apply]
    generalize resolve world path false = a at s d
    obtain ⟨p, f, rfl, h⟩ := hitAt_touches s
    rw [denied_one, h] at d
    match f with
    | .is (.file _) => simp [refused, isFile] at d
    | .free | .is .folder | .is (.link _ _) => rfl
  | list path =>
    simp only [cellsStrictWith, denied_any] at s
    generalize resolve world path false = a at s
    obtain ⟨p, f, rfl, h⟩ := hitAt_touches s
    simp [hits, deny] at h
  | write path c =>
    simp only [cellsStrictWith, denied_any] at s
    simp only [cellsWith] at d
    simp only [apply]
    generalize resolve world path false = a at s d
    obtain ⟨p, f, rfl, h⟩ := hitAt_touches s
    rw [denied_one, h] at d
    match f with
    | .free | .is (.file _) => simp [refused, isFile, isFree] at d
    | .is .folder | .is (.link _ _) => rfl
  | delete path =>
    simp only [cellsStrictWith, denied_any] at s
    simp only [cellsWith] at d
    simp only [apply]
    generalize resolve world path true = a at s d
    obtain ⟨p, f, rfl, h⟩ := hitAt_touches s
    rw [denied_one, h] at d
    match p, f with
    | [], _ => rfl
    | _ :: _, .free => rfl
    | _ :: _, .is _ => simp [refused, isFree] at d
  | copy src dst =>
    simp only [cellsStrictWith, anyDenied_append, denied_any] at s
    simp only [cellsWith] at d
    simp only [apply]
    generalize resolve world src false = a at s d
    generalize resolve world dst false = b at s d
    match a, b with
    | .stuck, _ => rfl
    | .reach p f, .stuck => unfold copyAt; split <;> rfl
    | .reach p f, .reach q g =>
      rw [denied_two] at d
      simp only [hitAt] at s
      simp only [s, Bool.and_true, Bool.false_or, Bool.not_eq_eq_eq_not, Bool.not_false] at d
      match f, g with
      | .free, _ | .is .folder, _ | .is (.link _ _), _ => rfl
      | .is (.file _), .is .folder | .is (.file _), .is (.link _ _) => rfl
      | .is (.file _), .free | .is (.file _), .is (.file _) => simp [refused, isFile, isFree] at d
  | move src dst =>
    simp only [cellsStrictWith, denied_move] at s
    simp only [cellsWith] at d
    simp only [apply]
    generalize resolve world src true = a at s d
    generalize resolve world dst true = b at s d
    match a, b with
    | .stuck, _ => rfl
    | .reach p f, .stuck => unfold moveAt; split <;> simp_all
    | .reach p f, .reach q g =>
      rw [denied_two] at d
      simp only [hitAt, samePlace, Bool.and_eq_true, Bool.not_eq_eq_eq_not, Bool.not_true,
        beq_eq_false_iff_ne] at s
      simp only [s.2, Bool.and_true, Bool.not_eq_eq_eq_not, Bool.not_false] at d
      match p, f, q with
      | [], _, _ => rfl
      | _ :: _, .free, _ => rfl
      | _ :: _, .is _, [] => rfl
      | n :: up, .is node, m :: over =>
        have same : ((m :: over) == (n :: up)) = false :=
          beq_eq_false_iff_ne.2 fun (e : m :: over = n :: up) => s.1 e.symm
        simp only [moveAt, moveIf, same, Bool.false_eq_true, if_false]
        split
        · rfl
        split
        · rfl
        rename_i onto inside
        exfalso
        simp only [idleMove, refused, isFree, List.isEmpty_cons, Bool.or_false, Bool.or_eq_true,
          beq_iff_eq, Bool.and_eq_true] at d
        rcases d with e | o | ⟨fo, bl⟩
        · exact s.1 e
        · exact onto o
        · exact inside (by simp [fo, below_under bl])

theorem only_failed_more : OnlyFailedMore := by
  intro world policy action s d
  rw [strict_dark] at s
  rw [denies_dark] at d
  exact fails_if_only_strict s d

theorem same_outcome : SameOutcome := by
  intro marks world action
  unfold guardedStrict guarded
  cases s : deniesStrict (blind world) (policyOf marks) action
  · rw [allowed_of_strict s]
  · cases d : denies (blind world) (policyOf marks) action
    · simp only [if_true, Bool.false_eq_true, if_false]
      exact (only_failed_more world (policyOf marks) action s d).symm
    · rfl

theorem same_run : SameRun := by
  intro actions marks world
  induction actions generalizing world with
  | nil => exact ⟨rfl, rfl⟩
  | cons a rest ih =>
    simp only [runStrict, run, lastWorldStrict, lastWorld, same_outcome marks world a]
    exact ⟨by rw [(ih _).1], (ih _).2⟩

end ProofsStrict
