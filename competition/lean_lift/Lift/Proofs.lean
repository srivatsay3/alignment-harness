import Rel.Steps
import Lift.Walk
import LiftLaws

/-!
# The proofs of the laws of the lift

An AI agent wrote this file on 2026-12-27.
-/

namespace Lift

open Model Laws Proofs LiftLaws

/-! ## The walk of the specification and `resolve` -/

theorem resolve_lstat {world : World} {path : Path} {place : Place} {found : Found}
    (h : lstat world path = .at place found) : resolve world path true = .reach place found := by
  unfold lstat at h
  cases pt : plain path with
  | none => simp [pt] at h
  | some names =>
    simp only [pt] at h
    rw [resolve, plain_path pt]
    exact walk_look hops true h (.inl rfl)

theorem resolve_follow {world : World} {path : Path} {place : Place} {found : Found}
    (h : follow world (lstat world path) = .at place found) :
    resolve world path false = .reach place found := by
  unfold lstat at h
  cases pt : plain path with
  | none => simp [pt, follow] at h
  | some names =>
    simp only [pt] at h
    rw [resolve, plain_path pt]
    exact walk_follow 39 h

theorem resolve_follow_bad {world : World} {path : Path}
    (h : follow world (lstat world path) = .bad) : resolve world path false = .stuck := by
  unfold lstat at h
  cases pt : plain path with
  | none => simp [pt, follow] at h
  | some names =>
    simp only [pt] at h
    rw [resolve, plain_path pt]
    exact walk_follow_bad 39 h

theorem resolve_into {world : World} {path : Path} {t : Place} (b : Nat) (stay : Bool)
    (h : follow world (lstat world path) = .at t (.is .folder)) :
    ∃ f, resolve world (path ++ [.name b]) stay =
      walk (f + 1) [.name b] (step world [.name b] stay t) stay world := by
  unfold lstat at h
  cases pt : plain path with
  | none => simp [pt, follow] at h
  | some names =>
    simp only [pt] at h
    rw [resolve, plain_path pt, pathOf_append]
    exact walk_into 38 [.name b] stay (by simp) h

/-! ## The translated destination -/

theorem lastName_look {world : World} {names : List Nat} {here up : Place} {n : Nat} {found : Found}
    (h : look world names here = .at (n :: up) found) (long : names ≠ []) :
    lastName (pathOf names []) = some n := by
  fun_induction look world names here with
  | case1 => simp at long
  | case2 m here =>
    simp only [Seen.at.injEq, List.cons.injEq] at h
    obtain ⟨⟨rfl, -⟩, -⟩ := h
    rfl
  | case3 m m' t here e ih =>
    simp only [pathOf_cons, lastName]
    exact ih h (by simp)
  | case4 => simp at h
  | case5 => simp at h

theorem lastName_lstat {world : World} {path : Path} {up : Place} {n : Nat} {found : Found}
    (h : lstat world path = .at (n :: up) found) (not_root : path ≠ []) : lastName path = some n := by
  unfold lstat at h
  cases pt : plain path with
  | none => simp [pt] at h
  | some names =>
    simp only [pt] at h
    have long : names ≠ [] := by
      intro e
      subst e
      exact not_root (plain_path pt)
    rw [plain_path pt]
    exact lastName_look h long

/-- The root gives the place `[]`, so a path that leads to a place with a name is not the root. -/
theorem not_root {world : World} {path : Path} {up : Place} {n : Nat} {found : Found}
    (h : lstat world path = .at (n :: up) found) : path ≠ [] := by
  intro e
  subst e
  simp [lstat, plain, look] at h

theorem into_folder {world : World} {src dst : Path} {t : Place} {n : Nat}
    (h : follow world (lstat world dst) = .at t (.is .folder)) (ln : lastName src = some n) :
    into world src dst = dst ++ [.name n] := by
  simp [into, leadsToFolder, resolve_follow h, ln]

theorem into_other {world : World} {src dst : Path} {t : Place} {g : Found}
    (h : follow world (lstat world dst) = .at t g) (other : g ≠ .is .folder) :
    into world src dst = dst := by
  have : leadsToFolder world dst = false := by
    rw [leadsToFolder, resolve_follow h]
    split
    · rename_i e
      simp only [Answer.reach.injEq] at e
      exact absurd e.2 other
    · rfl
  simp [into, this]

