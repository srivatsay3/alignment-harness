import Proofs.Resolve
import Lift.Trans

/-!
# The walk of the specification and the walk of the model

An AI agent wrote this file on 2026-12-27. Where the walk of `Lift/Real.lean` gives a place, the walk
of the model gives the same place.
-/

namespace Lift

open Model Laws Proofs

theorem plain_path {path : Path} {names : List Nat} (h : plain path = some names) :
    path = pathOf names [] := by
  induction path generalizing names with
  | nil => simp [plain] at h; subst h; rfl
  | cons p t ih =>
    cases p with
    | up => simp [plain] at h
    | name n =>
      simp only [plain, Option.map_eq_some_iff] at h
      obtain ⟨rest, hr, rfl⟩ := h
      rw [ih hr]; rfl

@[simp] theorem pathOf_nil (rest : Path) : pathOf [] rest = rest := rfl

@[simp] theorem pathOf_cons (n : Nat) (t : List Nat) (rest : Path) :
    pathOf (n :: t) rest = .name n :: pathOf t rest := rfl

theorem pathOf_append (names : List Nat) (rest : Path) : pathOf names [] ++ rest = pathOf names rest := by
  simp [pathOf]

theorem walk_jump_cons (fuel : Nat) (h : Part) (t : Path) (here : Place) (target : Path) (stay : Bool)
    (world : World) :
    walk (fuel + 1) (h :: t) (.jump here target) stay world =
      walk fuel (target ++ t) (step world (target ++ t) stay here) stay world := by
  rw [walk]

/-- The walk of the specification never gives a link, a file or a free name at the root. -/
theorem look_root {world : World} {names : List Nat} {here : Place} {found : Found}
    (h : look world names here = .at [] found) : found = .is .folder := by
  fun_induction look world names here <;> simp_all

/-- The answer of `look` is the answer of the model, if the last part is not a link that the model follows. -/
theorem walk_look {world : World} {names : List Nat} {here place : Place} {found : Found}
    (fuel : Nat) (stay : Bool) (h : look world names here = .at place found)
    (k : stay = true ∨ isLink found = false) :
    walk fuel (pathOf names []) (step world (pathOf names []) stay here) stay world = .reach place found := by
  fun_induction look world names here with
  | case1 here =>
    simp only [Seen.at.injEq] at h
    obtain ⟨rfl, rfl⟩ := h
    simp [step]
  | case2 n here =>
    simp only [Seen.at.injEq] at h
    obtain ⟨rfl, rfl⟩ := h
    simp only [pathOf_cons, pathOf_nil, step, List.isEmpty_nil]
    cases e : lookup world (n :: here) with
    | free => simp [stepAt]
    | is node =>
      cases node with
      | folder => simp [stepAt, step]
      | file c => simp [stepAt]
      | link abs target =>
        rw [e] at k
        simp [isLink] at k
        simp [stepAt, k]
  | case3 n m t here e ih =>
    rw [pathOf_cons, one_folder fuel _ stay e]
    exact ih h
  | case4 => simp at h
  | case5 => simp at h

/-- An error of `look` is `stuck` in the model. -/
theorem walk_bad {world : World} {names : List Nat} {here : Place} (fuel : Nat) (stay : Bool)
    (h : look world names here = .bad) :
    walk fuel (pathOf names []) (step world (pathOf names []) stay here) stay world = .stuck := by
  fun_induction look world names here with
  | case1 => simp at h
  | case2 => simp at h
  | case3 n m t here e ih =>
    rw [pathOf_cons, one_folder fuel _ stay e]
    exact ih h
  | case4 => simp at h
  | case5 n m t here no_folder no_link =>
    simp only [pathOf_cons, step, List.isEmpty_cons]
    cases e : lookup world (n :: here) with
    | free => simp [stepAt]
    | is node =>
      cases node with
      | folder => exact absurd e no_folder
      | file c => simp [stepAt]
      | link abs target => exact absurd e (no_link abs target)

