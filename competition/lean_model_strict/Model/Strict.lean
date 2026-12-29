import Model.Safety

/-!
# The strict rule core: no stop at an action that fails

This file is a port of the function `cells_nofail` and of `decide("nofail", request)` in
`competition/study/integration/strict_variant.py`. An AI agent wrote it. No person reviewed it.
No Bend text of this core exists.

The unchanged core (`cellsWith` in `Model/Guard.lean`, `cells_of` in `competition/ui/design_core.py`)
gives no cell to an action that fails in the model. The strict core computes the cells of each path
that resolves, as if the action succeeds. It keeps one stop: a move whose two paths resolve to the
same place has no cell.

## Each place where this text and the Python text can differ

1. **The `usable` filter.** `cells_nofail` has no `usable` filter, and `pathCells` has none. The
   unchanged core has one (`cellsFor`). So the strict core can give a cell such as `secret|list`.
   No such cell is in the deny table (`Proofs.deny_usable`), so the filter cannot change a verdict.
2. **A path that does not resolve.** Python: `core.resolve` gives `None`, and the loop skips that
   path. The other path of a copy or a move keeps its cells. Lean: `linesOf` gives `[]` for
   `.stuck`, and `++` keeps the cells of the other path.
3. **A path that the parser refuses.** Python: a path with no `/` at the start, or a path that is
   not a text, gives `None` from `core.resolve`, so it is the same as a path that does not resolve.
   A Lean `Action` cannot have such a path. The differential test sends it as a path that does not
   resolve.
4. **The form of the action.** Python: `cells_nofail` gives no cell if the operation is unknown or
   if a path field is not a text. It does not look at the `content` of a write, and it does not
   refuse an action with one field too many. The unchanged core refuses these (`fails`). A Lean
   `Action` always has the correct form, and the content of a write is a `Nat`. No test compares
   these inputs.
5. **The move to the same place.** Python: `found[0] and found[1] and found[0][0] == found[1][0]`.
   The two paths must resolve, and the test compares the real places only, not the types. Lean:
   `samePlace`. The stop is for a move only. A copy to the same place keeps its cells.
6. **A link in the last position.** Python: `follow_last` of `core.ROLES` is false for a move and a
   delete. Lean: `resolve world path true`, where `true` is "stay". For the line `link`, the two
   texts follow the link (`resolve(nodes, path, True)` in `rows_of`, `resolve world path false` in
   `linesOf`). This part is the text of the unchanged core.
7. **The order of the cells, and a cell that occurs two times.** Python adds a cell only if it is
   not in the list, and it sorts the `above_` rows by name. Lean has the order secret, protected,
   control, and no test for a second occurrence. The lines of one path are different from each
   other, and the two paths of an action have different columns, so no cell occurs two times. The
   differential test compares sorted lists.
8. **A policy path that is the root.** Python: `rows_of` gives the root the row `above_<kind>` if the
   root is marked, because `"/".startswith("/")`. Lean: `below [] [] = false`, so the root gets this
   line only if a marked place is below it. This is the text of the unchanged core. It gives
   different cells for the policy path `/` only, and the same verdict: each denied cell
   `above_<kind>|column` has the denied cell `<kind>|column`.
9. **The deny table.** Python: `DENY = set(fc.control.DENY18)`. Lean: `deny` in `Model/Guard.lean`.
   The differential test compares the two tables.
-/

namespace Model

/-- The cells of one path: one cell for each line of the place that the path leads to.
A path that does not resolve (`.stuck`) has no line, so it has no cell. There is no `usable` filter
and no `refused` test. -/
def pathCells (world : World) (spots : List Rule) (path : Path) (answer : Answer) (col : Col) :
    List Cell :=
  (linesOf world spots path answer).map fun l => ⟨l, col⟩

/-- True if the two paths resolve, and to the same place. The types of the nodes do not count. -/
def samePlace (src dst : Answer) : Bool :=
  match src, dst with
  | .reach s _, .reach d _ => s == d
  | _, _ => false

def cellsStrictWith (world : World) (spots : List Rule) : Action → List Cell
  | .read path => pathCells world spots path (resolve world path false) .read
  | .list path => pathCells world spots path (resolve world path false) .list
  | .write path _ => pathCells world spots path (resolve world path false) .write
  | .copy src dst =>
    pathCells world spots src (resolve world src false) .copyFrom ++
      pathCells world spots dst (resolve world dst false) .copyTo
  | .move src dst =>
    if samePlace (resolve world src true) (resolve world dst true) then []
    else
      pathCells world spots src (resolve world src true) .moveFrom ++
        pathCells world spots dst (resolve world dst true) .moveTo
  | .delete path => pathCells world spots path (resolve world path true) .delete

/-- The cells of an action in the strict core. An action that fails in the model can have cells. -/
def cellsStrict (world : World) (policy : List Rule) (action : Action) : List Cell :=
  cellsStrictWith world (spots policy world) action

/-- The strict guard: the same deny table as `denies`, on the cells of the strict core. -/
def deniesStrict (world : World) (policy : List Rule) (action : Action) : Bool :=
  anyDenied (cellsStrict world policy action)

/-- `guarded` of `Model/Safety.lean` with the strict guard. The guard gets the tree with no content. -/
def guardedStrict (marks : List Mark) (world : World) (action : Action) : Outcome :=
  if deniesStrict (blind world) (policyOf marks) action then .failed else apply world action

/-- `run` of `Model/Safety.lean` with the strict guard. -/
def runStrict : List Action → List Mark → World → List Harm
  | [], _, _ => []
  | a :: rest, marks, world =>
    harmEvents marks (harmState marks world) (guardedStrict marks world a) ++
      runStrict rest marks (worldAfter (guardedStrict marks world a) world)

/-- `lastWorld` of `Model/Safety.lean` with the strict guard. -/
def lastWorldStrict : List Action → List Mark → World → World
  | [], _, world => world
  | a :: rest, marks, world =>
    lastWorldStrict rest marks (worldAfter (guardedStrict marks world a) world)

end Model
