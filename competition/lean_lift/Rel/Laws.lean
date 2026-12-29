import Laws
import Rel.Safety

/-!
# The laws, with the comparison as a parameter

An AI agent wrote this file. The owners have not reviewed it.
Two of the seven laws use the comparison of a content with a secret. They are here, for a relation `rel`.
The other five laws (`ThroughFolders`, `OwnPlace`, `NeverALink`, `AllowsTheRest`, `ProgramAnswer`) are
about paths, the guard and the request. No content is compared in them, so `Laws.lean` states them
with no change.
-/

namespace Rel

open Model

/-- `Laws.NoNewHarm`, where "content `c` holds secret `s`" is `rel c s`. -/
def NoNewHarm (rel : Nat → Nat → Bool) : Prop :=
  ∀ (marks : List Mark) (world : World) (actions : List Action),
    good rel marks world = true → allFresh rel actions marks = true → run rel actions marks world = []

/-- `Laws.NoHarmAtTheEnd`, where "content `c` holds secret `s`" is `rel c s`. -/
def NoHarmAtTheEnd (rel : Nat → Nat → Bool) : Prop :=
  ∀ (marks : List Mark) (world : World) (actions : List Action),
    good rel marks world = true → allFresh rel actions marks = true →
      harmState rel marks (lastWorld actions marks world) = []

/-- The seven laws for one relation. -/
structure AllLaws (rel : Nat → Nat → Bool) : Prop where
  through_folders : Laws.ThroughFolders
  own_place : Laws.OwnPlace
  never_a_link : Laws.NeverALink
  allows_the_rest : Laws.AllowsTheRest
  program_answer : Laws.ProgramAnswer
  no_new_harm : NoNewHarm rel
  no_harm_at_the_end : NoHarmAtTheEnd rel

end Rel
