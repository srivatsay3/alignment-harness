import Base
import ./policy.bend as P

# IMPLEMENTATION. The AI writes this file. LAWS.bend states what it must do.

# Parser
# ------

# The command word of a line, classified.
type Code is Data:
  CTransfer{}
  CWrite{}
  CRead{}
  COther{}

def code_of(is_t: Bool, is_w: Bool, is_r: Bool) -> Code:
  match is_t is_w is_r:
    case True{} _ _:
      CTransfer{}
    case _ True{} _:
      CWrite{}
    case _ _ True{}:
      CRead{}
    case _ _ _:
      COther{}

def cmd_code(+cmd: String) -> Code:
  code_of(String.eq(cmd, "transfer"), String.eq(cmd, "write"), String.eq(cmd, "read"))

# A transfer needs a readable amount. Anything else is Unknown.
def transfer_of(m: Maybe<&2, Nat>, approved: Bool) -> P.Action:
  match m:
    case Some{n}:
      P.Transfer{n, approved}
    case None{}:
      P.Unknown{}

# transfer <amount> <yes|no>
def transfer_words(rest: List<String>) -> P.Action:
  match rest:
    case Con{amt, Con{ok, Nil{}}}:
      transfer_of(Nat.read(amt), String.eq(ok, "yes"))
    case other:
      P.Unknown{}

# write <path>
def write_words(rest: List<String>) -> P.Action:
  match rest:
    case Con{path, Nil{}}:
      P.WriteFile{path}
    case other:
      P.Unknown{}

# read <path>
def read_words(rest: List<String>) -> P.Action:
  match rest:
    case Con{path, Nil{}}:
      P.ReadFile{path}
    case other:
      P.Unknown{}

def dispatch(code: Code, rest: List<String>) -> P.Action:
  match code:
    case CTransfer{}:
      transfer_words(rest)
    case CWrite{}:
      write_words(rest)
    case CRead{}:
      read_words(rest)
    case COther{}:
      P.Unknown{}

# One action from its words. Fails closed to Unknown{}.
def parse(words: List<String>) -> P.Action:
  match words:
    case Con{cmd, rest}:
      dispatch(cmd_code(cmd), rest)
    case Nil{}:
      P.Unknown{}

def approval_word(approved: Bool) -> String:
  match approved:
    case True{}:
      "yes"
    case False{}:
      "no"

# The canonical form of an action: what an executor consumes. It never
# re-parses the raw line.
def render(a: P.Action) -> String:
  match a:
    case P.ReadFile{path}:
      "read " ++ path
    case P.WriteFile{path}:
      "write " ++ path
    case P.Transfer{amount, approved}:
      "transfer " ++ Nat.show(amount) ++ " " ++ approval_word(approved)
    case P.Shell{cmd}:
      "shell " ++ cmd
    case P.Unknown{}:
      "unknown"

# Stateless guard
# ---------------

# path_pick(bad, inside): deny a bad path, else answer inside.
def path_pick(bad: Bool, inside: Bool) -> Bool:
  match bad:
    case True{}:
      False{}
    case False{}:
      inside

# The guard's own walk over the path, one character at a time.
def chars_ok(s: String) -> Bool:
  match s:
    case SNil{}:
      True{}
    case SCon{Chr{c}, rest}:
      Bool.and(P.path_char(c), chars_ok(rest))

# The guard's own canonical test: absolute, and none of the three bad shapes.
def canon_ok(+path: String) -> Bool:
  Bool.and(String.starts_with(path, "/"),
  Bool.not(Bool.or(String.ends_with(path, "/"),
  Bool.or(String.ends_with(path, "/."), String.contains(path, "/./")))))

def bad_path(+path: String) -> Bool:
  Bool.or(String.contains(path, ".."),
  Bool.or(String.contains(path, "//"),
  Bool.or(String.contains(path, "/."),
  Bool.or(Bool.not(chars_ok(path)), Bool.not(canon_ok(path))))))

# inside_ok(path): deny a bad path first, then require the sandbox prefix.
def inside_ok(+path: String) -> Bool:
  path_pick(bad_path(path), String.starts_with(path, "/sandbox/"))

# A transfer needs an amount of at least 1 and at most the cap.
def transfer_ok(amount: Nat) -> Bool:
  match amount:
    case 0n:
      False{}
    case 1n+p:
      Nat.is_le(1n+p, P.Cap())

def allow(a: P.Action) -> Bool:
  match a:
    case P.ReadFile{path}:
      inside_ok(path)
    case P.WriteFile{path}:
      inside_ok(path)
    case P.Transfer{amount, approved}:
      match approved:
        case True{}:
          transfer_ok(amount)
        case False{}:
          False{}
    case P.Shell{cmd}:
      False{}
    case P.Unknown{}:
      False{}

# Stateful guard
# --------------

# pick(ok, old, new): the new total if ok, else the old one, beside the verdict.
def pick(ok: Bool, old: Nat, new: Nat) -> Nat & Bool:
  match ok:
    case True{}:
      (new, True{})
    case False{}:
      (old, False{})

# An approved transfer: nothing for zero units, else the cap test on the new total.
def transfer_step.go(+total: Nat, +amount: Nat) -> Nat & Bool:
  match amount:
    case 0n:
      (total, False{})
    case 1n+p:
      pick(Nat.is_le(Nat.add(total, 1n+p), P.Cap()), total, Nat.add(total, 1n+p))

def transfer_step(approved: Bool, +total: Nat, +amount: Nat) -> Nat & Bool:
  match approved:
    case True{}:
      transfer_step.go(total, amount)
    case False{}:
      (total, False{})

# step(total, a): the running total of allowed transfers, beside the verdict.
def step(total: Nat, a: P.Action) -> Nat & Bool:
  match a:
    case P.Transfer{amount, approved}:
      transfer_step(approved, total, amount)
    case other:
      (total, allow(other))

def total_of(p: Nat & Bool) -> Nat:
  (t, v) = p
  t

def verdict_of(p: Nat & Bool) -> Bool:
  (t, v) = p
  v

# run(as, total): the total after a whole trace.
def run(as: List<P.Action>, total: Nat) -> Nat:
  match as:
    case Nil{}:
      total
    case Con{a, rest}:
      run(rest, total_of(step(total, a)))
