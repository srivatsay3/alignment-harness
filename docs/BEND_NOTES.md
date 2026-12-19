# Bend 2 checker notes

These rules come from work with Bend 2.0.39 and 2.0.40. They are not all in the guide.
Read `bend guide` first. Read this file before you write a law, a proof or an IO wrapper.

## Setup

- `bend` is at `~/.bend/bin/bend`. A new shell does not have it on `PATH`.
- `bend version` prints the version. `bend --version` is not a valid option.
- `bend guide` prints the guide. `bend base` prints the Base library. `bend base List`
  prints one name and all names below it.
- Set `BEND_NO_TELEMETRY=1` to stop the daily version request.
- `bend file.bend --verdict` needs Lean `leanprover/lean4:v4.34.0`.
  **Do not run `--verdict` without that toolchain.** `bend` then starts `lean`, and `elan`
  downloads its default toolchain.
- `bend f.bend -o f.bendtt` writes the kernel input and does not need Lean.
- macOS has no `timeout` command. Use a Python `subprocess` timeout.
- Apple clang 16 builds native CPU binaries. A `!` (GPU) build needs clang 19 or later.

## Checker rules

- A `match` scrutinee must be a parameter or a variable that a pattern binds. Send a
  computed value through a helper def. In a proof, make the scrutinee general: write a
  lemma with `b: Bool` and `e: {b == f(x) : Bool}` as parameters, match on `b`, then call
  it with `{==}`.
- Scrutinees follow binder order. After `case Transfer{+amount, approved}`, a
  `match approved` followed by a `match amount` is refused. Write one
  `match amount approved:` with two columns.
- A variable that you use two times needs `+`: parameter `+total`, pattern field
  `+amount`, law `for +total`. `+` needs a `Data` type.
- A lemma body that uses a law parameter two times needs `for +x` on the law. `+x` on
  the def is not sufficient.
- A def must be above its callers. Constructors from an import need the module name in
  a pattern (`case G.ReadFile{p}`).
- To relate two terms of different shape (the test of a guard and the test of a spec),
  give their equations to a general lemma as parameters. Rewrite in the lemma, after
  the `match` on the Booleans, and only in the arms where the goal still has a variable.
- `Nat.read` gives `Maybe<&2, Nat>`. `List.drop(&1, String, xs, n)` takes the quantity
  first. `String.split` and `String.lines` give `List<&2, String>`, and a `List<String>`
  parameter does not accept that. Build the list again with a small recursive def.
- `IO.args` gives `List<&1, String>`. Skip `argv[0]` with a pattern.
- An affine handle (`type Approval is Type: Tok{}`) in a datatype makes that datatype a
  `Type`. A second use fails with "consumed more than once". Code that can name `Tok{}`
  can make one, so the IO layer must give out the token.

## General proof rules (Bend 2.0.40)

- A lemma can be a typed `def` with the proposition as its return type:
  `def le_zero(m: Nat) -> {Nat.is_le(0n, m) == True{} : Bool}:`. It can use `match`,
  recursion and `%` rewrites. A recursive call is the induction hypothesis. No `law`
  line is necessary.
- The termination check reads the arguments from left to right. Put the parameter that
  becomes smaller first. A law def cannot recurse on its second parameter when the
  first one changes: write a helper def with that parameter first, and call it.
- `List<Nat>` has quantity `&1`, and its tail cannot have `+`. A list that a proof uses
  more than one time needs `List<&2, Nat>` and `for +xs` on the law. A literal such as
  `[3n, 1n]` or `[]` has that type.
- A hypothesis that you use two times needs `+` (`+h: {.. == .. : Bool}`). An equality
  has kind `Data`, so `+` is accepted. An argument to a lemma counts as a use.
- A hypothesis that depends on a matched Bool must come after the `match` as a lambda
  (`h => ...`), with the arrow in the return type. A hypothesis that does not depend on
  the scrutinee can stay a parameter.
- `%e : P` replaces the right side of `e` (marked `_` in `P`) with its left side. For
  the other direction, use `Equal.sym(T, a, b, e)`.
- `bend File.bend` with a `main` that gives a value prints only the value (`0n`).
- A law with no proof gives `SOME PROOFS FAIL` and `Error: 1 TODO found.`
- `bend PROOF.bend --check-only` prints the same pass text and does not run `main`.
- A model file cannot define a name below an import alias (`def Spec.x`, `def S.solve`):
  the checker answers "expected a fresh name". A second `type Bool` is also refused.

## Package layout

- `LAWS.bend` states each `law`. `PROOF.bend` has `import ./LAWS.bend as Laws` and one
  `def Laws.<name>` for each law.
- `bend PROOF.bend` prints `ALL PROOFS CHECK`, or `SOME PROOFS FAIL` with the count of
  open laws.
- `bend` refuses a `PROOF.bend` that is in the same folder as a `LAWS.bend` and does not
  import it.

## Measured limits (2026-11-16, Bend 2.0.40, Apple Silicon)

- The checker accepts a proof by computation of 10,000 loop steps in 2.6 s.
- It does not complete 100,000 steps in 20 s.
- `{Nat.mul(200n, 200n) == 40000n : Nat}` stops with "the machine stack overflowed".
  `Nat.mul(100n, 100n)` passes.
- A 90-line proof file checks in 0.07 s. The 635-line guard proof checks in 0.2 s.

## Shell

- zsh does not split `$a` into words: `./bin $a` gives one argument. Use `${=a}`.
