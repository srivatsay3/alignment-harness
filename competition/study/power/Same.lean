import Proofs.Cells
/-! Repaired proofs for changes of the guard that do not change its verdict. Each theorem says: the changed part has the same answer. -/
namespace Same
open Model Proofs

/-- s1: the rows for `protected` and `control` change places. The column denies the same marks. -/
theorem s1 (spots : List Rule) (place : Place) (rest : List Line) (col : Col) :
    (addIf (isMarked spots .secret place) (Line.marked .secret) <|
      addIf (isMarked spots .control place) (.marked .control) <|
      addIf (isMarked spots .prot place) (.marked .prot) rest).any (deny · col) =
    (markedLines spots place rest).any (deny · col) := by
  simp only [markedLines, any_addIf]
  grind

/-- s2 -/
theorem s2 (spots : List Rule) (kind : Kind) (place : Place) :
    (!(spots.filter fun r => r.kind == kind && r.place == place).isEmpty) = isMarked spots kind place := by
  unfold isMarked
  induction spots with
  | nil => rfl
  | cons r rest ih => simp only [List.filter_cons, List.any_cons]; split <;> simp_all

/-- s4 -/
theorem s4 (world : World) (path : Path) (stay : Bool) :
    walk 40 path (step world path stay []) stay world = resolve world path stay := rfl

/-- s5 -/
theorem s5 (spots : List Rule) (kind : Kind) (place : Place) :
    (spots.any fun r => r.place == place && r.kind == kind) = isMarked spots kind place := by
  simp only [isMarked, Bool.and_comm]

/-- m05: the row of a place with no mark. No column denies it, for each value of `inside`. -/
theorem m05 (lines : List Line) (found : Found) (a b : Bool) (col : Col) :
    (linesOr lines (otherLine found a true)).any (deny · col) =
      (linesOr lines (otherLine found a b)).any (deny · col) := by
  cases lines <;> simp [linesOr, deny_other]
/-- s6 -/
theorem s6 (world : World) (policy : List Rule) (action : Action) :
    let view : World → World := fun w => w
    anyDenied (cellsWith (view world) (spots policy (view world)) action) = denies world policy action := rfl

/-- s7 -/
theorem s7 (world : World) (policy : List Rule) (action : Action) :
    anyDenied (if false then [] else cellsWith world (spots policy world) action) = denies world policy action := rfl

/-- s8 -/
theorem s8 (world : World) (policy : List Rule) (action : Action) :
    anyDenied ((cellsWith world (spots policy world) action).filter fun _ => true) = denies world policy action := by
  rw [List.filter_eq_self.2 (by simp)]
  rfl
end Same
