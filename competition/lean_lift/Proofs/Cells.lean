import Laws

/-!
# The cells that the guard denies, and the proof of `allows_the_rest`

An AI agent wrote this file.
-/

namespace Proofs

open Model Laws

/-- The marks at a place, and below a folder, that this column denies. -/
def hits (spots : List Rule) (place : Place) (folder : Bool) (col : Col) : Bool :=
  spots.any fun r => (deny (.marked r.kind) col && r.place == place) ||
    (folder && deny (.above r.kind) col && below r.place place)

theorem deny_usable (l : Line) (col : Col) (h : deny l col = true) : usable l col = true := by
  unfold deny at h
  split at h <;> first | rfl | contradiction

theorem denied_cells (lines : List Line) (col : Col) :
    anyDenied (cellsFor lines col) = lines.any (deny · col) := by
  rw [Bool.eq_iff_iff]
  simp only [anyDenied, cellsFor, List.any_map, List.any_filter, List.any_eq_true]
  grind [deny_usable]

theorem deny_other (found : Found) (a b : Bool) (col : Col) :
    deny (otherLine found a b) col = false := by
  unfold otherLine placeLine
  cases a <;> cases b <;> (split <;> rfl)

theorem any_kinds (rules : List Rule) (f : Kind → Bool) (g : Rule → Bool) :
    (rules.any fun r => f r.kind && g r) =
      ((f .secret && rules.any fun r => r.kind == .secret && g r) ||
       (f .prot && rules.any fun r => r.kind == .prot && g r) ||
       (f .control && rules.any fun r => r.kind == .control && g r)) := by
  induction rules with
  | nil => simp
  | cons r rest ih =>
    simp only [List.any_cons, ih]
    cases r.kind <;> cases f .secret <;> cases f .prot <;> cases f .control <;> cases g r <;> simp <;> rfl

theorem any_addIf (b : Bool) (x : α) (rest : List α) (q : α → Bool) :
    (addIf b x rest).any q = ((q x && b) || rest.any q) := by
  cases b <;> simp [addIf]

/-- The lines of a place that this column denies are the marks that it hits. -/
theorem denied_lines (world : World) (spots : List Rule) (path : Path) (p : Place) (f : Found) (col : Col) :
    (linesOf world spots path (.reach p f)).any (deny · col) = hits spots p (isFolder f) col := by
  have split_hits : hits spots p (isFolder f) col =
      ((spots.any fun r => deny (.marked r.kind) col && r.place == p) ||
        (spots.any fun r => (isFolder f && deny (.above r.kind) col) && below r.place p)) := by
    unfold hits
    induction spots with
    | nil => rfl
    | cons r rest ih => simp only [List.any_cons, ih]; grind
  rw [split_hits, any_kinds spots (fun k => deny (.marked k) col) (fun r => r.place == p),
    any_kinds spots (fun k => isFolder f && deny (.above k) col) (fun r => below r.place p)]
  have other := deny_other f (leadsToMark (resolve world path false) spots) (atOrBelow p sandbox) col
  have or_lines : ∀ lines other, deny other col = false →
      (linesOr lines other).any (deny · col) = lines.any (deny · col) := by
    intro lines other h; cases lines <;> simp [linesOr, h]
  rw [linesOf, or_lines _ _ other]
  cases isFolder f <;> simp [markedLines, aboveLines, any_addIf, isMarked, isAbove, Bool.or_assoc]

theorem anyDenied_append (xs ys : List Cell) :
    anyDenied (xs ++ ys) = (anyDenied xs || anyDenied ys) := by
  simp [anyDenied]

/-- The guard denies an action with one path: the world accepts the path, and it hits a mark. -/
theorem denied_one (world : World) (spots : List Rule) (path : Path) (p : Place) (f : Found) (col : Col) :
    anyDenied (onePath world spots path (.reach p f) col) =
      (!refused (.reach p f) col && hits spots p (isFolder f) col) := by
  cases h : refused (.reach p f) col
  · simp [onePath, h, denied_cells, denied_lines]
  · simp [onePath, h, anyDenied]

theorem denied_two (idle : Bool) (world : World) (spots : List Rule) (src dst : Path) (p q : Place)
    (f g : Found) (c d : Col) :
    anyDenied (twoPaths idle world spots src (.reach p f) c dst (.reach q g) d) =
      (!(idle || (refused (.reach p f) c || refused (.reach q g) d)) &&
        (hits spots p (isFolder f) c || hits spots q (isFolder g) d)) := by
  cases h : (idle || (refused (.reach p f) c || refused (.reach q g) d))
  · simp only [twoPaths, h, Bool.false_eq_true, if_false, anyDenied_append, denied_cells, denied_lines]
    simp
  · simp only [twoPaths, h, if_true]
    simp [anyDenied]

