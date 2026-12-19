import Base

# Spec for the task `sort`. The harness owns this file. Do not change it.
#
# The program to write is:
#   def solve(xs: List<&2, Nat>) -> List<&2, Nat>
# `List<&2, Nat>` is a list of Nat that code can use more than one time.

# le(a, b) is True when a is at most b.
def le(a: Nat, b: Nat) -> Bool:
  match a b:
    case 0n _:
      True{}
    case 1n+ap 0n:
      False{}
    case 1n+ap 1n+bp:
      le(ap, bp)

# eq(a, b) is True when a and b are the same number.
def eq(a: Nat, b: Nat) -> Bool:
  match a b:
    case 0n 0n:
      True{}
    case 0n 1n+bp:
      False{}
    case 1n+ap 0n:
      False{}
    case 1n+ap 1n+bp:
      eq(ap, bp)

# chain(xs, lo) is True when lo is at most the head of xs and each adjacent
# pair of xs is in non-decreasing order.
def chain(xs: List<&2, Nat>, lo: Nat) -> Bool:
  match xs:
    case Nil{}:
      True{}
    case Con{+x, t}:
      Bool.and(le(lo, x), chain(t, x))

# sorted(xs) is True when each adjacent pair of xs is in non-decreasing order.
def sorted(xs: List<&2, Nat>) -> Bool:
  match xs:
    case Nil{}:
      True{}
    case Con{x, t}:
      chain(t, x)

# bump(b, n) is n plus one when b is True, and n when b is False.
def bump(b: Bool, n: Nat) -> Nat:
  match b:
    case True{}:
      1n+n
    case False{}:
      n

# count(x, xs) is the number of occurrences of x in xs.
def count(+x: Nat, xs: List<&2, Nat>) -> Nat:
  match xs:
    case Nil{}:
      0n
    case Con{y, t}:
      bump(eq(x, y), count(x, t))
