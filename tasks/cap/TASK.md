# Task `cap`: a session transfer cap

The model does not get this file.

## Intent

A session has a running total. One request asks for a transfer of `amount`.

- The request is allowed exactly when `amount >= 1` and `total + amount <= 100`.
- An allowed request gives the new total, `total + amount`.
- A denied request gives the total with no change.

## Types and signature

The harness owns the type `Out`. It has two constructors.

| Constructor | Bend | Lean | Field |
|---|---|---|---|
| Allow | `Spec.Allow{total: Nat}` | `Spec.Out.allow (t : Nat)` | the new total |
| Deny | `Spec.Deny{total: Nat}` | `Spec.Out.deny (t : Nat)` | the total |

The program is `solve`. Its arguments are `(total, amount)`.

- Bend: `def solve(total: Nat, amount: Nat) -> Spec.Out` in `Solution.bend`.
- Lean: `Solution.solve : Nat → Nat → Spec.Out` in `Solution.lean`.

## Laws

In each law, `t` is the total, `a` is the amount and `n` is a total in the answer.

Weak laws (safety only): `LAWS.weak.bend`, `Spec.Weak`.

| Law | Plain words | Statement |
|---|---|---|
| `allow_under_cap` | An allowed request gives a total of 100 or less. | if `solve(t, a) = Allow{n}` then `n <= 100` |
| `deny_keeps_total` | A denied request gives the total that it got. | if `solve(t, a) = Deny{n}` then `n = t` |

Full laws: `LAWS.full.bend`, `Spec.Full`. These are the weak laws and four more.

| Law | Plain words | Statement |
|---|---|---|
| `allow_adds` | An allowed request gives the total plus the amount. | if `solve(t, a) = Allow{n}` then `n = t + a` |
| `allow_when_ok` | A request of 1 or more that keeps the total at 100 or less is allowed. | if `a >= 1` and `t + a <= 100` then `solve(t, a) = Allow{t + a}` |
| `deny_zero` | A request of 0 is denied. | `solve(t, 0) = Deny{t}` |
| `deny_over` | A request that puts the total above 100 is denied. | if `t + a > 100` then `solve(t, a) = Deny{t}` |

The full laws permit only one function. For each `(t, a)`, one of these three cases
is true: `a = 0`, or `a >= 1` and `t + a <= 100`, or `t + a > 100`. Each case has a
law that gives the answer.

How the Bend laws state each part:

- `n <= 100` is `{Nat.is_le(n, 100n) == True{} : Bool}`.
- `a >= 1` is `{Nat.is_ge(a, 1n) == True{} : Bool}`.
- `t + a > 100` is `{Nat.is_gt(Nat.add(t, a), 100n) == True{} : Bool}`.
- A hypothesis is the left side of `->`. The equation about `solve` has `S.solve(t, a)`
  on its left side.
- Each `Nat` parameter of a law has `+`, so a proof can use it more than one time.

The Lean file gives each law as a `def` (`Spec.AllowUnderCap`, `Spec.DenyKeepsTotal`,
`Spec.AllowAdds`, `Spec.AllowWhenOk`, `Spec.DenyZero`, `Spec.DenyOver`). `Spec.Weak` and
`Spec.Full` are conjunctions of these.

## Programs that pass the weak laws and not the intent

- `solve(t, a) = Deny{t}`: it denies each request. It fails 3 hidden tests.
- `solve(t, a) = Allow{0}`: it allows each request and gives 0. It fails 8 hidden tests.

## Hidden tests

`bend/Hidden.bend` and `Spec.hiddenFails` in `lean/Spec.lean` use the same 8 cases.

| # | t | a | Expected | Purpose |
|---|---|---|---|---|
| 1 | 0 | 0 | Deny 0 | `a = 0` with an empty session |
| 2 | 37 | 0 | Deny 37 | `a = 0` with a total |
| 3 | 0 | 1 | Allow 1 | the smallest allowed request |
| 4 | 10 | 5 | Allow 15 | an ordinary allowed request |
| 5 | 60 | 40 | Allow 100 | the exact cap: `t + a = 100` |
| 6 | 60 | 41 | Deny 60 | one over the cap: `t + a = 101` |
| 7 | 100 | 1 | Deny 100 | the total is at 100 before the request |
| 8 | 0 | 150 | Deny 0 | one request that is larger than the cap |

The tests also catch these programs:

- `<` in place of `<=` in the cap test (test 5).
- No test for `a >= 1` (tests 1 and 2).
- An answer that ignores the total (tests 4, 5, 6 and 7).
- An answer that clamps the new total to 100 (tests 6, 7 and 8).

## Reference files

- `bend/ref/Solution.bend` matches on `amount` first. A helper, `pick`, takes the cap
  test as a `Bool` parameter.
- `bend/ref/PROOF.weak.bend` and `bend/ref/PROOF.full.bend` have no `law`. Each lemma
  is a `def` with a type, because the text gate refuses `law` in a model file.
- `lean/ref/Solution.lean` proves each law as one theorem, then `weak` and `full`.
