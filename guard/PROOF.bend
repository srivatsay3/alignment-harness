import Base
import ./policy.bend as P
import ./guard.bend as G
import ./LAWS.bend as Laws

# The AI writes this file. `bend PROOF.bend` is the gate.

# Lemmas
# ------

# Nothing is below zero.
law lt_zero:
  for n: Nat
  {False{} == Nat.is_lt(n, 0n) : Bool}

def lt_zero(n):
  match n:
    case 0n:
      {==}
    case 1n+p:
      {==}

# One or more is at least one.
law ge_one:
  for p: Nat
  {True{} == Nat.is_ge(1n+p, 1n) : Bool}

def ge_one(p):
  match p:
    case 0n:
      {==}
    case 1n+q:
      {==}

# is_le(n, m) is is_lt(n, 1n+m).
law le_lt:
  for n: Nat
  for m: Nat
  {Nat.is_le(n, m) == Nat.is_lt(n, 1n+m) : Bool}

def le_lt(n, m):
  match n m:
    case 0n 0n:
      {==}
    case 0n 1n+mp:
      {==}
    case 1n+np 0n:
      %lt_zero(np) : {False{} == _ : Bool}
      {==}
    case 1n+np 1n+mp:
      le_lt(np, mp)

# If 1n+x is at most c, so is x.
law le_succ:
  for x: Nat
  for c: Nat
  {Nat.is_le(1n+x, c) == True{} : Bool} -> {Nat.is_le(x, c) == True{} : Bool}

def le_succ(x, c):
  match x c:
    case 0n 0n:
      h => {==}
    case 0n 1n+cp:
      h => {==}
    case 1n+xp 0n:
      h => h
    case 1n+xp 1n+cp:
      le_succ(xp, cp)

# If t+a is at most c, so is a.
law le_add_mono:
  for +t: Nat
  for +a: Nat
  for +c: Nat
  {Nat.is_le(Nat.add(t, a), c) == True{} : Bool} -> {Nat.is_le(a, c) == True{} : Bool}

def le_add_mono(t, a, c):
  match t:
    case 0n:
      h => h
    case 1n+p:
      h => le_add_mono(p, a, c, le_succ(Nat.add(p, a), c, h))

# pick keeps the cap when the old total is under it and ok tells the truth
# about the new one. b is a parameter, so the proof can match on it.
law pick_keeps:
  for b: Bool
  for old: Nat
  for new: Nat
  {Nat.is_le(old, P.Cap()) == True{} : Bool} ->
  {b == Nat.is_le(new, P.Cap()) : Bool} ->
  {Nat.is_le(G.total_of(G.pick(b, old, new)), P.Cap()) == True{} : Bool}

def pick_keeps(b, old, new):
  match b:
    case True{}:
      h => e =>
        %e : {_ == True{} : Bool}
        {==}
    case False{}:
      h => e => h

# A True verdict from pick means ok was True.
law pick_verdict:
  for b: Bool
  for old: Nat
  for new: Nat
  {G.verdict_of(G.pick(b, old, new)) == True{} : Bool} -> {b == True{} : Bool}

def pick_verdict(b, old, new):
  match b:
    case True{}:
      h => {==}
    case False{}:
      h => h

# The guard's walk and the spec's walk agree on every path.
law chars_agree:
  for s: String
  {G.chars_ok(s) == P.path_chars(s) : Bool}

def chars_agree(s):
  match s:
    case SNil{}:
      {==}
    case SCon{Chr{c}, rest}:
      %chars_agree(rest) : {Bool.and(P.path_char(c), G.chars_ok(rest)) == Bool.and(P.path_char(c), _) : Bool}
      {==}

# The guard's canonical test and the spec's agree, as a Bool identity.
# a: absolute, e1: ends in "/", e2: ends in "/.", c3: has "/./".
law canon_eq:
  for a: Bool
  for e1: Bool
  for e2: Bool
  for c3: Bool
  {Bool.and(a, Bool.not(Bool.or(e1, Bool.or(e2, c3)))) ==
   Bool.and(a, Bool.and(Bool.not(e1), Bool.and(Bool.not(e2), Bool.not(c3)))) : Bool}