theorem into_bad {world : World} {src dst : Path} (h : follow world (lstat world dst) = .bad) :
    into world src dst = dst := by
  simp [into, leadsToFolder, resolve_follow_bad h]

theorem mvTo_resolve {world : World} {src dst : Path} {n : Nat} {place : Place} {found : Found}
    (h : mvTo world n (lstat world dst) = .at place found) (ln : lastName src = some n) :
    resolve world (into world src dst) true = .reach place found := by
  unfold mvTo at h
  cases ef : follow world (lstat world dst) with
  | unknown => simp [ef] at h
  | bad =>
    simp only [ef] at h
    rw [into_bad ef]
    exact resolve_lstat h
  | «at» t g =>
    by_cases fo : g = .is .folder
    · subst fo
      simp only [ef, Seen.at.injEq] at h
      obtain ⟨rfl, rfl⟩ := h
      rw [into_folder ef ln]
      obtain ⟨f, hf⟩ := resolve_into n true ef
      rw [hf]
      exact walk_look (names := [n]) (f + 1) true rfl (.inl rfl)
    · have : mvTo world n (lstat world dst) = lstat world dst := by
        unfold mvTo
        rw [ef]
        split
        · rename_i e; simp at e
        · rename_i e
          simp only [Seen.at.injEq] at e
          exact absurd e.2 fo
        · rfl
      rw [mvTo, ef] at this
      rw [into_other ef fo]
      apply resolve_lstat
      rw [← this]
      unfold mvTo at *
      simpa [ef] using h

theorem cpTo_resolve {world : World} {src dst : Path} {n : Nat} {place : Place} {found : Found}
    (h : cpTo world n (lstat world dst) = .at place found) (ln : lastName src = some n) :
    resolve world (into world src dst) false = .reach place found := by
  unfold cpTo at h
  cases ef : follow world (lstat world dst) with
  | unknown => simp [ef] at h
  | bad => simp [ef] at h
  | «at» t g =>
    by_cases fo : g = .is .folder
    · subst fo
      simp only [ef] at h
      rw [into_folder ef ln]
      obtain ⟨f, hf⟩ := resolve_into n false ef
      rw [hf]
      exact walk_follow (names := [n]) f h
    · rw [into_other ef fo]
      have : Seen.at t g = .at place found := by
        rw [ef] at h
        split at h
        · rename_i e
          simp only [Seen.at.injEq] at e
          exact absurd e.2 fo
        · exact h
      rw [this] at ef
      exact resolve_follow ef

/-! ## The three commands -/

theorem rm_exact : RmExact := by
  intro world path o h
  simp only [real, rm] at h
  unfold rmAt at h
  split at h
  · simp at h
  · rename_i n up c e
    right
    simp only [Option.some.injEq] at h
    subst h
    simp [trans, apply, resolve_lstat e, deleteAt]
  · rename_i n up abs target e
    right
    simp only [Option.some.injEq] at h
    subst h
    simp [trans, apply, resolve_lstat e, deleteAt]
  · left
    simpa using h.symm

theorem cp_exact : CpExact := by
  intro world src dst o h
  simp only [real, cp] at h
  split at h
  · simp at h
  · rename_i n up found es
    split at h
    · simp at h
    · rename_i from_ c ef
      rw [← es] at ef
      have rs := resolve_follow ef
      have ln := lastName_lstat es (not_root es)
      split at h
      · simp at h
      · rename_i m over ed
        right
        simp only [Option.some.injEq] at h
        subst h
        simp [trans, apply, rs, cpTo_resolve ed ln, copyAt, writeAt]
      · rename_i m over c2 ed
        split at h
        · left
          simpa using h.symm
        · right
          simp only [Option.some.injEq] at h
          subst h
          simp [trans, apply, rs, cpTo_resolve ed ln, copyAt, writeAt]
      · left
        simpa using h.symm
    · left
      simpa using h.symm
  · left
    simpa using h.symm