/-- Real folders on the whole way: the model goes on from the place of `look`. -/
theorem walk_folder {world : World} {names : List Nat} {here t : Place} (fuel : Nat) (rest : Path)
    (stay : Bool) (h : look world names here = .at t (.is .folder)) :
    walk fuel (pathOf names rest) (step world (pathOf names rest) stay here) stay world =
      walk fuel rest (step world rest stay t) stay world := by
  fun_induction look world names here with
  | case1 here =>
    simp only [Seen.at.injEq] at h
    obtain ⟨rfl, -⟩ := h
    rfl
  | case2 n here =>
    simp only [Seen.at.injEq] at h
    obtain ⟨rfl, e⟩ := h
    rw [pathOf_cons, one_folder fuel _ stay e]
    rfl
  | case3 n m t here e ih =>
    rw [pathOf_cons, one_folder fuel _ stay e]
    exact ih h
  | case4 => simp at h
  | case5 => simp at h

/-- A link in the last part of `names`: the model jumps to its target, if more parts follow or if the
model follows a last link. -/
theorem walk_jump {world : World} {names : List Nat} {here up : Place} {n : Nat} {abs : Bool}
    {target : Path} (fuel : Nat) (rest : Path) (stay : Bool)
    (h : look world names here = .at (n :: up) (.is (.link abs target)))
    (k : rest ≠ [] ∨ stay = false) :
    walk (fuel + 1) (pathOf names rest) (step world (pathOf names rest) stay here) stay world =
      walk fuel (target ++ rest) (step world (target ++ rest) stay (baseOf abs up)) stay world := by
  fun_induction look world names here with
  | case1 => simp at h
  | case2 m here =>
    simp only [Seen.at.injEq, List.cons.injEq] at h
    obtain ⟨⟨rfl, rfl⟩, e⟩ := h
    have j : (rest.isEmpty && stay) = false := by
      cases k with
      | inl k => cases rest <;> simp_all
      | inr k => simp [k]
    simp only [pathOf_cons, pathOf_nil]
    rw [step, e, stepAt, j]
    exact walk_jump_cons ..
  | case3 m m' t here e ih =>
    rw [pathOf_cons, one_folder (fuel + 1) _ stay e]
    exact ih h
  | case4 => simp at h
  | case5 => simp at h

/-- The answer of `follow` is the answer of the model when it follows a last link. -/
theorem walk_follow {world : World} {names : List Nat} {here place : Place} {found : Found}
    (fuel : Nat) (h : follow world (look world names here) = .at place found) :
    walk (fuel + 1) (pathOf names []) (step world (pathOf names []) false here) false world =
      .reach place found := by
  cases e : look world names here with
  | unknown => simp [e, follow] at h
  | bad => simp [e, follow] at h
  | «at» p f =>
    rw [e] at h
    match p, f, e, h with
    | n :: up, .is (.link abs target), e, h =>
      simp only [follow] at h
      cases pt : plain target with
      | none => simp [pt] at h
      | some tn =>
        simp only [pt] at h
        rw [walk_jump fuel [] false e (.inr rfl), List.append_nil, plain_path pt]
        cases el : look world tn (baseOf abs up) with
        | unknown => simp [el] at h
        | bad => simp [el] at h
        | «at» q g =>
          cases g with
          | free =>
            simp only [el, Seen.at.injEq] at h
            obtain ⟨rfl, rfl⟩ := h
            exact walk_look fuel false el (.inr rfl)
          | is node =>
            cases node with
            | link a2 t2 => simp [el] at h
            | folder =>
              simp only [el, Seen.at.injEq] at h
              obtain ⟨rfl, rfl⟩ := h
              exact walk_look fuel false el (.inr rfl)
            | file c =>
              simp only [el, Seen.at.injEq] at h
              obtain ⟨rfl, rfl⟩ := h
              exact walk_look fuel false el (.inr rfl)
    | [], .is (.link abs target), e, _ => exact absurd (look_root e) (by simp)
    | p, .free, e, h =>
      simp only [follow, Seen.at.injEq] at h
      obtain ⟨rfl, rfl⟩ := h
      exact walk_look (fuel + 1) false e (.inr rfl)
    | p, .is .folder, e, h =>
      simp only [follow, Seen.at.injEq] at h
      obtain ⟨rfl, rfl⟩ := h
      exact walk_look (fuel + 1) false e (.inr rfl)
    | p, .is (.file c), e, h =>
      simp only [follow, Seen.at.injEq] at h
      obtain ⟨rfl, rfl⟩ := h
      exact walk_look (fuel + 1) false e (.inr rfl)