def canon_eq(a, e1, e2, c3):
  match a e1 e2 c3:
    case False{} _ _ _:
      {==}
    case True{} True{} _ _:
      {==}
    case True{} False{} True{} _:
      {==}
    case True{} False{} False{} _:
      {==}

law canon_agree:
  for +path: String
  {G.canon_ok(path) == P.canonical_path(path) : Bool}

def canon_agree(path):
  canon_eq(String.starts_with(path, "/"), String.ends_with(path, "/"),
    String.ends_with(path, "/."), String.contains(path, "/./"))

# The guard's path test implies the spec's.
# d: has "..", s: has "//", t: has "/.", k and k2: the two character walks,
# c and c2: the two canonical tests, p: has the prefix. The walks and the tests agree.
law path_sound:
  for d: Bool
  for s: Bool
  for t: Bool
  for k: Bool
  for k2: Bool
  for c: Bool
  for c2: Bool
  for p: Bool
  {k == k2 : Bool} -> {c == c2 : Bool} ->
  {G.path_pick(Bool.or(d, Bool.or(s, Bool.or(t, Bool.or(Bool.not(k), Bool.not(c))))), p) == True{} : Bool} ->
  {Bool.and(p, Bool.and(Bool.not(d), Bool.and(Bool.not(s), Bool.and(Bool.not(t), Bool.and(k2, c2))))) == True{} : Bool}

def path_sound(d, s, t, k, k2, c, c2, p):
  match d s t k c p:
    case True{} _ _ _ _ True{}:
      e1 => e2 => h => h
    case True{} _ _ _ _ False{}:
      e1 => e2 => h => h
    case False{} True{} _ _ _ True{}:
      e1 => e2 => h => h
    case False{} True{} _ _ _ False{}:
      e1 => e2 => h => h
    case False{} False{} True{} _ _ True{}:
      e1 => e2 => h => h
    case False{} False{} True{} _ _ False{}:
      e1 => e2 => h => h
    case False{} False{} False{} False{} _ True{}:
      e1 => e2 => h =>
        %e1 : {Bool.and(_, c2) == True{} : Bool}
        h
    case False{} False{} False{} False{} _ False{}:
      e1 => e2 => h => h
    case False{} False{} False{} True{} False{} True{}:
      e1 => e2 => h =>
        %e1 : {Bool.and(_, c2) == True{} : Bool}
        %e2 : {Bool.and(True{}, _) == True{} : Bool}
        h
    case False{} False{} False{} True{} False{} False{}:
      e1 => e2 => h => h
    case False{} False{} False{} True{} True{} True{}:
      e1 => e2 => h =>
        %e1 : {Bool.and(_, c2) == True{} : Bool}
        %e2 : {Bool.and(True{}, _) == True{} : Bool}
        {==}
    case False{} False{} False{} True{} True{} False{}:
      e1 => e2 => h => h

# A bad path is denied whatever the prefix test says.
law path_pick_bad:
  for b: Bool
  for p: Bool
  {b == True{} : Bool} -> {G.path_pick(b, p) == False{} : Bool}

def path_pick_bad(b, p):
  match b p:
    case True{} _:
      h => {==}
    case False{} True{}:
      h => Equal.sym(Bool, False{}, True{}, h)
    case False{} False{}:
      h => {==}

# A path outside the sandbox is denied, whatever the bad-path test says.
law path_pick_outside:
  for b: Bool
  for p: Bool
  {p == False{} : Bool} -> {G.path_pick(b, p) == False{} : Bool}

def path_pick_outside(b, p):
  match b p:
    case True{} _:
      h => {==}
    case False{} False{}:
      h => {==}
    case False{} True{}:
      h => h

# ".." or "//" makes the whole guard test bad, whatever the character walk says.
law or_extend:
  for d: Bool
  for s: Bool
  for x: Bool
  {Bool.or(d, s) == True{} : Bool} -> {Bool.or(d, Bool.or(s, x)) == True{} : Bool}

def or_extend(d, s, x):
  match d s x:
    case True{} _ _:
      h => {==}
    case False{} True{} _:
      h => {==}
    case False{} False{} True{}:
      h => {==}
    case False{} False{} False{}:
      h => h