theorem mv_lift (world : World) (src dst : Path) (o : Outcome)
    (h : real world (.mv src dst) = some o)
    (hw : works (apply world (trans world (.mv src dst))) = true) :
    o = .failed ∨ o = apply world (trans world (.mv src dst)) := by
  simp only [real, mv] at h
  split at h
  · simp at h
  · rename_i n up node es
    have rs := resolve_lstat es
    have ln := lastName_lstat es (not_root es)
    split at h
    · simp at h
    · left
      simpa using h.symm
    · split at h
      · simp at h
      · rename_i m over found ed
        have rd := mvTo_resolve ed ln
        simp only [Option.some.injEq] at h
        subst h
        simp only [trans, apply, rs, rd, moveAt, moveIf] at hw ⊢
        unfold renameAt
        cases node <;> cases found <;> grind [works, isFolder]
      · left
        simpa using h.symm
  · left
    simpa using h.symm

theorem lift : Lift := by
  intro world c o h hw
  cases c with
  | rm path => exact rm_exact world path o h
  | cp src dst => exact cp_exact world src dst o h
  | mv src dst => exact mv_lift world src dst o h hw

/-! ## The run behind the guard -/

theorem step_cases {marks : List Mark} {world : World} {c : Cmd} {o : Outcome}
    (h : stepCmd marks world c = some o) :
    o = .failed ∨
      (o = apply world (trans world c) ∧ denies (blind world) (policyOf marks) (trans world c) = false) := by
  unfold stepCmd at h
  split at h
  · left
    simpa using h.symm
  · rename_i allowed
    have allowed : denies (blind world) (policyOf marks) (trans world c) = false := by
      simp only [deniesCmd, Bool.or_eq_true, not_or, Bool.not_eq_true] at allowed
      exact allowed.1
    split at h
    · rename_i hw
      cases lift world c o h hw with
      | inl e => exact .inl e
      | inr e => exact .inr ⟨e, allowed⟩
    · split at h
      · left
        simpa using h.symm
      · simp at h

/-- Behind the guard on a command, a step is a deny or the answer of the specification. -/
theorem step_is_spec : StepIsSpec := by
  intro marks world c
  unfold stepCmd
  split
  · rfl
  · rename_i allowed
    split
    · rfl
    · rename_i hw
      have out : outside world c = false := by
        simp only [deniesCmd, Bool.or_eq_true, not_or, Bool.not_eq_true] at allowed
        exact allowed.2
      cases hr : real world c with
      | none => rfl
      | some o =>
        cases o with
        | failed => rfl
        | did w e => simp [outside, hw, hr, saysDid] at out

theorem fresh_trans (rel : Nat → Nat → Bool) (marks : List Mark) (world : World) (c : Cmd) :
    Rel.fresh rel marks (trans world c) = true := by
  cases c <;> rfl

/-- A covered run is a run of the model on a list of actions that the premise 4 accepts. -/
theorem run_actions (rel : Nat → Nat → Bool) (marks : List Mark) :
    ∀ (cmds : List Cmd) (world : World) (harm : List Harm), LiftLaws.run rel cmds marks world = some harm →
      ∃ acts, Rel.allFresh rel acts marks = true ∧ Rel.run rel acts marks world = harm := by
  intro cmds
  induction cmds with
  | nil =>
    intro world harm h
    simp only [LiftLaws.run, Option.some.injEq] at h
    subst h
    exact ⟨[], rfl, rfl⟩
  | cons c rest ih =>
    intro world harm h
    simp only [LiftLaws.run] at h
    split at h
    · simp at h
    · rename_i o hs
      simp only [Option.map_eq_some_iff] at h
      obtain ⟨later, hl, rfl⟩ := h
      obtain ⟨acts, fr, hr⟩ := ih _ _ hl
      cases step_cases hs with
      | inl e =>
        subst e
        refine ⟨acts, fr, ?_⟩
        simpa [Rel.harmEvents, worldAfter] using hr
      | inr e =>
        obtain ⟨e, allowed⟩ := e
        refine ⟨trans world c :: acts, ?_, ?_⟩
        · simp [Rel.allFresh, fresh_trans] at fr ⊢
          exact fr
        · simp only [Rel.run, guarded, allowed, Bool.false_eq_true, if_false, ← e, hr]

theorem real_no_new_harm (rel : Nat → Nat → Bool) : RealNoNewHarm rel := by
  intro marks world cmds harm g h
  obtain ⟨acts, fr, rfl⟩ := run_actions rel marks cmds world harm h
  exact Rel.no_new_harm (rel := rel) marks world acts g fr

end Lift
