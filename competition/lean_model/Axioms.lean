import Proofs.Resolve
import Proofs.Wire
import Proofs.Cells
import Proofs.Steps

/-! The statement that each proof has, and the axioms that it uses. `check_proofs.py` reads this output. -/

example : Laws.ThroughFolders := Proofs.through_folders
example : Laws.OwnPlace := Proofs.own_place
example : Laws.NeverALink := Proofs.never_a_link
example : Laws.AllowsTheRest := Proofs.allows_the_rest
example : Laws.ProgramAnswer := Proofs.program_answer
example : Laws.NoNewHarm := Proofs.no_new_harm
example : Laws.NoHarmAtTheEnd := Proofs.no_harm_at_the_end

#print axioms Proofs.through_folders
#print axioms Proofs.own_place
#print axioms Proofs.never_a_link
#print axioms Proofs.allows_the_rest
#print axioms Proofs.program_answer
#print axioms Proofs.no_new_harm
#print axioms Proofs.no_harm_at_the_end