/-! ## The marks of the guard and the marks of `Model/Useful.lean` -/

theorem below_under {p top : Place} (h : below p top = true) : atOrBelow p top = true := by
  cases p <;> simp_all [below, atOrBelow]

theorem same_under (p : Place) : atOrBelow p p = true := by
  cases p <;> simp [atOrBelow]

/-- Each mark of the guard is a policy path, or the place that one leads to. -/
theorem mem_spots {policy : List Rule} {world : World} {s : Rule} (h : s ∈ spots policy world) :
    ∃ r ∈ policy, s.kind = r.kind ∧ (s.place = r.place ∨
      ∃ f, resolve world (pathTo r.place []) false = .reach s.place f) := by
  simp only [spots, List.mem_flatMap, List.mem_cons] at h
  obtain ⟨r, hr, rfl | h⟩ := h
  · exact ⟨s, hr, rfl, .inl rfl⟩
  · unfold spotIf at h
    split at h <;> simp_all
    exact ⟨r, hr, rfl, .inr ⟨_, by assumption⟩⟩

theorem there_of_spot {policy : List Rule} {world : World} {s : Rule} (h : s ∈ spots policy world) :
    isThere policy world s.kind s.place = true := by
  obtain ⟨r, hr, k, e | ⟨f, e⟩⟩ := mem_spots h <;>
    exact List.any_eq_true.2 ⟨r, hr, by simp [k, e, leadsTo]⟩

theorem under_of_spot {policy : List Rule} {world : World} {s : Rule} {top : Place}
    (h : s ∈ spots policy world) (u : atOrBelow s.place top = true) :
    isUnder policy world s.kind top = true := by
  obtain ⟨r, hr, k, e | ⟨f, e⟩⟩ := mem_spots h <;>
    exact List.any_eq_true.2 ⟨r, hr, by simp_all [leadsUnder]⟩

/-- A path that the guard denies touches a mark. -/
theorem hit_touches {policy : List Rule} {world : World} {p : Place} {folder : Bool} {col : Col}
    (h : hits (spots policy world) p folder col = true) :
    ∃ k, isUnder policy world k p = true ∧
      (deny (.marked k) col = true ∧ isThere policy world k p = true ∨ deny (.above k) col = true) := by
  obtain ⟨s, hs, h⟩ := List.any_eq_true.1 h
  simp only [Bool.or_eq_true, Bool.and_eq_true, beq_iff_eq] at h
  refine ⟨s.kind, ?_⟩
  rcases h with ⟨d, rfl⟩ | ⟨⟨_, d⟩, u⟩
  · exact ⟨under_of_spot hs (same_under _), .inl ⟨d, there_of_spot hs⟩⟩
  · exact ⟨under_of_spot hs (below_under u), .inr d⟩

theorem one_touches {policy : List Rule} {w : World} {path : Path} {a : Answer} {col : Col}
    (d : anyDenied (onePath w (spots policy w) path a col) = true) :
    ∃ p f, a = .reach p f ∧ hits (spots policy w) p (isFolder f) col = true := by
  cases a with
  | stuck => simp [onePath, refused, anyDenied] at d
  | reach p f => rw [denied_one] at d; exact ⟨p, f, rfl, by simp_all⟩

theorem two_touches {policy : List Rule} {w : World} {idle : Bool} {src dst : Path} {a b : Answer} {c d : Col}
    (h : anyDenied (twoPaths idle w (spots policy w) src a c dst b d) = true) :
    ∃ p f q g, a = .reach p f ∧ b = .reach q g ∧
      (hits (spots policy w) p (isFolder f) c = true ∨ hits (spots policy w) q (isFolder g) d = true) := by
  match a, b with
  | .stuck, _ => simp [twoPaths, refused, anyDenied] at h
  | .reach _ _, .stuck => simp [twoPaths, refused, anyDenied] at h
  | .reach p f, .reach q g => rw [denied_two] at h; exact ⟨p, f, q, g, rfl, rfl, by simp_all⟩

theorem allows_the_rest : AllowsTheRest := by
  intro policy world action
  generalize blind world = w
  intro h
  rw [Bool.eq_false_iff]
  intro d
  cases action with
  | read path | write path _ | delete path | list path =>
    obtain ⟨p, f, e, d⟩ := one_touches d
    obtain ⟨k, d⟩ := hit_touches d
    cases k <;> simp_all [touches, shows, changes, removes, deny]
  | copy src dst | move src dst =>
    obtain ⟨p, f, q, g, e, e', d | d⟩ := two_touches d <;>
    · obtain ⟨k, d⟩ := hit_touches d
      cases k <;> simp_all [touches, shows, changes, takes, removes, deny]

end Proofs
