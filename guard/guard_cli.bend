import Base
import ./policy.bend as P
import ./guard.bend as G

# IO wrapper. Outside the proof: the verdict runs on policy, guard and PROOF.
#   ./guard_cli transfer 50 yes      one action: prints verdict TAB canonical action
#   ./guard_cli --trace actions.txt  one action per line: prints verdict TAB canonical
#                                    action TAB raw line, then the total
# An executor consumes the canonical action. It never re-parses the raw line.

def show(v: Bool) -> String:
  match v:
    case True{}:
      "allow"
    case False{}:
      "deny"

# A reusable word list as the affine list that parse takes.
def relax(xs: List<&2, String>) -> List<String>:
  match xs:
    case Nil{}:
      Nil{}
    case Con{x, rest}:
      x <> relax(rest)

# One line's verdict and canonical action, then the new total.
def report(line: String, canon: String, p: Nat & Bool) -> IO(Nat):
  (t, v) = p
  do IO<Nat>:
    IO.print(show(v) ++ "\t" ++ canon ++ "\t" ++ line)
    return t

def run_action(line: String, +a: P.Action, total: Nat) -> IO(Nat):
  report(line, G.render(a), G.step(total, a))

def step_line(empty: Bool, +line: String, total: Nat) -> IO(Nat):
  match empty:
    case True{}:
      IO.pure(Nat, total)
    case False{}:
      run_action(line, G.parse(relax(String.split(line, ' '))), total)

def trace_lines(lines: List<&2, String>, total: Nat) -> IO(Nat):
  match lines:
    case Nil{}:
      IO.pure(Nat, total)
    case Con{+line, rest}:
      do IO<Nat>:
        t : Nat <- step_line(String.is_empty(line), line, total)
        trace_lines(rest, t)

def unwrap(r: Result<&1, &1, U32 & String, String>) -> IO(String):
  match r:
    case Done{text}:
      IO.pure(String, text)
    case Fail{e}:
      (code, msg) = e
      IO.die(String, code, msg)

def close_then(pr: File & Result<&1, &1, U32 & String, String>) -> IO(String):
  (f, r) = pr
  do IO<String>:
    File.close(f)
    unwrap(r)

def read_text(path: String) -> IO(String):
  do IO<String>:
    f : File <- IO.try(File, File.open(path, "r"))
    pr : File & Result<&1, &1, U32 & String, String> <- File.read(f, 1048576)
    close_then(pr)

def verdict_line(+a: P.Action) -> String:
  show(G.allow(a)) ++ "\t" ++ G.render(a)

def usage() -> IO(Unit):
  IO.print("usage: guard_cli <action words> | guard_cli --trace <file>\noutput: verdict TAB canonical action [TAB raw line]")

def go(args: List<String>) -> IO(Unit):
  match args:
    case Con{prog, Con{"--trace", Con{path, Nil{}}}}:
      do IO<Unit>:
        text : String <- read_text(path)
        total : Nat <- trace_lines(String.lines(text), 0n)
        IO.print("total\t" ++ Nat.show(total))
    case Con{prog, Nil{}}:
      usage()
    case Con{prog, words}:
      IO.print(verdict_line(G.parse(words)))
    case Nil{}:
      usage()

def main() -> IO(Unit):
  do IO<Unit>:
    args : List<String> <- IO.args
    go(args)
