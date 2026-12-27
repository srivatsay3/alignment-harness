import Proofs.Places
import Proofs.Resolve

/-!
# What `resolve` gives in a tree

An AI agent wrote this file.
-/

namespace Proofs

open Model Laws

abbrev Tree (world : World) : Prop := isTree world world = true

theorem tree_row {world : World} (t : Tree world) {row : Row} (h : row ∈ world) :
    folderAt world row.place.tail = true := List.all_eq_true.1 t row h

theorem folder_tail {world : World} (t : Tree world) {p : Place} (h : folderAt world p = true) :
    folderAt world p.tail = true := by
  cases p with
  | nil => rfl
  | cons n up =>
    simp only [folderAt] at h
    cases e : lookup world (n :: up) with
    | free => simp [e, isFolder] at h
    | is node => exact tree_row t (lookup_mem e)

/-- Each place above a folder is a folder. -/
theorem folder_up {world : World} (t : Tree world) {p top : Place} (u : top <:+ p)
    (h : folderAt world p = true) : folderAt world top = true := by
  induction p with
  | nil => simp at u; subst u; rfl
  | cons n up ih =>
    rcases List.suffix_cons_iff.1 u with rfl | u
    · exact h
    · exact ih u (folder_tail t h)

/-- What is at a place. The root is a folder. -/
def seen (world : World) : Place → Found
  | [] => .is .folder
  | n :: up => lookup world (n :: up)

theorem folder_seen (world : World) (p : Place) : folderAt world p = isFolder (seen world p) := by
  cases p <;> rfl

theorem isFolder_iff {f : Found} : isFolder f = true ↔ f = .is .folder := by
  unfold isFolder; split <;> simp_all

def AnswerOk (world : World) : Answer → Prop
  | .stuck => True
  | .reach p f => seen world p = f ∧ folderAt world p.tail = true

def StepOk (world : World) : Step → Prop
  | .stop a => AnswerOk world a
  | .go here => folderAt world here = true
  | .jump here _ => folderAt world here = true

theorem here_ok {world : World} (t : Tree world) {here : Place} (h : folderAt world here = true) :
    AnswerOk world (.reach here (.is .folder)) :=
  ⟨isFolder_iff.1 (folder_seen world here ▸ h), folder_tail t h⟩

theorem step_ok {world : World} (t : Tree world) (todo : Path) (stay : Bool) {here : Place}
    (h : folderAt world here = true) : StepOk world (step world todo stay here) := by
  unfold step
  split
  · exact here_ok t h
  · exact folder_tail t h
  · rename_i n rest
    generalize e : lookup world (n :: here) = f
    unfold stepAt
    split
    · split <;> simp [StepOk, AnswerOk, seen, e, h]
    · simp [StepOk, folderAt, e, isFolder]
    · split <;> simp [StepOk, AnswerOk, seen, e, h]
    · split
      · simp [StepOk, AnswerOk, seen, e, h]
      · rename_i abs _ _; cases abs
        · exact h
        · rfl

theorem walk_ok {world : World} (t : Tree world) (fuel : Nat) (todo : Path) (now : Step) (stay : Bool)
    (h : StepOk world now) : AnswerOk world (walk fuel todo now stay world) := by
  fun_induction walk fuel todo now stay world with
  | case1 => exact h
  | case2 => exact here_ok t h
  | case3 _ _ _ _ ih => exact ih (step_ok t _ _ h)
  | case4 => trivial
  | case5 => trivial
  | case6 _ _ _ _ _ ih => exact ih (step_ok t _ _ h)

theorem resolve_ok {world : World} (t : Tree world) (path : Path) (stay : Bool) :
    AnswerOk world (resolve world path stay) :=
  walk_ok t _ _ _ _ (step_ok t _ _ rfl)

/-- The path text of a folder leads to that folder. -/
theorem real_path {world : World} (t : Tree world) (fuel : Nat) (stay : Bool) {p : Place} (rest : Path)
    (h : folderAt world p = true) :
    walk fuel (pathTo p rest) (step world (pathTo p rest) stay []) stay world =
      walk fuel rest (step world rest stay p) stay world := by
  induction p generalizing rest with
  | nil => rfl
  | cons n up ih =>
    rw [pathTo, ih _ (folder_tail t h)]
    exact one_folder fuel rest stay (isFolder_iff.1 h)

theorem kept_file {world : World} {p : Place} {start : Option Nat} (h : keptAt world p start = true) :
    ∃ n up c, p = n :: up ∧ lookup world p = .is (.file c) ∧ start = some c := by
  cases p with
  | nil => simp [keptAt] at h
  | cons n up =>
    simp only [keptAt] at h
    unfold contentOf at h
    split at h
    · rename_i c e
      cases start <;> simp [kept] at h
      subst h
      simp only [Answer.reach.injEq] at e
      exact ⟨n, up, _, rfl, e.2, rfl⟩
    · simp [kept] at h

/-- A marked path that is a file, with no link in it, still has its content for the harm check. -/
theorem file_kept {world : World} (t : Tree world) {p : Place} {start : Option Nat}
    (h : keptAt world p start = true) : kept (fileAt world p) start = true := by
  obtain ⟨n, up, c, rfl, e, rfl⟩ := kept_file h
  have f : folderAt world up = true := tree_row t (lookup_mem e)
  rw [fileAt, resolve, pathTo, real_path t _ _ _ f]
  simp [step, e, stepAt, contentOf, kept]

end Proofs
