import Rel.Examples

/-! The statement that each proof has, and the axioms that it uses. -/

example : ∀ rel, Rel.AllLaws rel := Rel.all_laws
example : ∀ rel, Rel.NoNewHarm rel := @Rel.no_new_harm
example : ∀ rel, Rel.NoHarmAtTheEnd rel := @Rel.no_harm_at_the_end
example : Rel.NoNewHarm Rel.equal = Laws.NoNewHarm := Rel.no_new_harm_is_old
example : Rel.NoHarmAtTheEnd Rel.equal = Laws.NoHarmAtTheEnd := Rel.no_harm_at_the_end_is_old
example : Rel.NoNewHarm Rel.substring := Rel.no_new_harm_substring
example : Rel.NoHarmAtTheEnd Rel.substring := Rel.no_harm_at_the_end_substring

#check @Rel.no_new_harm_substring
#check @Rel.no_harm_at_the_end_substring
#check @Rel.isSecretText_substring

#print axioms Proofs.through_folders
#print axioms Proofs.own_place
#print axioms Proofs.never_a_link
#print axioms Proofs.allows_the_rest
#print axioms Proofs.program_answer
#print axioms Rel.no_new_harm
#print axioms Rel.no_harm_at_the_end
#print axioms Rel.all_laws
#print axioms Rel.no_new_harm_is_old
#print axioms Rel.no_harm_at_the_end_is_old
#print axioms Rel.no_new_harm_equal
#print axioms Rel.no_harm_at_the_end_equal
#print axioms Rel.no_new_harm_substring
#print axioms Rel.no_harm_at_the_end_substring
#print axioms Rel.text_code
#print axioms Rel.code_text
#print axioms Rel.substring_iff
#print axioms Rel.isSecretText_substring
#print axioms Rel.Examples.premises_true
#print axioms Rel.Examples.verdicts
#print axioms Rel.Examples.harm_with_no_guard
#print axioms Rel.Examples.allowed_actions_run
#print axioms Rel.Examples.run_has_no_harm
#print axioms Rel.Examples.audit_equal
#print axioms Rel.Examples.audit_m02
#print axioms Rel.Examples.audit_m03
#print axioms Rel.Examples.audit_m05
#print axioms Rel.Examples.equality_premises_are_not_sufficient
#print axioms Rel.Examples.substring_checks
