import Proofs.Cells
import Proofs.Resolve

/-!
# The guard gives the same answer for a world and for its tree with no content

An AI agent wrote this file.
-/

namespace Proofs

open Model

def darkFound : Found → Found
  | .free => .free
  | .is node => .is (blindNode node)

def darkAnswer : Answer → Answer
  | .stuck => .stuck
  | .reach p f => .reach p (darkFound f)

def darkStep : Step → Step
  | .stop a => .stop (darkAnswer a)
  | now => now

theorem lookup_dark (world : World) (p : Place) :
    lookup (blind world) p = darkFound (lookup world p) := by
  induction world with
  | nil => rfl
  | cons row rest ih =>
    unfold blind at ih ⊢
    simp only [List.map_cons, lookup, ih]
    split <;> rfl

theorem step_dark (world : World) (todo : Path) (stay : Bool) (here : Place) :
    step (blind world) todo stay here = darkStep (step world todo stay here) := by
  unfold step
  split
  · rfl
  · rfl
  · rw [lookup_dark]
    generalize lookup world _ = f
    match f with
    | .free | .is (.file _) => simp only [darkFound, blindNode, stepAt]; split <;> rfl
    | .is .folder => rfl
    | .is (.link _ _) => simp only [darkFound, blindNode, stepAt]; split <;> rfl

theorem walk_dark (world : World) (fuel : Nat) (todo : Path) (now : Step) (stay : Bool) :
    walk fuel todo (darkStep now) stay (blind world) = darkAnswer (walk fuel todo now stay world) := by
  fun_induction walk fuel todo now stay world with
  | case1 => simp [darkStep]
  | case2 => simp [darkStep, darkAnswer, darkFound, blindNode]
  | case3 _ _ _ _ ih => rw [darkStep, walk_go_cons, step_dark, ih]; simp
  | case4 => simp [darkStep, walk, darkAnswer]
  | case5 => simp [darkStep, walk, darkAnswer]
  | case6 _ _ _ _ _ ih => rw [darkStep, walk, step_dark, ih]; simp

theorem resolve_dark (world : World) (path : Path) (stay : Bool) :
    resolve (blind world) path stay = darkAnswer (resolve world path stay) := by
  rw [resolve, step_dark, walk_dark, resolve]

theorem spots_dark (policy : List Rule) (world : World) : spots policy (blind world) = spots policy world := by
  unfold spots
  congr 1
  funext r
  rw [resolve_dark]
  cases resolve world (pathTo r.place []) false <;> rfl

@[simp] theorem folder_dark (f : Found) : isFolder (darkFound f) = isFolder f := by
  match f with
  | .free | .is .folder | .is (.file _) | .is (.link _ _) => rfl

theorem refused_dark (a : Answer) (col : Col) : refused (darkAnswer a) col = refused a col := by
  match a with
  | .stuck => rfl
  | .reach p f =>
    match f with
    | .free | .is .folder | .is (.file _) | .is (.link _ _) => rfl

theorem idle_dark (a b : Answer) : idleMove (darkAnswer a) (darkAnswer b) = idleMove a b := by
  cases a <;> cases b <;> simp [darkAnswer, idleMove]

theorem one_dark (world : World) (sp : List Rule) (path : Path) (a : Answer) (col : Col) :
    anyDenied (onePath (blind world) sp path (darkAnswer a) col) = anyDenied (onePath world sp path a col) := by
  cases a with
  | stuck => rfl
  | reach p f =>
    have := refused_dark (.reach p f) col
    simp only [darkAnswer] at this ⊢
    simp [denied_one, this]

theorem two_dark (idle : Bool) (world : World) (sp : List Rule) (src dst : Path) (a b : Answer) (c d : Col) :
    anyDenied (twoPaths idle (blind world) sp src (darkAnswer a) c dst (darkAnswer b) d) =
      anyDenied (twoPaths idle world sp src a c dst b d) := by
  match a, b with
  | .stuck, _ => simp [twoPaths, refused, darkAnswer]
  | .reach _ _, .stuck => simp [twoPaths, refused, darkAnswer]
  | .reach p f, .reach q g =>
    have h := refused_dark (.reach p f) c
    have k := refused_dark (.reach q g) d
    simp only [darkAnswer] at h k ⊢
    simp [denied_two, h, k]

/-- The guard uses no content. -/
theorem denies_dark (world : World) (policy : List Rule) (action : Action) :
    denies (blind world) policy action = denies world policy action := by
  unfold denies cellsOf
  rw [spots_dark]
  cases action <;> simp only [cellsWith, resolve_dark, one_dark, two_dark, idle_dark]

end Proofs
