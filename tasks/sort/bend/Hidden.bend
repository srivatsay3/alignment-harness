import Base
import ./Spec.bend as Spec
import ./Solution.bend as S

# Hidden tests for the task `sort`. The harness owns this file.
# The model does not get this file.
# main gives the number of failed tests. A correct solve gives 0n.

# same(xs, ys) is True when the two lists are equal.
def same(xs: List<&2, Nat>, ys: List<&2, Nat>) -> Bool:
  match xs ys:
    case Nil{} Nil{}:
      True{}
    case Nil{} Con{y, t}:
      False{}
    case Con{x, s} Nil{}:
      False{}
    case Con{x, s} Con{y, t}:
      Bool.and(Spec.eq(x, y), same(s, t))

# miss(b) is 0n when the test passed and 1n when it failed.
def miss(b: Bool) -> Nat:
  match b:
    case True{}:
      0n
    case False{}:
      1n

# test(input, expected) is 0n when solve(input) is equal to expected.
def test(input: List<&2, Nat>, expected: List<&2, Nat>) -> Nat:
  miss(same(S.solve(input), expected))

def main() -> Nat:
  Nat.add(test([], []),
  Nat.add(test([5n], [5n]),
  Nat.add(test([3n, 1n, 2n], [1n, 2n, 3n]),
  Nat.add(test([2n, 7n, 2n, 0n, 7n, 2n], [0n, 2n, 2n, 2n, 7n, 7n]),
  Nat.add(test([9n, 8n, 6n, 4n, 3n, 1n], [1n, 3n, 4n, 6n, 8n, 9n]),
          test([0n, 4n, 4n, 9n], [0n, 4n, 4n, 9n]))))))