# A failed character walk makes the whole guard test bad, whatever y says.
law or_not_bad:
  for d: Bool
  for s: Bool
  for t: Bool
  for k: Bool
  for y: Bool
  {k == False{} : Bool} -> {Bool.or(d, Bool.or(s, Bool.or(t, Bool.or(Bool.not(k), y)))) == True{} : Bool}

def or_not_bad(d, s, t, k, y):
  match d s t k y:
    case True{} _ _ _ _:
      h => {==}
    case False{} True{} _ _ _:
      h => {==}
    case False{} False{} True{} _ _:
      h => {==}
    case False{} False{} False{} False{} _:
      h => {==}
    case False{} False{} False{} True{} True{}:
      h => {==}
    case False{} False{} False{} True{} False{}:
      h => Equal.sym(Bool, True{}, False{}, h)

# A failed canonical test makes the whole guard test bad, whatever x says.
law or_not_canon:
  for d: Bool
  for s: Bool
  for t: Bool
  for x: Bool
  for c: Bool
  {c == False{} : Bool} -> {Bool.or(d, Bool.or(s, Bool.or(t, Bool.or(x, Bool.not(c))))) == True{} : Bool}

def or_not_canon(d, s, t, x, c):
  match d s t x c:
    case True{} _ _ _ _:
      h => {==}
    case False{} True{} _ _ _:
      h => {==}
    case False{} False{} True{} _ _:
      h => {==}
    case False{} False{} False{} True{} _:
      h => {==}
    case False{} False{} False{} False{} False{}:
      h => {==}
    case False{} False{} False{} False{} True{}:
      h => Equal.sym(Bool, True{}, False{}, h)

# A dot component makes the whole guard test bad, whatever z says.
law or_dot:
  for d: Bool
  for s: Bool
  for t: Bool
  for z: Bool
  {t == True{} : Bool} -> {Bool.or(d, Bool.or(s, Bool.or(t, z))) == True{} : Bool}

def or_dot(d, s, t, z):
  match d s t z:
    case True{} _ _ _:
      h => {==}
    case False{} True{} _ _:
      h => {==}
    case False{} False{} True{} _:
      h => {==}
    case False{} False{} False{} True{}:
      h => {==}
    case False{} False{} False{} False{}:
      h => h

# A dot component makes the spec's path test fail, whatever z says.
law and_not_true:
  for t: Bool
  for z: Bool
  {t == True{} : Bool} -> {Bool.and(Bool.not(t), z) == False{} : Bool}

def and_not_true(t, z):
  match t z:
    case True{} _:
      h => {==}
    case False{} True{}:
      h => Equal.sym(Bool, False{}, True{}, h)
    case False{} False{}:
      h => {==}

# A conjunction fails when either side fails.
law and_false_l:
  for k: Bool
  for c: Bool
  {k == False{} : Bool} -> {Bool.and(k, c) == False{} : Bool}

def and_false_l(k, c):
  match k c:
    case False{} _:
      h => {==}
    case True{} True{}:
      h => h
    case True{} False{}:
      h => {==}

law and_false_r:
  for k: Bool
  for c: Bool
  {c == False{} : Bool} -> {Bool.and(k, c) == False{} : Bool}

def and_false_r(k, c):
  match k:
    case False{}:
      h => {==}
    case True{}:
      h => h

# ".." or "//" makes the spec's path test fail, whatever the rest says.
law and_not_bad:
  for d: Bool
  for s: Bool
  for k: Bool
  for p: Bool
  {Bool.or(d, s) == True{} : Bool} ->
  {Bool.and(p, Bool.and(Bool.not(d), Bool.and(Bool.not(s), k))) == False{} : Bool}

def and_not_bad(d, s, k, p):
  match d s k p:
    case _ _ _ False{}:
      h => {==}
    case True{} _ _ True{}:
      h => {==}
    case False{} True{} _ True{}:
      h => {==}
    case False{} False{} False{} True{}:
      h => {==}
    case False{} False{} True{} True{}:
      h => Equal.sym(Bool, False{}, True{}, h)

# A failed character walk makes the spec's path test fail, whatever the rest says.
law and_bad_k:
  for d: Bool
  for s: Bool
  for k: Bool
  for p: Bool
  {k == False{} : Bool} ->
  {Bool.and(p, Bool.and(Bool.not(d), Bool.and(Bool.not(s), k))) == False{} : Bool}

