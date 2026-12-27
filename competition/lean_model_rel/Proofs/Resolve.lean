import Laws

/-!
# The proofs of the three laws about `resolve`

An AI agent wrote this file.
-/

namespace Proofs

open Model Laws

@[simp] theorem walk_stop (fuel todo r stay world) :
    walk fuel todo (.stop r) stay world = r := by rw [walk]

@[simp] theorem walk_go_nil (fuel here stay world) :
    walk fuel [] (.go here) stay world = .reach here (.is .folder) := by rw [walk]

@[simp] theorem walk_go_cons (fuel h t here stay world) :
    walk fuel (h :: t) (.go here) stay world = walk fuel t (step world t stay here) stay world := by
  rw [walk]

/-- One real folder: the walk goes into it and uses no link. -/
theorem one_folder {world : World} {n : Nat} {here : Place} (fuel : Nat) (todo : Path) (stay : Bool)
    (e : lookup world (n :: here) = .is .folder) :
    walk fuel (.name n :: todo) (step world (.name n :: todo) stay here) stay world =
      walk fuel todo (step world todo stay (n :: here)) stay world := by
  simp [step, e, stepAt]

theorem through_folders : ThroughFolders := by
  intro names fuel rest stay world
  induction names with
  | nil => intro here _; rfl
  | cons n t ih =>
    intro here h
    exact (one_folder fuel _ stay h.1).trans (ih (n :: here) h.2)

theorem own_place : OwnPlace := by
  intro names last found stay world h e k
  rw [resolve, through_folders names hops _ stay world [] h, step, e]
  match found with
  | .free | .is .folder | .is (.file _) => simp [stepAt, step]
  | .is (.link _ _) => simp [isLink] at k

/-- A step that does not stay at a link does not stop at a link. -/
theorem step_no_link (world : World) (todo : Path) (here : Place) {r : Answer}
    (e : step world todo false here = .stop r) : leadsToLink r = false := by
  unfold step stepAt at e
  grind [leadsToLink, isLink]

theorem walk_no_link (fuel : Nat) (todo : Path) (now : Step) (world : World)
    (h : ∀ r, now = .stop r → leadsToLink r = false) :
    leadsToLink (walk fuel todo now false world) = false := by
  fun_induction walk fuel todo now false world <;>
    grind [leadsToLink, isLink, step_no_link]

theorem never_a_link : NeverALink := fun world path =>
  walk_no_link _ _ _ _ fun _ => step_no_link world path []

end Proofs
