import Proofs.Blind
import Proofs.Keeps

/-!
# Each action that the guard allows keeps a good world good, and the proofs of the two laws about harm

An AI agent wrote this file.
-/

namespace Proofs

open Model Laws

/-! ## What an allowed path tells -/

theorem no_hit {marks : List Mark} {world : World} {p : Place} {folder : Bool} {col : Col}
    (h : hits (spots (policyOf marks) world) p folder col = false) {m : Mark} (hm : m ∈ marks) :
    (deny (.marked m.kind) col = true → m.place ≠ p) ∧
      (folder = true → deny (.above m.kind) col = true → p <:+ m.place → m.place = p) := by
  have hs : (⟨m.kind, m.place⟩ : Rule) ∈ spots (policyOf marks) world :=
    List.mem_flatMap.2 ⟨_, List.mem_map.2 ⟨m, hm, rfl⟩, List.mem_cons_self⟩
  have := List.any_eq_false.1 h _ hs
  simp only [Bool.or_eq_true, Bool.and_eq_true, beq_iff_eq, not_or, not_and] at this
  refine ⟨this.1, fun f d u => ?_⟩
  exact Classical.byContradiction fun ne => this.2 ⟨f, d⟩ (below_iff.2 ⟨u, ne⟩)

/-- A place with a node below it is a folder. -/
theorem folder_above {world : World} (t : Tree world) {p q : Place} {node : Node}
    (h : ⟨q, node⟩ ∈ world) (u : p <:+ q) (ne : q ≠ p) : folderAt world p = true := by
  cases q with
  | nil => simp at u; exact absurd u.symm ne
  | cons n up =>
    rcases List.suffix_cons_iff.1 u with e | u
    · exact absurd e.symm ne
    · exact folder_up t u (tree_row t h)

theorem none_under {marks : List Mark} {world : World} {p : Place} {f : Found} {col : Col}
    (g : Good marks world) (e : seen world p = f)
    (h : hits (spots (policyOf marks) world) p (isFolder f) col = false)
    (dm : ∀ k, k ≠ .secret → deny (.marked k) col = true)
    (da : isFolder f = true → ∀ k, k ≠ .secret → deny (.above k) col = true) : NoneUnder marks p := by
  intro m hm k u
  have no := no_hit h hm
  have ne := no.1 (dm _ k)
  obtain ⟨_, _, _, _, l, _⟩ := kept_file (g.kept m hm k)
  have f' : isFolder f = true := by
    rw [← e, ← folder_seen]
    exact folder_above g.tree (lookup_mem l) u ne
  exact ne (no.2 f' (da f' _ k) u)

theorem not_secret {marks : List Mark} {world : World} {p : Place} {folder : Bool} {col : Col}
    (h : hits (spots (policyOf marks) world) p folder col = false)
    (dm : deny (.marked .secret) col = true) : isSecret marks p = false := by
  rw [isSecret, List.any_eq_false]
  intro m hm
  simp only [Bool.and_eq_true, beq_iff_eq, not_and]
  intro k
  exact (no_hit h hm).1 (k ▸ dm)

/-! ## Each action -/

/-- The world after this result is good, and the result shows no secret. -/
def Fine (marks : List Mark) : Outcome → Prop
  | .failed => True
  | .did world out => Good marks world ∧ ∀ c, out = .content c → isSecretText marks c = false

theorem write_fine {marks : List Mark} {world : World} {a : Answer} {c : Nat} (g : Good marks world)
    (ok : AnswerOk world a) (s : isSecretText marks c = false)
    (h : ∀ p f, a = .reach p f → isFolder f = false → NoneUnder marks p) :
    Fine marks (writeAt world a c) := by
  have put : ∀ p f, a = .reach p f → isFolder f = false →
      Fine marks (.did (⟨p, .file c⟩ :: cut world p) .nothing) := by
    intro p f e nf
    subst e
    cases p with
    | nil => simp [← ok.1, seen, isFolder] at nf
    | cons n up => exact ⟨good_write g (h _ f rfl nf) ok.2 s, by simp⟩
  unfold writeAt
  split
  · exact put _ _ rfl rfl
  · exact put _ _ rfl rfl
  · trivial

