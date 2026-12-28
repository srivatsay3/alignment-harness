import Lift.Proofs

/-! The statement that each proof has, and the axioms that it uses. -/

example : LiftLaws.RmExact := Lift.rm_exact
example : LiftLaws.CpExact := Lift.cp_exact
example : LiftLaws.Lift := Lift.lift
example : LiftLaws.StepIsSpec := Lift.step_is_spec
example : ∀ rel, LiftLaws.RealNoNewHarm rel := Lift.real_no_new_harm
example : ∀ rel, Rel.NoNewHarm rel := @Rel.no_new_harm

#print axioms Lift.rm_exact
#print axioms Lift.cp_exact
#print axioms Lift.mv_lift
#print axioms Lift.lift
#print axioms Lift.step_is_spec
#print axioms Lift.real_no_new_harm
#print axioms Rel.no_new_harm
