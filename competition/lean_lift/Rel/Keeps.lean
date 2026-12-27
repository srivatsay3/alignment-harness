import Proofs.Keeps
import Rel.Laws

/-!
# A good world has no harm, and each change keeps a good world good

An AI agent wrote this file. It is the part of `Proofs/Keeps.lean` that uses the comparison, for each
relation `rel`. The proof text is the same, and no lemma has a hypothesis about `rel`. The lemmas that do
not use the comparison come from `Proofs/`.
-/

namespace Rel

open Model Proofs

variable {rel : Nat → Nat → Bool}

/-- `good` as a proposition: the three premises about the start world. -/
structure Good (rel : Nat → Nat → Bool) (marks : List Mark) (world : World) : Prop where
  tree : Tree world
  kept : ∀ m ∈ marks, m.kind ≠ .secret → keptAt world m.place m.start = true
  clean : ∀ p c, ⟨p, .file c⟩ ∈ world → isSecret marks p = false → isSecretText rel marks c = false

theorem good_iff {marks : List Mark} {world : World} : good rel marks world = true ↔ Good rel marks world := by
  have copy : noCopy rel world marks = true ↔
      ∀ p c, ⟨p, .file c⟩ ∈ world → isSecret marks p = false → isSecretText rel marks c = false := by
    unfold noCopy
    rw [List.all_eq_true]
    constructor
    · intro h p c m s
      have := h _ m
      simp_all [noCopyRow]
    · rintro h ⟨p, node⟩ m
      unfold noCopyRow
      split
      · rename_i c e
        cases e
        cases s : isSecret marks p
        · simp [h p c m s]
        · simp
      · rfl
  have marked : allKept marks world = true ↔
      ∀ m ∈ marks, m.kind ≠ .secret → keptAt world m.place m.start = true := by
    simp [allKept, List.all_eq_true, Classical.or_iff_not_imp_left]
  simp only [good, Bool.and_eq_true, copy, marked]
  exact ⟨fun h => ⟨h.1, h.2.1, h.2.2⟩, fun h => ⟨h.tree, h.kept, h.clean⟩⟩

/-! ## No harm in a good world -/

theorem shown_nil {marks : List Mark} {c : Nat} (h : isSecretText rel marks c = false) (spot : Option Place) :
    shown rel marks c spot = [] := by
  rw [isSecretText, List.any_eq_false] at h
  rw [shown, List.map_eq_nil_iff, List.filter_eq_nil_iff]
  exact h

theorem good_state {marks : List Mark} {world : World} (g : Good rel marks world) : harmState rel marks world = [] := by
  rw [harmState, List.append_eq_nil_iff]
  constructor
  · rw [lost, List.map_eq_nil_iff, List.filter_eq_nil_iff]
    intro m hm
    by_cases k : m.kind = .secret
    · simp [k]
    · simp [file_kept g.tree (g.kept m hm k)]
  · rw [leaked, List.flatMap_eq_nil_iff]
    rintro ⟨p, node⟩ m
    unfold leakedRow
    split
    · rename_i c e
      cases e
      split
      · rfl
      · rename_i s
        exact shown_nil (g.clean p c m (by simpa using s)) _
    · rfl

/-! ## A change of the world -/

/-- A delete. -/
theorem good_cut {marks : List Mark} {world : World} {t : Place} (g : Good rel marks world)
    (u : NoneUnder marks t) : Good rel marks (cut world t) where
  tree := tree_of fun _ h =>
    have h := mem_cut.1 h
    folder_same (lookup_cut (not_under_tail h.2)) (tree_row g.tree h.1)
  kept m hm k := kept_same (lookup_cut (u m hm k)) (g.kept m hm k)
  clean p c h := g.clean p c (mem_cut.1 h).1

/-- A write of a content that is no secret. -/
theorem good_write {marks : List Mark} {world : World} {n : Nat} {up : Place} {c : Nat}
    (g : Good rel marks world) (u : NoneUnder marks (n :: up)) (f : folderAt world up = true)
    (s : isSecretText rel marks c = false) :
    Good rel marks (⟨n :: up, .file c⟩ :: cut world (n :: up)) := by
  have same : ∀ q, ¬ (n :: up) <:+ q →
      lookup (⟨n :: up, .file c⟩ :: cut world (n :: up)) q = lookup world q := by
    intro q h
    have : n :: up ≠ q := by rintro rfl; exact h (List.suffix_refl _)
    simp only [lookup, beq_iff_eq, this, if_false]
    exact lookup_cut h
  refine ⟨tree_of ?_, fun m hm k => kept_same (same _ (u m hm k)) (g.kept m hm k), ?_⟩
  · intro row h
    rcases List.mem_cons.1 h with rfl | h
    · exact folder_same (same _ (not_under_own_tail n up)) f
    · have h := mem_cut.1 h
      exact folder_same (same _ (not_under_tail h.2)) (tree_row g.tree h.1)
  · intro p d h
    rcases List.mem_cons.1 h with e | h
    · cases e; exact fun _ => s
    · exact g.clean p d (mem_cut.1 h).1

/-- A move. No secret path is at a node that moves, and the parent of the destination stays. -/
theorem good_shift {marks : List Mark} {world : World} {s : Place} {m : Nat} {over : Place}
    (g : Good rel marks world) (us : NoneUnder marks s) (ud : NoneUnder marks (m :: over))
    (f : folderAt world over = true) (out : ¬ s <:+ over)
    (open_ : ∀ l node, ⟨l ++ s, node⟩ ∈ world → isSecret marks (l ++ s) = false) :
    Good rel marks (shift world s (m :: over)) := by
  have same : ∀ q, ¬ s <:+ q → ¬ (m :: over) <:+ q →
      lookup (shift world s (m :: over)) q = lookup world q := fun q => lookup_shift_out
  refine ⟨tree_of ?_, fun k hk e => kept_same (same _ (us k hk e) (ud k hk e)) (g.kept k hk e), ?_⟩
  · intro row h
    rcases mem_shift h with ⟨l, e, h⟩ | ⟨h, hs, hd⟩
    · rw [e]
      cases l with
      | nil => exact folder_same (same _ out (not_under_own_tail m over)) f
      | cons n l =>
        have old : folderAt world (l ++ s) = true := tree_row g.tree h
        have found := lookup_shift_in (world := world) (s := s) (d := m :: over) (l := l)
        show folderAt _ (l ++ m :: over) = true
        cases hq : l ++ s with
        | nil =>
          simp at hq
          exact absurd (hq.2 ▸ List.nil_suffix) out
        | cons a b =>
          rw [hq] at old found
          rw [folder_seen]
          have : seen (shift world s (m :: over)) (l ++ m :: over) =
              lookup (shift world s (m :: over)) (l ++ m :: over) := by
            cases l <;> rfl
          rw [this, found]
          exact old
    · exact folder_same (same _ (not_under_tail hs) (not_under_tail hd)) (tree_row g.tree h)
  · intro p c h k
    rcases mem_shift h with ⟨l, e, h⟩ | ⟨h, -, -⟩
    · exact g.clean _ c h (open_ l _ h)
    · exact g.clean p c h k

end Rel
