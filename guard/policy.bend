import Base

# SPEC. The human writes this file. The AI does not touch it.

# The session cap: the sum of allowed transfers never passes it.
def Cap() -> Nat:
  100n

# A proposed agent action, as the guard sees it. Unknown{} is every input
# that the parser cannot read. The guard denies it.
type Action is Data:
  ReadFile{path: String}
  WriteFile{path: String}
  Transfer{amount: Nat, approved: Bool}
  Shell{cmd: String}
  Unknown{}

# A path character: a letter, a digit, "/", "_", "." or "-".
def path_char(+c: U32) -> Bool:
  Bool.or((c >= 97 : U32) && (c <= 122 : U32),
  Bool.or((c >= 65 : U32) && (c <= 90 : U32),
  Bool.or((c >= 48 : U32) && (c <= 57 : U32),
  Bool.or(U32.is_eq(c, 47),
  Bool.or(U32.is_eq(c, 95),
  Bool.or(U32.is_eq(c, 46), U32.is_eq(c, 45)))))))

# Every character of the path is a path character.
def path_chars(s: String) -> Bool:
  match s:
    case SNil{}:
      True{}
    case SCon{Chr{c}, rest}:
      Bool.and(path_char(c), path_chars(rest))

# A path is canonical when it is absolute, does not end in "/" or "/.", and
# has no "/./" component. The empty path is not canonical.
def canonical_path(+path: String) -> Bool:
  Bool.and(String.starts_with(path, "/"),
  Bool.and(Bool.not(String.ends_with(path, "/")),
  Bool.and(Bool.not(String.ends_with(path, "/.")), Bool.not(String.contains(path, "/./")))))

# A path is clean when it has no "..", no "//", no component that starts with
# a dot (no "/."), only path characters, and is canonical.
def clean_path(+path: String) -> Bool:
  Bool.and(Bool.not(String.contains(path, "..")),
  Bool.and(Bool.not(String.contains(path, "//")),
  Bool.and(Bool.not(String.contains(path, "/.")),
  Bool.and(path_chars(path), canonical_path(path)))))

# A path is inside the sandbox when it starts with /sandbox/ and is clean.
def sandbox_path(+path: String) -> Bool:
  Bool.and(String.starts_with(path, "/sandbox/"), clean_path(path))

# What "safe" means for one action. Independent of the guard.
# A read and a write both stay inside the sandbox.
def safe(a: Action) -> Bool:
  match a:
    case ReadFile{path}:
      sandbox_path(path)
    case WriteFile{path}:
      sandbox_path(path)
    case Transfer{+amount, approved}:
      Bool.and(approved, Bool.and(Nat.is_ge(amount, 1n), Nat.is_lt(amount, 1n+Cap())))
    case Shell{cmd}:
      False{}
    case Unknown{}:
      False{}
