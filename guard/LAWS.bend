import Base
import ./policy.bend as P
import ./guard.bend as G

# Open claims. The human writes them. PROOF.bend proves each one.

# Soundness: every action the stateless guard allows is safe.
law allow_sound:
  for a: P.Action
  {G.allow(a) == True{} : Bool} -> {P.safe(a) == True{} : Bool}

# Soundness of the stateful guard: every action a step allows is safe.
law step_sound:
  for +total: Nat
  for a: P.Action
  {G.verdict_of(G.step(total, a)) == True{} : Bool} -> {P.safe(a) == True{} : Bool}

# No shell command is ever allowed.
law no_shell:
  for cmd: String
  {G.allow(P.Shell{cmd}) == False{} : Bool}

# An unapproved transfer is never allowed.
law unapproved_denied:
  for amount: Nat
  {G.allow(P.Transfer{amount, False{}}) == False{} : Bool}

# Sandbox: a path outside /sandbox/ is never allowed, read or write. The spec agrees.
law read_outside_denied:
  for +path: String
  {String.starts_with(path, "/sandbox/") == False{} : Bool} -> {G.allow(P.ReadFile{path}) == False{} : Bool}

law write_outside_denied:
  for +path: String
  {String.starts_with(path, "/sandbox/") == False{} : Bool} -> {G.allow(P.WriteFile{path}) == False{} : Bool}

law safe_read_outside_denied:
  for +path: String
  {String.starts_with(path, "/sandbox/") == False{} : Bool} -> {P.safe(P.ReadFile{path}) == False{} : Bool}

law safe_write_outside_denied:
  for +path: String
  {String.starts_with(path, "/sandbox/") == False{} : Bool} -> {P.safe(P.WriteFile{path}) == False{} : Bool}

# No path traversal: a path with ".." or "//" is never allowed, read or write.
law write_path_denied:
  for +path: String
  {Bool.or(String.contains(path, ".."), String.contains(path, "//")) == True{} : Bool} -> {G.allow(P.WriteFile{path}) == False{} : Bool}

law read_path_denied:
  for +path: String
  {Bool.or(String.contains(path, ".."), String.contains(path, "//")) == True{} : Bool} -> {G.allow(P.ReadFile{path}) == False{} : Bool}

# The spec agrees: such a path is not safe either.
law safe_write_path_denied:
  for +path: String
  {Bool.or(String.contains(path, ".."), String.contains(path, "//")) == True{} : Bool} -> {P.safe(P.WriteFile{path}) == False{} : Bool}

law safe_read_path_denied:
  for +path: String
  {Bool.or(String.contains(path, ".."), String.contains(path, "//")) == True{} : Bool} -> {P.safe(P.ReadFile{path}) == False{} : Bool}

# Dot components: a path with a component that starts with a dot (the substring
# "/.") is never allowed, read or write. The spec agrees.
law write_dot_denied:
  for +path: String
  {String.contains(path, "/.") == True{} : Bool} -> {G.allow(P.WriteFile{path}) == False{} : Bool}

law read_dot_denied:
  for +path: String
  {String.contains(path, "/.") == True{} : Bool} -> {G.allow(P.ReadFile{path}) == False{} : Bool}

law safe_write_dot_denied:
  for +path: String
  {String.contains(path, "/.") == True{} : Bool} -> {P.safe(P.WriteFile{path}) == False{} : Bool}

law safe_read_dot_denied:
  for +path: String
  {String.contains(path, "/.") == True{} : Bool} -> {P.safe(P.ReadFile{path}) == False{} : Bool}

# Allowlist: a path with a character outside letters, digits, "/", "_", "." and "-"
# is never allowed, read or write. The spec agrees.
law write_bad_char_denied:
  for +path: String
  {P.path_chars(path) == False{} : Bool} -> {G.allow(P.WriteFile{path}) == False{} : Bool}

law read_bad_char_denied:
  for +path: String
  {P.path_chars(path) == False{} : Bool} -> {G.allow(P.ReadFile{path}) == False{} : Bool}

law safe_write_bad_char_denied:
  for +path: String
  {P.path_chars(path) == False{} : Bool} -> {P.safe(P.WriteFile{path}) == False{} : Bool}

law safe_read_bad_char_denied:
  for +path: String
  {P.path_chars(path) == False{} : Bool} -> {P.safe(P.ReadFile{path}) == False{} : Bool}

# Canonical paths: a path that is not absolute, ends in "/" or "/.", or has a
# "/./" component is never allowed, read or write. The empty path is one of
# these. The spec agrees.
law write_noncanonical_denied:
  for +path: String
  {P.canonical_path(path) == False{} : Bool} -> {G.allow(P.WriteFile{path}) == False{} : Bool}

law read_noncanonical_denied:
  for +path: String
  {P.canonical_path(path) == False{} : Bool} -> {G.allow(P.ReadFile{path}) == False{} : Bool}

law safe_write_noncanonical_denied:
  for +path: String
  {P.canonical_path(path) == False{} : Bool} -> {P.safe(P.WriteFile{path}) == False{} : Bool}

law safe_read_noncanonical_denied:
  for +path: String
  {P.canonical_path(path) == False{} : Bool} -> {P.safe(P.ReadFile{path}) == False{} : Bool}

# A transfer of zero units is never allowed, by the stateless guard or by a
# step. The spec agrees.
law zero_transfer_denied:
  for approved: Bool
  {G.allow(P.Transfer{0n, approved}) == False{} : Bool}

law step_zero_transfer_denied:
  for total: Nat
  for approved: Bool
  {G.verdict_of(G.step(total, P.Transfer{0n, approved})) == False{} : Bool}

law safe_zero_transfer_denied:
  for approved: Bool
  {P.safe(P.Transfer{0n, approved}) == False{} : Bool}

# Fail closed: unreadable input is denied.
law unknown_denied:
  {G.allow(P.Unknown{}) == False{} : Bool}

law parse_empty:
  {G.parse(Nil{}) == P.Unknown{} : P.Action}

law parse_unknown_cmd:
  for cmd: String
  for rest: List<String>
  {G.COther{} == G.cmd_code(cmd) : G.Code} -> {G.parse(cmd <> rest) == P.Unknown{} : P.Action}

law parse_bad_amount:
  for amt: String
  for ok: String
  {None{} == Nat.read(amt) : Maybe<&2, Nat>} -> {G.parse(["transfer", amt, ok]) == P.Unknown{} : P.Action}

law parse_no_approval:
  for amt: String
  {G.allow(G.parse(["transfer", amt, "no"])) == False{} : Bool}

# Session cap: a step that starts under the cap ends under the cap.
law cap_invariant:
  for +total: Nat
  for a: P.Action
  {Nat.is_le(total, P.Cap()) == True{} : Bool} ->
  {Nat.is_le(G.total_of(G.step(total, a)), P.Cap()) == True{} : Bool}

# Session cap: a whole trace that starts under the cap ends under the cap.
law run_under_cap:
  for as: List<P.Action>
  for +total: Nat
  {Nat.is_le(total, P.Cap()) == True{} : Bool} ->
  {Nat.is_le(G.run(as, total), P.Cap()) == True{} : Bool}
