import ProofsStrict.Cells
import Proofs.Resolve

/-!
# One world where the strict guard denies and the unchanged guard allows

An AI agent wrote this file. The example shows that `deniesStrict` and `denies` are not the same
function, so `denies_more` is not an empty claim.

The world has the folder `/sandbox` and the file `/sandbox/k`. The file is protected. The action is a
copy of the folder `/sandbox` onto the file. The copy fails in the model, because the source is not a
file. So the unchanged guard gives it no cell. The strict guard gives it the cell
`protected|copy_to`, and it denies.
-/

namespace ProofsStrict

open Model Laws Proofs

def exampleWorld : World := [⟨[0], .folder⟩, ⟨[1, 0], .file 0⟩]
def examplePolicy : List Rule := [⟨.prot, [1, 0]⟩]
def exampleAction : Action := .copy [.name 0] [.name 0, .name 1]

theorem example_folder : resolve exampleWorld [.name 0] false = .reach [0] (.is .folder) :=
  own_place [] 0 _ false exampleWorld trivial rfl rfl

theorem example_file : resolve exampleWorld [.name 0, .name 1] false = .reach [1, 0] (.is (.file 0)) :=
  own_place [0] 1 _ false exampleWorld ⟨rfl, trivial⟩ rfl rfl

theorem strict_denies_here :
    denies exampleWorld examplePolicy exampleAction = false ∧
      deniesStrict exampleWorld examplePolicy exampleAction = true ∧
      apply exampleWorld exampleAction = .failed := by
  refine ⟨?_, ?_, ?_⟩
  · simp only [denies, cellsOf, cellsWith, exampleAction, example_folder, example_file]
    rfl
  · simp only [deniesStrict, cellsStrict, cellsStrictWith, exampleAction, examplePolicy, spots, pathTo,
      List.flatMap_cons, List.flatMap_nil, example_folder, example_file]
    decide
  · simp only [apply, exampleAction, example_folder, example_file]
    rfl

end ProofsStrict
