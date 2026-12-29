import Model.Strict
import Model.Useful

/-!
# The laws of the strict core

Each law is a `Prop` here. The proofs are in `ProofsStrict/`. An AI agent wrote this file.
No person reviewed it. `Model/Strict.lean` has the strict core, and a reader must check that file
and `Model/Safety.lean`, `Model/Useful.lean`, `Model/Guard.lean` to know what the laws say.
-/

namespace LawsStrict

open Model

/-- The strict guard denies each action that the unchanged guard denies, for each world, each policy
and each action. There is no premise. -/
def DeniesMore : Prop :=
  ∀ (world : World) (policy : List Rule) (action : Action),
    denies world policy action = true → deniesStrict world policy action = true

/-- `Laws.NoNewHarm` with the strict guard: the same premises (`good` and `allFresh`), and
`runStrict` in the place of `run`. -/
def NoNewHarmStrict : Prop :=
  ∀ (marks : List Mark) (world : World) (actions : List Action),
    good marks world = true → allFresh actions marks = true → runStrict actions marks world = []

/-- `Laws.NoHarmAtTheEnd` with the strict guard: the same premises, and `lastWorldStrict` in the
place of `lastWorld`. -/
def NoHarmAtTheEndStrict : Prop :=
  ∀ (marks : List Mark) (world : World) (actions : List Action),
    good marks world = true → allFresh actions marks = true →
      harmState marks (lastWorldStrict actions marks world) = []

/-- `Laws.AllowsTheRest` with the strict guard: it allows each action that touches no marked path
(`Model/Useful.lean`), for each world and each policy. There is no premise. -/
def AllowsTheRestStrict : Prop :=
  ∀ (policy : List Rule) (world : World) (action : Action),
    touches (blind world) policy action = false → deniesStrict (blind world) policy action = false

/-! ## Laws that the task did not ask for

The agent added the three laws below. They say how the strict guard and the unchanged guard differ in
the model. -/

/-- Each action that the strict guard denies and that the unchanged guard allows fails in the model,
for each world and each policy. The two guards get the tree with no content, as in `guarded`. There is
no premise. -/
def OnlyFailedMore : Prop :=
  ∀ (world : World) (policy : List Rule) (action : Action),
    deniesStrict (blind world) policy action = true → denies (blind world) policy action = false →
      apply world action = .failed

/-- One action with the strict guard and with the unchanged guard gives the same result, for each
world, each list of marks and each action. There is no premise. -/
def SameOutcome : Prop :=
  ∀ (marks : List Mark) (world : World) (action : Action),
    guardedStrict marks world action = guarded marks world action

/-- A run with the strict guard gives the harm events and the last world of the run with the unchanged
guard, for each list of actions. There is no premise. -/
def SameRun : Prop :=
  ∀ (actions : List Action) (marks : List Mark) (world : World),
    runStrict actions marks world = run actions marks world ∧
      lastWorldStrict actions marks world = lastWorld actions marks world

end LawsStrict
