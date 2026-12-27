import LawsStrict
import Proofs.Cells

/-!
# The cells that the strict guard denies, `denies_more` and `allows_the_rest_strict`

An AI agent wrote this file. It uses the lemmas of `Proofs/Cells.lean`.
-/

namespace ProofsStrict

open Model Laws LawsStrict Proofs

/-- The strict guard denies a path that resolves: the path hits a mark. There is no `refused` test. -/
theorem denied_path (world : World) (spots : List Rule) (path : Path) (p : Place) (f : Found) (col : Col) :
    anyDenied (pathCells world spots path (.reach p f) col) = hits spots p (isFolder f) col := by
  rw [← denied_lines world spots path p f col]
  simp [anyDenied, pathCells, List.any_map]
  rfl

theorem denied_stuck (world : World) (spots : List Rule) (path : Path) (col : Col) :
    anyDenied (pathCells world spots path .stuck col) = false := rfl

/-- What the strict guard denies for one path. -/
def hitAt (spots : List Rule) (answer : Answer) (col : Col) : Bool :=
  match answer with
  | .stuck => false
  | .reach p f => hits spots p (isFolder f) col

theorem denied_any (world : World) (spots : List Rule) (path : Path) (a : Answer) (col : Col) :
    anyDenied (pathCells world spots path a col) = hitAt spots a col := by
  cases a with
  | stuck => rfl
  | reach p f => exact denied_path world spots path p f col

/-- The unchanged guard denies one path only if the strict guard denies it. -/
theorem one_more {world : World} {spots : List Rule} {path : Path} {a : Answer} {col : Col}
    (h : anyDenied (onePath world spots path a col) = true) : hitAt spots a col = true := by
  cases a with
  | stuck => simp [onePath, refused, anyDenied] at h
  | reach p f => rw [denied_one] at h; simp_all [hitAt]

theorem two_more {idle : Bool} {world : World} {spots : List Rule} {src dst : Path} {a b : Answer} {c d : Col}
    (h : anyDenied (twoPaths idle world spots src a c dst b d) = true) :
    idle = false ∧ (hitAt spots a c = true ∨ hitAt spots b d = true) := by
  match a, b with
  | .stuck, _ => simp [twoPaths, refused, anyDenied] at h
  | .reach _ _, .stuck => simp [twoPaths, refused, anyDenied] at h
  | .reach p f, .reach q g => rw [denied_two] at h; simp_all [hitAt]

/-- A move that is not idle does not have its two paths at the same place. -/
theorem not_same {a b : Answer} (h : idleMove a b = false) : samePlace a b = false := by
  match a, b with
  | .stuck, _ => rfl
  | .reach _ _, .stuck => rfl
  | .reach s f, .reach d g => simp_all [idleMove, samePlace]

theorem denies_more : DeniesMore := by
  intro world policy action h
  unfold denies cellsOf at h
  unfold deniesStrict cellsStrict
  cases action with
  | read path | list path | write path _ | delete path =>
    simp only [cellsWith] at h
    simp only [cellsStrictWith, denied_any]
    exact one_more h
  | copy src dst =>
    simp only [cellsWith] at h
    simp only [cellsStrictWith, anyDenied_append, denied_any, Bool.or_eq_true]
    exact (two_more h).2
  | move src dst =>
    simp only [cellsWith] at h
    obtain ⟨idle, hit⟩ := two_more h
    simp only [cellsStrictWith, not_same idle, Bool.false_eq_true, if_false, anyDenied_append, denied_any,
      Bool.or_eq_true]
    exact hit

/-- If the strict guard allows an action, the unchanged guard allows it. -/
theorem allowed_of_strict {world : World} {policy : List Rule} {action : Action}
    (h : deniesStrict world policy action = false) : denies world policy action = false := by
  rw [Bool.eq_false_iff] at h ⊢
  exact fun d => h (denies_more world policy action d)

/-- A path that the strict guard denies touches a mark. -/
theorem hitAt_touches {policy : List Rule} {w : World} {a : Answer} {col : Col}
    (h : hitAt (spots policy w) a col = true) :
    ∃ p f, a = .reach p f ∧ hits (spots policy w) p (isFolder f) col = true := by
  cases a with
  | stuck => simp [hitAt] at h
  | reach p f => exact ⟨p, f, rfl, h⟩

theorem allows_the_rest_strict : AllowsTheRestStrict := by
  intro policy world action
  generalize blind world = w
  intro h
  rw [Bool.eq_false_iff]
  intro d
  unfold deniesStrict cellsStrict at d
  cases action with
  | read path | write path _ | delete path | list path =>
    simp only [cellsStrictWith, denied_any] at d
    obtain ⟨p, f, e, d⟩ := hitAt_touches d
    obtain ⟨k, d⟩ := hit_touches d
    cases k <;> simp_all [touches, shows, changes, removes, deny]
  | copy src dst =>
    simp only [cellsStrictWith, anyDenied_append, denied_any, Bool.or_eq_true] at d
    rcases d with d | d <;>
    · obtain ⟨p, f, e, d⟩ := hitAt_touches d
      obtain ⟨k, d⟩ := hit_touches d
      cases k <;> simp_all [touches, shows, changes, deny]
  | move src dst =>
    simp only [cellsStrictWith] at d
    split at d
    · simp [anyDenied] at d
    · simp only [anyDenied_append, denied_any, Bool.or_eq_true] at d
      rcases d with d | d <;>
      · obtain ⟨p, f, e, d⟩ := hitAt_touches d
        obtain ⟨k, d⟩ := hit_touches d
        cases k <;> simp_all [touches, changes, takes, removes, deny]

end ProofsStrict
