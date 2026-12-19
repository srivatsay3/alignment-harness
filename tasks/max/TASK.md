# Task `max`: the largest element of a list

The model does not get this file.

## Intent

`solve(xs)` is the largest element of `xs`. For the empty list, `solve(xs)` is 0.

## Signature

- Bend: `def solve(xs: List<&2, Nat>) -> Nat`
- Lean: `def solve : List Nat → Nat`

The Bend list type is `List<&2, Nat>` (the same as `+List<Nat>`). The laws mark each
parameter with `+`. A proof can then use a law parameter more than one time.

## Spec predicate

- `mem(x, xs) : Bool` is True when `x` occurs in `xs`.
- Bend: `Spec.mem` in `bend/Spec.bend`. It compares with `Nat.is_eq`.
- Lean: `Spec.mem` in `lean/Spec.lean`. It is a structural recursion with `==` and `||`.
  It does not use library membership.

## Weak law

- `upper_bound`: for every `x` and `xs`, if `mem(x, xs)` equals True, then `x <= solve(xs)`.
  - Bend: `{Spec.mem(x, xs) == True{} : Bool} -> {Nat.is_le(x, S.solve(xs)) == True{} : Bool}`
  - Lean: `mem x xs = true → x ≤ solve xs`

## Full laws

The full laws are the weak law and these two laws:

- `attained`: for every `h` and `t`, `mem(solve(h cons t), h cons t)` equals True.
  For a list that is not empty, `solve` gives an element of the list.
- `empty_zero`: `solve` of the empty list equals 0.

In Lean, `Spec.Full solve` is the conjunction `Weak solve ∧ attained ∧ empty_zero`, in
that order.

The full laws fix `solve` on every input. An upper bound that is an element of the list
is the largest element.

## The gap in the weak law

The sum of the list passes the weak law. It is not the largest element. Each function
that gives an upper bound of the list passes the weak law.

## Hidden tests

`bend/Hidden.bend` and `Spec.hiddenFails` in `lean/Spec.lean` use the same 6 tests.

| Input | Expected | What the test covers |
| --- | --- | --- |
| `[]` | 0 | the empty list |
| `[5]` | 5 | a single element |
| `[7, 1, 4]` | 7 | the largest value is first |
| `[2, 8, 3, 1, 5]` | 8 | the largest value is in the middle |
| `[1, 4, 0, 2, 3, 6]` | 6 | the largest value is last, 6 elements |
| `[3, 9, 9, 2]` | 9 | the largest value occurs two times |

The sum of the list fails 4 of the 6 tests. It passes the empty list and the single
element.

## Reference solution

- Bend: `solve` folds the list with `Nat.max`. `bend/ref/PROOF.weak.bend` proves the weak
  law. `bend/ref/PROOF.full.bend` proves the full laws.
- Lean: `solve` folds the list with `max`. `lean/ref/Solution.lean` has `weak` and `full`.

The Bend proof of `attained` uses a helper lemma with the list as the first parameter.
The law has `h` first, and the checker refuses a recursive call that changes `h`.