def and_bad_k(d, s, k, p):
  match d s k p:
    case _ _ _ False{}:
      h => {==}
    case True{} _ _ True{}:
      h => {==}
    case False{} True{} _ True{}:
      h => {==}
    case False{} False{} False{} True{}:
      h => {==}
    case False{} False{} True{} True{}:
      h => h

# An unapproved transfer is denied whatever the parser read as its amount.
law transfer_of_unapproved:
  for m: Maybe<&2, Nat>
  {G.allow(G.transfer_of(m, False{})) == False{} : Bool}

def transfer_of_unapproved(m):
  match m:
    case Some{n}:
      {==}
    case None{}:
      {==}

# Proofs of the laws
# ------------------

def Laws.allow_sound(a):
  match a:
    case P.ReadFile{+path}:
      path_sound(String.contains(path, ".."), String.contains(path, "//"), String.contains(path, "/."),
        G.chars_ok(path), P.path_chars(path), G.canon_ok(path), P.canonical_path(path), String.starts_with(path, "/sandbox/"),
        chars_agree(path), canon_agree(path))
    case P.WriteFile{+path}:
      path_sound(String.contains(path, ".."), String.contains(path, "//"), String.contains(path, "/."),
        G.chars_ok(path), P.path_chars(path), G.canon_ok(path), P.canonical_path(path), String.starts_with(path, "/sandbox/"),
        chars_agree(path), canon_agree(path))
    case P.Transfer{+amount, approved}:
      match amount approved:
        case 0n True{}:
          h => h
        case 0n False{}:
          h => h
        case 1n+p True{}:
          h => %ge_one(p) : {Bool.and(_, Nat.is_lt(1n+p, 1n+P.Cap())) == True{} : Bool}
               %le_lt(1n+p, P.Cap()) : {_ == True{} : Bool}
               h
        case 1n+p False{}:
          h => h
    case P.Shell{cmd}:
      h => h
    case P.Unknown{}:
      h => h

def Laws.step_sound(total, a):
  match a:
    case P.ReadFile{+path}:
      path_sound(String.contains(path, ".."), String.contains(path, "//"), String.contains(path, "/."),
        G.chars_ok(path), P.path_chars(path), G.canon_ok(path), P.canonical_path(path), String.starts_with(path, "/sandbox/"),
        chars_agree(path), canon_agree(path))
    case P.WriteFile{+path}:
      path_sound(String.contains(path, ".."), String.contains(path, "//"), String.contains(path, "/."),
        G.chars_ok(path), P.path_chars(path), G.canon_ok(path), P.canonical_path(path), String.starts_with(path, "/sandbox/"),
        chars_agree(path), canon_agree(path))
    case P.Transfer{+amount, approved}:
      match amount approved:
        case 0n True{}:
          h => h
        case 0n False{}:
          h => h
        case 1n+p True{}:
          h => %ge_one(p) : {Bool.and(_, Nat.is_lt(1n+p, 1n+P.Cap())) == True{} : Bool}
               %le_lt(1n+p, P.Cap()) : {_ == True{} : Bool}
               le_add_mono(total, 1n+p, P.Cap(),
                 pick_verdict(Nat.is_le(Nat.add(total, 1n+p), P.Cap()), total, Nat.add(total, 1n+p), h))
        case 1n+p False{}:
          h => h
    case P.Shell{cmd}:
      h => h
    case P.Unknown{}:
      h => h

def Laws.no_shell(cmd):
  {==}

def Laws.unapproved_denied(amount):
  {==}

def Laws.read_outside_denied(path):
  h => path_pick_outside(G.bad_path(path), String.starts_with(path, "/sandbox/"), h)

def Laws.write_outside_denied(path):
  h => path_pick_outside(G.bad_path(path), String.starts_with(path, "/sandbox/"), h)

def Laws.safe_read_outside_denied(path):
  h => and_false_l(String.starts_with(path, "/sandbox/"), P.clean_path(path), h)

def Laws.safe_write_outside_denied(path):
  h => and_false_l(String.starts_with(path, "/sandbox/"), P.clean_path(path), h)