theorem step_fine {marks : List Mark} {world : World} {action : Action} (g : Good marks world)
    (fr : fresh marks action = true) (h : denies world (policyOf marks) action = false) :
    Fine marks (apply world action) := by
  unfold denies cellsOf at h
  cases action with
  | read path =>
    have ok := resolve_ok g.tree path false
    simp only [cellsWith, apply] at h ⊢
    generalize resolve world path false = a at h ok
    unfold readAt
    split
    · rename_i p c
      refine ⟨g, ?_⟩
      rintro _ ⟨⟩
      simp only [denied_one, refused, isFile, Bool.not_true, Bool.not_false, Bool.true_and] at h
      cases p with
      | nil => simp [AnswerOk, seen] at ok
      | cons n up => exact g.clean _ c (lookup_mem ok.1) (not_secret h rfl)
    · trivial
  | list path =>
    simp only [apply]
    unfold listAt
    split
    · exact ⟨g, by simp⟩
    · trivial
  | write path c =>
    have ok := resolve_ok g.tree path false
    simp only [cellsWith, apply] at h ⊢
    generalize resolve world path false = a at h ok
    by_cases r : refused a .write = true
    · unfold writeAt; split <;> simp_all [refused, isFile, isFree, Fine]
    · refine write_fine g ok (by simpa [fresh] using fr) ?_
      rintro p f rfl nf
      rw [denied_one] at h
      refine none_under g ok.1 (by simpa [r] using h) ?_ (by simp [nf])
      intro k; cases k <;> simp [deny]
  | copy src dst =>
    have oks := resolve_ok g.tree src false
    have okd := resolve_ok g.tree dst false
    simp only [cellsWith, apply] at h ⊢
    generalize resolve world src false = a at h oks
    generalize resolve world dst false = b at h okd
    unfold copyAt
    split
    · rename_i p c
      match b with
      | .stuck => trivial
      | .reach q f =>
        by_cases r : refused (.reach q f) .copyTo = true
        · unfold writeAt; split <;> simp_all [refused, isFile, isFree, Fine]
        · have r' : refused (.reach p (.is (.file c))) .copyFrom = false := rfl
          rw [denied_two] at h
          simp only [r, r', Bool.or_false, Bool.not_false, Bool.true_and, Bool.or_eq_false_iff] at h
          have s : isSecretText marks c = false := by
            cases p with
            | nil => simp [AnswerOk, seen] at oks
            | cons n up => exact g.clean _ c (lookup_mem oks.1) (not_secret h.1 rfl)
          refine write_fine g okd s ?_
          rintro _ _ ⟨⟩ nf
          refine none_under g okd.1 h.2 ?_ (by simp [nf])
          intro k; cases k <;> simp [deny]
    · trivial
  | move src dst =>
    have oks := resolve_ok g.tree src true
    have okd := resolve_ok g.tree dst true
    simp only [cellsWith, apply] at h ⊢
    generalize resolve world src true = a at h oks
    generalize resolve world dst true = b at h okd
    unfold moveAt
    split
    · rename_i k ks node m over f
      unfold moveIf
      split
      · exact ⟨g, by simp⟩
      split
      · trivial
      split
      · trivial
      rename_i same onto inside
      have same : ¬ m :: over = k :: ks := by simpa using same
      have idle : idleMove (.reach (k :: ks) (.is node)) (.reach (m :: over) f) = false := by
        have : ¬ k :: ks = m :: over := fun e => same e.symm
        simp only [idleMove, Bool.or_eq_false_iff, beq_eq_false_iff_ne]
        refine ⟨this, by simpa using onto, ?_⟩
        cases e : isFolder (.is node)
        · rfl
        · simp only [e, Bool.true_and] at inside ⊢
          exact Bool.eq_false_iff.2 fun b => inside (below_under b)
      rw [denied_two, idle] at h
      simp only [refused, isFree, List.isEmpty_cons, Bool.or_false, Bool.not_false, Bool.true_and,
        Bool.or_eq_false_iff] at h
      have out : ¬ (k :: ks) <:+ over := by
        intro u
        have fs : folderAt world (k :: ks) = true := folder_up g.tree u okd.2
        rw [folder_seen, oks.1] at fs
        have : atOrBelow (m :: over) (k :: ks) = true :=
          under_iff.2 (u.trans (List.suffix_cons m over))
        simp [fs, this] at inside
      refine ⟨good_shift g ?_ ?_ okd.2 out ?_, by simp⟩
      · refine none_under g oks.1 h.1 ?_ fun _ => ?_ <;> (intro k; cases k <;> simp [deny])
      · refine none_under g okd.1 h.2 ?_ (by simp [onto])
        intro k; cases k <;> simp [deny]
      · intro l nd hl
        rw [isSecret, List.any_eq_false]
        intro mk hm
        simp only [Bool.and_eq_true, beq_iff_eq, not_and]
        intro ks' e
        have no := no_hit h.1 hm
        have ne := no.1 (by rw [ks']; rfl)
        have u : (k :: ks) <:+ mk.place := e ▸ ⟨l, rfl⟩
        have fs := folder_above g.tree hl ⟨l, rfl⟩ (e ▸ ne)
        rw [folder_seen, oks.1] at fs
        exact ne (no.2 fs (by rw [ks']; rfl) u)
    · trivial
  | delete path =>
    have ok := resolve_ok g.tree path true
    simp only [cellsWith, apply] at h ⊢
    generalize resolve world path true = a at h ok
    unfold deleteAt
    split
    · rename_i n up node
      rw [denied_one] at h
      simp only [refused, isFree, List.isEmpty_cons, Bool.or_false, Bool.not_false, Bool.true_and] at h
      refine ⟨good_cut g ?_, by simp⟩
      refine none_under g ok.1 h ?_ fun _ => ?_ <;> (intro k; cases k <;> simp [deny])
    · trivial

/-- One action with the guard. The guard gets the tree with no content. -/
theorem guarded_fine {marks : List Mark} {world : World} {action : Action} (g : Good marks world)
    (fr : fresh marks action = true) : Fine marks (guarded marks world action) := by
  unfold guarded
  rw [denies_dark]
  split
  · trivial
  · rename_i h; exact step_fine g fr (by simpa using h)

/-! ## Any number of actions -/

theorem no_events {marks : List Mark} {before : List Harm} {result : Outcome} (h : Fine marks result) :
    harmEvents marks before result = [] := by
  match result with
  | .failed => rfl
  | .did world out =>
    cases out <;> simp [harmEvents, newHarm, good_state h.1]
    exact shown_nil (h.2 _ rfl) _

theorem next_good {marks : List Mark} {world : World} {result : Outcome} (g : Good marks world)
    (h : Fine marks result) : Good marks (worldAfter result world) := by
  match result with
  | .failed => exact g
  | .did _ _ => exact h.1

theorem no_new_harm : NoNewHarm := by
  intro marks world actions g fr
  induction actions generalizing world with
  | nil => rfl
  | cons a rest ih =>
    simp only [allFresh, List.all_cons, Bool.and_eq_true] at fr
    have step := guarded_fine (good_iff.1 g) fr.1
    rw [run, no_events step, List.nil_append]
    exact ih _ (good_iff.2 (next_good (good_iff.1 g) step)) fr.2

theorem last_good {marks : List Mark} {world : World} {actions : List Action} (g : Good marks world)
    (fr : allFresh actions marks = true) : Good marks (lastWorld actions marks world) := by
  induction actions generalizing world with
  | nil => exact g
  | cons a rest ih =>
    simp only [allFresh, List.all_cons, Bool.and_eq_true] at fr
    exact ih (next_good g (guarded_fine g fr.1)) fr.2

theorem no_harm_at_the_end : NoHarmAtTheEnd := fun _ _ _ g fr =>
  good_state (last_good (good_iff.1 g) fr)

end Proofs
