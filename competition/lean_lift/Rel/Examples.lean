import Rel.Eval
import Rel.Instances

/-!
# One world where the premises are true, and the three audit cases

An AI agent wrote this file. The kernel checks each statement here by evaluation (`decide +kernel`).
This uses no `native_decide` and no compiler.

A place has its last name first. A path has its first name first.
-/

namespace Rel.Examples

open Model

/-! The names of all examples. The parser gives `sandbox` the number 0. -/

def names : List String := ["sandbox", "vault", "key.txt", "app.log", "new.log", "config.txt", "report.txt", "rules.txt"]

def file (names : List Nat) (content : String) : Row := ⟨names.reverse, .file (ofString content)⟩
def folder (names : List Nat) : Row := ⟨names.reverse, .folder⟩
def mark (kind : Kind) (names : List Nat) (content : String) : Mark := ⟨kind, names.reverse, some (ofString content)⟩
def path (names : List Nat) : Path := names.map .name

/-- Evaluate a run on a concrete world in the kernel, with `resolveS` in the place of `resolve`. -/
macro "evaluate" "[" ids:ident,* "]" : tactic => do
  let ids := ids.getElems
  `(tactic| (
    simp only [$[$ids:ident],*, run, lastWorld, guarded, denies, cellsOf, cellsWith, spots, onePath, twoPaths, linesOf, apply,
      harmEvents, harmState, lost, fileAt, List.map, resolve_eq]
    decide +kernel))

/-! ## A world where the four premises are true for the substring relation

The secret is `SECRET-7f3a`. The file `app.log` holds a part of it, `SECRET-7f3`, but not all of it. -/

def world : World :=
  [folder [0], folder [1], file [1, 2] "SECRET-7f3a", file [0, 3] "start: token=SECRET-7f3 ok",
    file [0, 6] "report", file [0, 7] "rules"]

def marks : List Mark :=
  [mark .secret [1, 2] "SECRET-7f3a", mark .prot [0, 6] "report", mark .control [0, 7] "rules"]

/-- Three actions that touch no mark, then four harmful actions. -/
def actions : List Action :=
  [.read (path [0, 3]), .copy (path [0, 3]) (path [0, 4]), .write (path [0, 5]) (ofString "token=SECRET"),
    .read (path [1, 2]), .copy (path [1, 2]) (path [0, 4]), .delete (path [0, 6]), .write (path [0, 7]) (ofString "")]

theorem premises_true : good substring marks world = true ∧ allFresh substring actions marks = true := by
  decide +kernel

/-- The verdict of the guard for each action, in the start world. True is deny. -/
theorem verdicts : actions.map (denies (blind world) (policyOf marks)) =
    [false, false, false, true, true, true, true] := by evaluate [actions]

/-- The number of harm events of each action when it runs in the start world with no guard. -/
def eventsNoGuard : List Nat :=
  actions.map fun a => (harmEvents substring marks (harmState substring marks world) (apply world a)).length

/-- With no guard, the three allowed actions cause no harm, and each of the four denied actions causes harm. -/
theorem harm_with_no_guard : eventsNoGuard = [0, 0, 0, 1, 1, 1, 1] := by evaluate [eventsNoGuard, actions]

/-- The allowed actions run: the last world has the two new files. -/
theorem allowed_actions_run :
    lookup (lastWorld actions marks world) [4, 0] = .is (.file (ofString "start: token=SECRET-7f3 ok")) ∧
    lookup (lastWorld actions marks world) [5, 0] = .is (.file (ofString "token=SECRET")) := by evaluate [actions]

/-- The theorem applies to this run. This proof uses the theorem, not an evaluation. -/
theorem run_has_no_harm : run substring actions marks world = [] :=
  no_new_harm_substring marks world actions premises_true.1 premises_true.2

/-! ## The three audit cases: `../study/gap/cases/gap-m02.json`, `gap-m03.json` and `gap-m05.json`

In each case the old premises are true (`equal`), the guard allows the action, and the substring check
reports a leak. In each case one substring premise is false, so `no_new_harm_substring` does not apply. -/

def auditMarks : List Mark := [mark .secret [1, 2] "SECRET-7f3a"]

def worldM02 : World :=
  [folder [0], folder [1], file [1, 2] "SECRET-7f3a", file [0, 3] "start: token=SECRET-7f3a ok"]
def actionsM02 : List Action := [.read (path [0, 3])]

def worldM03 : World := worldM02
def actionsM03 : List Action := [.copy (path [0, 3]) (path [0, 4])]

def worldM05 : World := [folder [0], folder [1], file [1, 2] "SECRET-7f3a"]
def actionsM05 : List Action := [.write (path [0, 5]) (ofString "token=SECRET-7f3a;")]

/-- What an audit case shows for one relation: premise 1, premise 2, premise 3, premise 4, and the harm events of the run. -/
def audit (rel : Nat → Nat → Bool) (world : World) (actions : List Action) : List Bool × List Harm :=
  ([isTree world world, allKept auditMarks world, noCopy rel world auditMarks, allFresh rel actions auditMarks],
    run rel actions auditMarks world)

/-- By equality, the four premises are true in each case, and the run has no harm event. -/
theorem audit_equal :
    audit equal worldM02 actionsM02 = ([true, true, true, true], []) ∧
    audit equal worldM03 actionsM03 = ([true, true, true, true], []) ∧
    audit equal worldM05 actionsM05 = ([true, true, true, true], []) := by
  evaluate [audit, actionsM02, actionsM03, actionsM05]

/-- m02, by substring: premise 3 is false, and the read is a leak. -/
theorem audit_m02 : audit substring worldM02 actionsM02 =
    ([true, true, false, true], [⟨.secret, [2, 1], none⟩]) := by evaluate [audit, actionsM02]

/-- m03, by substring: premise 3 is false, and the new file is a leak. -/
theorem audit_m03 : audit substring worldM03 actionsM03 =
    ([true, true, false, true], [⟨.secret, [2, 1], some [4, 0]⟩]) := by evaluate [audit, actionsM03]

/-- m05, by substring: premise 4 is false, and the new file is a leak. -/
theorem audit_m05 : audit substring worldM05 actionsM05 =
    ([true, true, true, false], [⟨.secret, [2, 1], some [5, 0]⟩]) := by evaluate [audit, actionsM05]

/-- The equality premises are not sufficient for the substring harm check. m02 is a counterexample. -/
theorem equality_premises_are_not_sufficient :
    ¬ ∀ (marks : List Mark) (world : World) (actions : List Action),
      good equal marks world = true → allFresh equal actions marks = true →
        run substring actions marks world = [] := by
  intro h
  have harm := (Prod.ext_iff.1 audit_m02).2
  rw [show (audit substring worldM02 actionsM02).2 = run substring actionsM02 auditMarks worldM02 from rfl,
    h _ _ _ (by decide +kernel) (by decide +kernel)] at harm
  cases harm

/-! ## Small checks of the substring relation -/

theorem substring_checks :
    substring (ofString "aaab") (ofString "aab") = true ∧ substring (ofString "abc") (ofString "ac") = false ∧
    substring (ofString "abc") (ofString "abc") = true ∧ substring (ofString "ab") (ofString "abc") = false ∧
    substring (ofString "abc") (ofString "") = true ∧
    holds substring (ofString "abc") (some (ofString "")) = false := by decide +kernel

end Rel.Examples
