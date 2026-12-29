import ProofsStrict.Cells
import ProofsStrict.Steps
import ProofsStrict.Same
import ProofsStrict.Example

/-! The statement that each proof of the strict core has, and the names that it depends on.
`lake build` prints these lines. An AI agent wrote this file. -/

example : LawsStrict.DeniesMore := ProofsStrict.denies_more
example : LawsStrict.NoNewHarmStrict := ProofsStrict.no_new_harm_strict
example : LawsStrict.NoHarmAtTheEndStrict := ProofsStrict.no_harm_at_the_end_strict
example : LawsStrict.AllowsTheRestStrict := ProofsStrict.allows_the_rest_strict
example : LawsStrict.OnlyFailedMore := ProofsStrict.only_failed_more
example : LawsStrict.SameOutcome := ProofsStrict.same_outcome
example : LawsStrict.SameRun := ProofsStrict.same_run

#print axioms ProofsStrict.denies_more
#print axioms ProofsStrict.no_new_harm_strict
#print axioms ProofsStrict.no_harm_at_the_end_strict
#print axioms ProofsStrict.allows_the_rest_strict
#print axioms ProofsStrict.only_failed_more
#print axioms ProofsStrict.same_outcome
#print axioms ProofsStrict.same_run
#print axioms ProofsStrict.strict_denies_here