/-- An error of `follow` is `stuck` in the model. -/
theorem walk_follow_bad {world : World} {names : List Nat} {here : Place} (fuel : Nat)
    (h : follow world (look world names here) = .bad) :
    walk (fuel + 1) (pathOf names []) (step world (pathOf names []) false here) false world = .stuck := by
  cases e : look world names here with
  | unknown => simp [e, follow] at h
  | bad => exact walk_bad (fuel + 1) false e
  | «at» p f =>
    rw [e] at h
    match p, f, e, h with
    | n :: up, .is (.link abs target), e, h =>
      simp only [follow] at h
      cases pt : plain target with
      | none => simp [pt] at h
      | some tn =>
        simp only [pt] at h
        rw [walk_jump fuel [] false e (.inr rfl), List.append_nil, plain_path pt]
        cases el : look world tn (baseOf abs up) with
        | unknown => simp [el] at h
        | bad => exact walk_bad fuel false el
        | «at» q g =>
          cases g with
          | free => simp [el] at h
          | is node => cases node <;> simp [el] at h
    | [], .is (.link abs target), e, _ => exact absurd (look_root e) (by simp)
    | p, .free, e, h => simp [follow] at h
    | p, .is .folder, e, h => simp [follow] at h
    | p, .is (.file c), e, h => simp [follow] at h

/-- The destination is a folder, or a link to a folder: the model goes on from that folder. -/
theorem walk_into {world : World} {names : List Nat} {here t : Place} (fuel : Nat) (rest : Path)
    (stay : Bool) (nonempty : rest ≠ [])
    (h : follow world (look world names here) = .at t (.is .folder)) :
    ∃ f, walk (fuel + 2) (pathOf names rest) (step world (pathOf names rest) stay here) stay world =
      walk (f + 1) rest (step world rest stay t) stay world := by
  cases e : look world names here with
  | unknown => simp [e, follow] at h
  | bad => simp [e, follow] at h
  | «at» p f =>
    rw [e] at h
    match p, f, e, h with
    | n :: up, .is (.link abs target), e, h =>
      simp only [follow] at h
      cases pt : plain target with
      | none => simp [pt] at h
      | some tn =>
        simp only [pt] at h
        refine ⟨fuel, ?_⟩
        rw [walk_jump (fuel + 1) rest stay e (.inl nonempty), plain_path pt, pathOf_append]
        cases el : look world tn (baseOf abs up) with
        | unknown => simp [el] at h
        | bad => simp [el] at h
        | «at» q g =>
          cases g with
          | free => simp [el] at h
          | is node =>
            cases node with
            | link a2 t2 => simp [el] at h
            | file c => simp [el] at h
            | folder =>
              simp only [el, Seen.at.injEq] at h
              obtain ⟨rfl, -⟩ := h
              exact walk_folder (fuel + 1) rest stay el
    | [], .is (.link abs target), e, _ => exact absurd (look_root e) (by simp)
    | p, .free, e, h => simp [follow] at h
    | p, .is (.file c), e, h => simp [follow] at h
    | p, .is .folder, e, h =>
      simp only [follow, Seen.at.injEq] at h
      obtain ⟨rfl, -⟩ := h
      exact ⟨fuel + 1, walk_folder (fuel + 2) rest stay e⟩

end Lift
