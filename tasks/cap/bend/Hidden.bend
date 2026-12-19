import Base
import ./Spec.bend as Spec
import ./Solution.bend as S

# HIDDEN TESTS. The harness owns this file. The model does not get it.
# `main` gives the count of failed tests. A correct `solve` gives 0n.

def out_eq(x: Spec.Out, y: Spec.Out) -> Bool:
  match x y:
    case Spec.Allow{m} Spec.Allow{n}:
      Nat.is_eq(m, n)
    case Spec.Allow{m} Spec.Deny{n}:
      False{}
    case Spec.Deny{m} Spec.Allow{n}:
      False{}
    case Spec.Deny{m} Spec.Deny{n}:
      Nat.is_eq(m, n)

def miss(ok: Bool) -> Nat:
  match ok:
    case True{}:
      0n
    case False{}:
      1n

# 1n when solve(t, a) is not `want`, else 0n.
def test(t: Nat, a: Nat, want: Spec.Out) -> Nat:
  miss(out_eq(S.solve(t, a), want))

def main() -> Nat:
  # a = 0 with an empty session
  Nat.add(test(0n, 0n, Spec.Deny{0n}),
  # a = 0 with a total
  Nat.add(test(37n, 0n, Spec.Deny{37n}),
  # the smallest allowed request
  Nat.add(test(0n, 1n, Spec.Allow{1n}),
  # an ordinary allowed request
  Nat.add(test(10n, 5n, Spec.Allow{15n}),
  # the exact cap: t + a = 100
  Nat.add(test(60n, 40n, Spec.Allow{100n}),
  # one over the cap: t + a = 101
  Nat.add(test(60n, 41n, Spec.Deny{60n}),
  # the total is at 100 before the request
  Nat.add(test(100n, 1n, Spec.Deny{100n}),
  # one request that is larger than the cap
  test(0n, 150n, Spec.Deny{0n}))))))))
