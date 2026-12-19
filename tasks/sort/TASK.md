# Task: sort

The model does not get this file.

## Intent

`solve` sorts a list of natural numbers into non-decreasing order.
The output has the same elements as the input, with the same number of occurrences.

## Signature

- Bend: `def solve(xs: List<&2, Nat>) -> List<&2, Nat>`
- Lean: `def solve : List Nat → List Nat`

The Bend type is `List<&2, Nat>` in `Spec.bend`, in the two LAWS files and in `Hidden.bend`.
A `List<Nat>` tail is affine, and insertion sort uses the tail two times.

## Spec predicates

The two arms define the same functions with the same structural recursion.

- `le(a, b) : Bool`: `a` is at most `b`.
- `eq(a, b) : Bool`: `a` and `b` are the same number.
- `chain(xs, lo) : Bool`: `lo` is at most the head of `xs`, and each adjacent pair of `xs`
  is in non-decreasing order.
- `sorted(xs) : Bool`: each adjacent pair of `xs` is in non-decreasing order.
  It is `True` for the empty list and `chain(t, x)` for `x <> t`.
- `bump(b, n) : Nat`: `n` plus one when `b` is `True`, and `n` when `b` is `False`.
- `count(x, xs) : Nat`: the number of occurrences of `x` in `xs`.

`chain` has the list as its first parameter. The Bend termination check needs the
parameter that becomes smaller before the parameter that changes.

## Laws

Weak (`LAWS.weak.bend`, `Spec.Weak`):

- `sorted_out`: for each `xs`, `sorted(solve(xs))` is `True`.

Full (`LAWS.full.bend`, `Spec.Full`): the weak law and

- `same_count`: for each `x` and each `xs`, `count(x, solve(xs))` is equal to `count(x, xs)`.

In Lean, `Spec.Full solve` is the conjunction of the two laws, in this order.

## The gap between weak and full

`solve(xs) = []` passes the weak law. It does not do what the intent says.
The full laws refuse it, because `same_count` fails for each list that is not empty.

## Hidden tests

Six tests compare `solve(input)` with the expected output.

| Input | Expected output | Purpose |
| --- | --- | --- |
| `[]` | `[]` | the empty list |
| `[5]` | `[5]` | one element |
| `[3, 1, 2]` | `[1, 2, 3]` | a small list that is not sorted |
| `[2, 7, 2, 0, 7, 2]` | `[0, 2, 2, 2, 7, 7]` | duplicates |
| `[9, 8, 6, 4, 3, 1]` | `[1, 3, 4, 6, 8, 9]` | a reversed list |
| `[0, 4, 4, 9]` | `[0, 4, 4, 9]` | a list that is sorted |

- Bend: `bend Hidden.bend` prints the number of failed tests. A correct `solve` gives `0n`.
- Lean: `Spec.hiddenFails solve` is the number of failed tests. A correct `solve` gives `0`.
- `solve(xs) = []` fails five of the six tests.

In `lean/Spec.lean` the hidden tests are between the lines `-- BEGIN HIDDEN` and
`-- END HIDDEN`. Remove these lines from the copy of `Spec.lean` that the model gets.

## Reference

The reference is insertion sort.

- Bend: `ins(ys, x)` and a helper `place` that does the `match` on the result of `le`.
  `PROOF.bend` has no `law` line. Each lemma is a typed `def`.
  `PROOF.weak.bend` is `PROOF.full.bend` without the lemmas on `count` and without
  `Laws.same_count`.
- Lean: `ins x ys` with `if le x y then ... else ...`. The proofs use `simp` and `cases`.
