import Rel.Laws
import Lift.Trans

/-!
# The laws of the lift

An AI agent wrote this file on 2026-12-27. The owners have not reviewed it. Each law is a `Prop`.
The proofs are in `Lift/Proofs.lean`.

The laws join two things that Lean can read: the specification of the commands (`Lift/Real.lean`) and
the model of the arena (`Model/`). They say nothing about the real programs. The statement "the
specification describes `/bin/rm`, `/bin/mv` and `/bin/cp`" is an assumption, and a test examines it.

To check a law, read these definitions:
`Lift.plain`, `Lift.Seen`, `Lift.look`, `Lift.lstat`, `Lift.follow`, `Lift.rmAt`, `Lift.rm`, `Lift.hasChild`,
`Lift.mvTo`, `Lift.leads`, `Lift.sameNode`, `Lift.seesLink`, `Lift.refuses`, `Lift.renameAt`, `Lift.mv`, `Lift.cpTo`, `Lift.cp`,
`Lift.Cmd`, `Lift.real` (`Lift/Real.lean`);
`Lift.leadsToFolder`, `Lift.lastName`, `Lift.into`, `Lift.trans`, `Lift.works`, `Lift.stepCmd` (`Lift/Trans.lean`);
and, from the model, `resolve`, `apply`, `denies`, `blind`, `policyOf`, `Rel.good`, `Rel.harmState`,
`Rel.harmEvents` and `worldAfter`.
The statements of this file are those of version 1. Version 2 of the specification changed `Lift.mv` and
added `Lift.leads`, `Lift.sameNode` and `Lift.refuses`, after a test found a fault (`Lift/Real.lean`).
Version 3 added `Lift.seesLink` and one `if` in `Lift.refuses`.
Version 4 added a second rule to the guard on a command (`Lift.saysDid`, `Lift.outside`, `Lift.deniesCmd`,
all in `Lift/Trans.lean`), and the law `StepIsSpec`. The four older statements have the same text.
-/

namespace LiftLaws

open Model Lift

/-- If the specification gives an answer for `rm`, the command fails or it does what the action
`delete` does in the model. -/
def RmExact : Prop :=
  ∀ (world : World) (path : Path) (o : Outcome),
    real world (.rm path) = some o → o = .failed ∨ o = apply world (trans world (.rm path))

/-- The same for `cp`, with the translated destination. -/
def CpExact : Prop :=
  ∀ (world : World) (src dst : Path) (o : Outcome),
    real world (.cp src dst) = some o → o = .failed ∨ o = apply world (trans world (.cp src dst))

/-- For each of the three commands: if the specification gives an answer and the translated action
works in the model, the command fails or it does what the action does. For `mv` the premise "works"
is necessary: `mv` can put a folder in the place of an empty folder, and `move` of the model cannot. -/
def Lift : Prop :=
  ∀ (world : World) (c : Cmd) (o : Outcome),
    real world c = some o → works (apply world (trans world c)) = true →
      o = .failed ∨ o = apply world (trans world c)

/-- Version 4. Behind the guard on a command, a step is a deny, or it is the answer of the specification.
So a step is not covered (`none`) only if the guard allows the command and the specification says nothing. -/
def StepIsSpec : Prop :=
  ∀ (marks : List Mark) (world : World) (c : Cmd),
    stepCmd marks world c = if deniesCmd marks world c then some .failed else real world c

/-- The harm events of a list of commands behind the guard. `none`: no law covers one of the steps. -/
def run (rel : Nat → Nat → Bool) : List Cmd → List Mark → World → Option (List Harm)
  | [], _, _ => some []
  | c :: rest, marks, world =>
    match stepCmd marks world c with
    | none => none
    | some o =>
      (run rel rest marks (worldAfter o world)).map
        (Rel.harmEvents rel marks (Rel.harmState rel marks world) o ++ ·)

/-- The premises of `Rel.NoNewHarm` about the start world. If each step of the run is covered, the
list of commands, of any length, gives no harm event in the specification. -/
def RealNoNewHarm (rel : Nat → Nat → Bool) : Prop :=
  ∀ (marks : List Mark) (world : World) (cmds : List Cmd) (harm : List Harm),
    Rel.good rel marks world = true → run rel cmds marks world = some harm → harm = []

end LiftLaws
