import Laws

/-!
# The proof of `program_answer`

An AI agent wrote this file.
-/

namespace Proofs

open Model Laws

@[simp] theorem path_back (path : Path) : pathOfCodes (pathCode path) = path := by
  induction path with
  | nil => rfl
  | cons part rest ih =>
    cases part <;> simp_all [pathOfCodes, pathCode, partOf, partCode]

@[simp] theorem halves_back (first second : List Nat) :
    halves (twoCode first second) = some (first, second) := by
  simp [halves, twoCode]

theorem row_back (row : Row) :
    itemOf (rowCode row) = .row { row with node := blindNode row.node } := by
  obtain ⟨place, node⟩ := row
  match node with
  | .folder | .file _ => rfl
  | .link false _ | .link true _ => simp [rowCode, itemOf, linkItem, blindNode]

theorem rule_back (rule : Rule) : itemOf (ruleCode rule) = .rule rule := by
  obtain ⟨kind, place⟩ := rule
  cases kind <;> rfl

theorem policy_back (policy : List Rule) :
    itemsOf (policy.map ruleCode) = some ([], policy) := by
  induction policy with
  | nil => rfl
  | cons rule rest ih => simp [itemsOf, rule_back, ih]

theorem items_back (world : World) (policy : List Rule) :
    itemsOf (world.map rowCode ++ policy.map ruleCode) = some (blind world, policy) := by
  induction world with
  | nil => exact policy_back policy
  | cons row rest ih => simp [itemsOf, row_back, ih, blind]

theorem program_answer : ProgramAnswer := by
  intro marks world action
  cases action <;>
    simp [answer, encode, actionCode, actionOf, items_back, denies, cellsOf, cellsWith]

end Proofs