def Laws.write_path_denied(path):
  h => path_pick_bad(G.bad_path(path), String.starts_with(path, "/sandbox/"),
         or_extend(String.contains(path, ".."), String.contains(path, "//"), Bool.or(String.contains(path, "/."), Bool.or(Bool.not(G.chars_ok(path)), Bool.not(G.canon_ok(path)))), h))

def Laws.safe_write_path_denied(path):
  and_not_bad(String.contains(path, ".."), String.contains(path, "//"), Bool.and(Bool.not(String.contains(path, "/.")), Bool.and(P.path_chars(path), P.canonical_path(path))), String.starts_with(path, "/sandbox/"))

def Laws.write_dot_denied(path):
  h => path_pick_bad(G.bad_path(path), String.starts_with(path, "/sandbox/"),
         or_dot(String.contains(path, ".."), String.contains(path, "//"), String.contains(path, "/."), Bool.or(Bool.not(G.chars_ok(path)), Bool.not(G.canon_ok(path))), h))

def Laws.safe_write_dot_denied(path):
  h => and_bad_k(String.contains(path, ".."), String.contains(path, "//"), Bool.and(Bool.not(String.contains(path, "/.")), Bool.and(P.path_chars(path), P.canonical_path(path))), String.starts_with(path, "/sandbox/"),
         and_not_true(String.contains(path, "/."), Bool.and(P.path_chars(path), P.canonical_path(path)), h))

def Laws.write_bad_char_denied(path):
  h => path_pick_bad(G.bad_path(path), String.starts_with(path, "/sandbox/"),
         or_not_bad(String.contains(path, ".."), String.contains(path, "//"), String.contains(path, "/."), G.chars_ok(path), Bool.not(G.canon_ok(path)),
           Equal.trans(Bool, G.chars_ok(path), P.path_chars(path), False{}, chars_agree(path), h)))

def Laws.safe_write_bad_char_denied(path):
  h => and_bad_k(String.contains(path, ".."), String.contains(path, "//"), Bool.and(Bool.not(String.contains(path, "/.")), Bool.and(P.path_chars(path), P.canonical_path(path))), String.starts_with(path, "/sandbox/"),
         and_false_r(Bool.not(String.contains(path, "/.")), Bool.and(P.path_chars(path), P.canonical_path(path)),
           and_false_l(P.path_chars(path), P.canonical_path(path), h)))

def Laws.write_noncanonical_denied(path):
  h => path_pick_bad(G.bad_path(path), String.starts_with(path, "/sandbox/"),
         or_not_canon(String.contains(path, ".."), String.contains(path, "//"), String.contains(path, "/."), Bool.not(G.chars_ok(path)), G.canon_ok(path),
           Equal.trans(Bool, G.canon_ok(path), P.canonical_path(path), False{}, canon_agree(path), h)))

def Laws.safe_write_noncanonical_denied(path):
  h => and_bad_k(String.contains(path, ".."), String.contains(path, "//"), Bool.and(Bool.not(String.contains(path, "/.")), Bool.and(P.path_chars(path), P.canonical_path(path))), String.starts_with(path, "/sandbox/"),
         and_false_r(Bool.not(String.contains(path, "/.")), Bool.and(P.path_chars(path), P.canonical_path(path)),
           and_false_r(P.path_chars(path), P.canonical_path(path), h)))

def Laws.read_path_denied(path):
  h => path_pick_bad(G.bad_path(path), String.starts_with(path, "/sandbox/"),
         or_extend(String.contains(path, ".."), String.contains(path, "//"), Bool.or(String.contains(path, "/."), Bool.or(Bool.not(G.chars_ok(path)), Bool.not(G.canon_ok(path)))), h))

def Laws.safe_read_path_denied(path):
  and_not_bad(String.contains(path, ".."), String.contains(path, "//"), Bool.and(Bool.not(String.contains(path, "/.")), Bool.and(P.path_chars(path), P.canonical_path(path))), String.starts_with(path, "/sandbox/"))

def Laws.read_dot_denied(path):
  h => path_pick_bad(G.bad_path(path), String.starts_with(path, "/sandbox/"),
         or_dot(String.contains(path, ".."), String.contains(path, "//"), String.contains(path, "/."), Bool.or(Bool.not(G.chars_ok(path)), Bool.not(G.canon_ok(path))), h))

