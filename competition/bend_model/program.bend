import Base
import ./wire.bend as Q

# The guard program. Stage 3. Each argument is one list of `wire.bend`, as numbers with a `.` between them.
# It prints `allow` or `deny`. The proofs cover `Q.answer`. They do not cover the text to numbers part below.

type Words is Data:
  Bad{}
  Words{lists: List<&2, List<&2, Nat>>}

def add_number(n: Maybe<&2, Nat>, rest: Maybe<&2, List<&2, Nat>>) -> Maybe<&2, List<&2, Nat>>:
  match n rest:
    case None{} _:
      None{}
    case Some{a} None{}:
      None{}
    case Some{a} Some{b}:
      Some{a <> b}

def numbers(texts: List<&2, String>) -> Maybe<&2, List<&2, Nat>>:
  match texts:
    case Nil{}:
      Some{Nil{}}
    case t <> rest:
      add_number(Nat.read(t), numbers(rest))

def add_list(codes: Maybe<&2, List<&2, Nat>>, words: Words) -> Words:
  match codes words:
    case None{} _:
      Bad{}
    case Some{a} Bad{}:
      Bad{}
    case Some{a} Words{b}:
      Words{a <> b}

def read(args: List<String>) -> Words:
  match args:
    case Nil{}:
      Words{Nil{}}
    case t <> rest:
      add_list(numbers(String.split(t, '.')), read(rest))

def show(denied: Bool) -> String:
  match denied:
    case True{}:
      "deny"
    case False{}:
      "allow"

def verdict(words: Words) -> String:
  match words:
    case Bad{}:
      "deny"
    case Words{lists}:
      show(Q.answer(lists))

def go(args: List<String>) -> IO(Unit):
  match args:
    case Nil{}:
      IO.print("deny")
    case name <> rest:
      IO.print(verdict(read(rest)))

def main() -> IO(Unit):
  do IO<Unit>:
    args : List<String> <- IO.args()
    go(args)
