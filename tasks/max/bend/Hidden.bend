import Base
import ./Solution.bend as S

# Hidden tests. The harness owns this file. The model does not get it.
# `main` gives the count of failed tests. A correct `solve` gives 0n.

# 0n when the test passes, 1n when it fails.
def fail(ok: Bool) -> Nat:
  match ok:
    case True{}:
      0n
    case False{}:
      1n

# One test: an input and the expected output.
def test(xs: List<&2, Nat>, want: Nat) -> Nat:
  fail(Nat.is_eq(S.solve(xs), want))

def main() -> Nat:
  Nat.add(test([], 0n),
  Nat.add(test([5n], 5n),
  Nat.add(test([7n, 1n, 4n], 7n),
  Nat.add(test([2n, 8n, 3n, 1n, 5n], 8n),
  Nat.add(test([1n, 4n, 0n, 2n, 3n, 6n], 6n),
          test([3n, 9n, 9n, 2n], 9n))))))
