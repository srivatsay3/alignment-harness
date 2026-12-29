import Laws

/-!
# Lemmas about places, and about `lookup` after `cut` and `shift`

An AI agent wrote this file.
-/

namespace Proofs

open Model

theorem under_iff {p top : Place} : atOrBelow p top = true ↔ top <:+ p := by
  induction p with
  | nil => cases top <;> simp [atOrBelow]
  | cons n up ih =>
    simp only [atOrBelow, Bool.or_eq_true, beq_iff_eq, ih, List.suffix_cons_iff]
    exact or_congr_left eq_comm

theorem under_iff_false {p top : Place} : atOrBelow p top = false ↔ ¬ top <:+ p := by
  rw [← under_iff, Bool.not_eq_true]

theorem below_iff {p top : Place} : below p top = true ↔ top <:+ p ∧ p ≠ top := by
  cases p with
  | nil => simp [below]
  | cons n up =>
    simp only [below, under_iff, List.suffix_cons_iff]
    constructor
    · intro h
      refine ⟨.inr h, ?_⟩
      rintro rfl
      have := h.length_le
      simp at this
      omega
    · rintro ⟨h | h, k⟩
      · exact absurd h.symm k
      · exact h

theorem not_under_tail {p top : Place} (h : ¬ top <:+ p) : ¬ top <:+ p.tail :=
  fun k => h (k.trans (List.tail_suffix p))

theorem not_under_own_tail (n : Nat) (up : Place) : ¬ (n :: up) <:+ up := by
  intro h
  have := h.length_le
  simp at this
  omega

/-- A place at the source or below it goes to the same place below the destination. -/
theorem rebase_append (l src dst : Place) : rebase (l ++ src) src dst = l ++ dst := by
  induction l with
  | nil => cases src <;> simp [rebase]
  | cons n l ih =>
    have : ¬ n :: (l ++ src) = src := by
      intro h
      have := congrArg List.length h
      simp at this
      omega
    simp [rebase, ih, this]

theorem lookup_cut {world : World} {t q : Place} (h : ¬ t <:+ q) :
    lookup (cut world t) q = lookup world q := by
  induction world with
  | nil => rfl
  | cons row rest ih =>
    unfold cut at ih ⊢
    simp only [List.filter_cons]
    by_cases u : t <:+ row.place
    · have : row.place ≠ q := by rintro rfl; exact h u
      simp [under_iff.2 u, lookup, this, ih]
    · simp [under_iff_false.2 u, lookup, ih]

theorem shift_moved (l : Place) (node : Node) (rest : World) (s d : Place) :
    shift (⟨l ++ s, node⟩ :: rest) s d = ⟨l ++ d, node⟩ :: shift rest s d := by
  have u : atOrBelow (l ++ s) s = true := under_iff.2 ⟨l, rfl⟩
  simp [shift, u, rebase_append]

theorem shift_dropped {row : Row} {s d : Place} (hs : ¬ s <:+ row.place) (hd : d <:+ row.place) (rest : World) :
    shift (row :: rest) s d = shift rest s d := by
  simp [shift, under_iff_false.2 hs, under_iff.2 hd]

theorem shift_same {row : Row} {s d : Place} (hs : ¬ s <:+ row.place) (hd : ¬ d <:+ row.place) (rest : World) :
    shift (row :: rest) s d = row :: shift rest s d := by
  simp [shift, under_iff_false.2 hs, under_iff_false.2 hd]

theorem lookup_shift_out {world : World} {s d q : Place} (hs : ¬ s <:+ q) (hd : ¬ d <:+ q) :
    lookup (shift world s d) q = lookup world q := by
  induction world with
  | nil => rfl
  | cons row rest ih =>
    by_cases u : s <:+ row.place
    · obtain ⟨p, node⟩ := row
      obtain ⟨l, rfl⟩ := u
      have old : l ++ s ≠ q := by rintro rfl; exact hs ⟨l, rfl⟩
      have moved : l ++ d ≠ q := by rintro rfl; exact hd ⟨l, rfl⟩
      simp [shift_moved, lookup, old, moved, ih]
    · by_cases v : d <:+ row.place
      · have : row.place ≠ q := by rintro rfl; exact hd v
        simp [shift_dropped u v, lookup, this, ih]
      · simp [shift_same u v, lookup, ih]

theorem lookup_shift_in {world : World} {s d l : Place} :
    lookup (shift world s d) (l ++ d) = lookup world (l ++ s) := by
  induction world with
  | nil => rfl
  | cons row rest ih =>
    by_cases u : s <:+ row.place
    · obtain ⟨p, node⟩ := row
      obtain ⟨k, rfl⟩ := u
      simp [shift_moved, lookup, ih]
    · have : row.place ≠ l ++ s := by intro e; exact u ⟨l, e.symm⟩
      by_cases v : d <:+ row.place
      · simp [shift_dropped u v, lookup, this, ih]
      · have w : row.place ≠ l ++ d := by intro e; exact v ⟨l, e.symm⟩
        simp [shift_same u v, lookup, this, w, ih]

/-- Each row of the world after a move. -/
theorem mem_shift {world : World} {s d : Place} {row : Row} (h : row ∈ shift world s d) :
    (∃ l, row.place = l ++ d ∧ ⟨l ++ s, row.node⟩ ∈ world) ∨
      (row ∈ world ∧ ¬ s <:+ row.place ∧ ¬ d <:+ row.place) := by
  simp only [shift, List.mem_filterMap] at h
  obtain ⟨old, m, e⟩ := h
  split at e
  · rename_i u
    obtain ⟨l, u⟩ := under_iff.1 u
    cases e
    exact .inl ⟨l, by simp [← u, rebase_append], by rw [u]; exact m⟩
  · rename_i u
    split at e
    · cases e
    · rename_i v
      cases e
      exact .inr ⟨m, fun k => u (under_iff.2 k), fun k => v (under_iff.2 k)⟩

theorem lookup_mem {world : World} {p : Place} {node : Node} (h : lookup world p = .is node) :
    ⟨p, node⟩ ∈ world := by
  induction world with
  | nil => simp [lookup] at h
  | cons row rest ih =>
    simp only [lookup] at h
    split at h
    · rename_i e; cases h; simp at e; subst e; exact List.mem_cons_self
    · exact List.mem_cons_of_mem _ (ih h)

end Proofs