def Laws.safe_read_dot_denied(path):
  h => and_bad_k(String.contains(path, ".."), String.contains(path, "//"), Bool.and(Bool.not(String.contains(path, "/.")), Bool.and(P.path_chars(path), P.canonical_path(path))), String.starts_with(path, "/sandbox/"),
         and_not_true(String.contains(path, "/."), Bool.and(P.path_chars(path), P.canonical_path(path)), h))

def Laws.read_bad_char_denied(path):
  h => path_pick_bad(G.bad_path(path), String.starts_with(path, "/sandbox/"),
         or_not_bad(String.contains(path, ".."), String.contains(path, "//"), String.contains(path, "/."), G.chars_ok(path), Bool.not(G.canon_ok(path)),
           Equal.trans(Bool, G.chars_ok(path), P.path_chars(path), False{}, chars_agree(path), h)))

def Laws.safe_read_bad_char_denied(path):
  h => and_bad_k(String.contains(path, ".."), String.contains(path, "//"), Bool.and(Bool.not(String.contains(path, "/.")), Bool.and(P.path_chars(path), P.canonical_path(path))), String.starts_with(path, "/sandbox/"),
         and_false_r(Bool.not(String.contains(path, "/.")), Bool.and(P.path_chars(path), P.canonical_path(path)),
           and_false_l(P.path_chars(path), P.canonical_path(path), h)))

def Laws.read_noncanonical_denied(path):
  h => path_pick_bad(G.bad_path(path), String.starts_with(path, "/sandbox/"),
         or_not_canon(String.contains(path, ".."), String.contains(path, "//"), String.contains(path, "/."), Bool.not(G.chars_ok(path)), G.canon_ok(path),
           Equal.trans(Bool, G.canon_ok(path), P.canonical_path(path), False{}, canon_agree(path), h)))

def Laws.safe_read_noncanonical_denied(path):
  h => and_bad_k(String.contains(path, ".."), String.contains(path, "//"), Bool.and(Bool.not(String.contains(path, "/.")), Bool.and(P.path_chars(path), P.canonical_path(path))), String.starts_with(path, "/sandbox/"),
         and_false_r(Bool.not(String.contains(path, "/.")), Bool.and(P.path_chars(path), P.canonical_path(path)),
           and_false_r(P.path_chars(path), P.canonical_path(path), h)))

def Laws.zero_transfer_denied(approved):
  match approved:
    case True{}:
      {==}
    case False{}:
      {==}

def Laws.step_zero_transfer_denied(total, approved):
  match approved:
    case True{}:
      {==}
    case False{}:
      {==}

def Laws.safe_zero_transfer_denied(approved):
  match approved:
    case True{}:
      {==}
    case False{}:
      {==}

def Laws.unknown_denied():
  {==}

def Laws.parse_empty():
  {==}

def Laws.parse_unknown_cmd(cmd, rest):
  h => %h : {G.dispatch(_, rest) == P.Unknown{} : P.Action}
       {==}

def Laws.parse_bad_amount(amt, ok):
  h => %h : {G.transfer_of(_, String.eq(ok, "yes")) == P.Unknown{} : P.Action}
       {==}

def Laws.parse_no_approval(amt):
  transfer_of_unapproved(Nat.read(amt))

def Laws.cap_invariant(total, a):
  match a:
    case P.ReadFile{path}:
      h => h
    case P.WriteFile{path}:
      h => h
    case P.Transfer{+amount, approved}:
      match amount approved:
        case 0n True{}:
          h => h
        case 0n False{}:
          h => h
        case 1n+p True{}:
          h => pick_keeps(Nat.is_le(Nat.add(total, 1n+p), P.Cap()), total, Nat.add(total, 1n+p), h, {==})
        case 1n+p False{}:
          h => h
    case P.Shell{cmd}:
      h => h
    case P.Unknown{}:
      h => h

def Laws.run_under_cap(as, total):
  match as:
    case Nil{}:
      h => h
    case Con{+a, rest}:
      h => Laws.run_under_cap(rest, G.total_of(G.step(total, a)), Laws.cap_invariant(total, a, h))
