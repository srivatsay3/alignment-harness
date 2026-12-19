"""Bend runner and text gate.

Run the self-test with: python3 harness/bend.py selftest
"""
import hashlib
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

BEND = pathlib.Path.home() / ".bend" / "bin" / "bend"
T_CHECK, T_RUN = 20, 30

ALL_OK = "ALL PROOFS CHECK"
SOME_FAIL = "SOME PROOFS FAIL"
STACK_OVERFLOW = "stack overflowed"


def bend_env():
    e = dict(os.environ)
    e["PATH"] = f"{BEND.parent}:{e.get('PATH', '')}"
    e["BEND_NO_TELEMETRY"] = "1"
    return e


def sh(cmd, cwd, timeout, env=None):
    """Run a command with a wall-clock timeout. Never raises."""
    t0 = time.time()
    cmd = [str(c) for c in cmd]
    try:
        p = subprocess.run(cmd, cwd=str(cwd), env=env or bend_env(), capture_output=True,
                           text=True, errors="replace", timeout=timeout)
        return {"cmd": " ".join(cmd), "exit": p.returncode, "out": p.stdout[-4000:],
                "err": p.stderr[-4000:], "secs": round(time.time() - t0, 2), "timeout": False}
    except subprocess.TimeoutExpired as e:
        def txt(b):
            if b is None:
                return ""
            return b if isinstance(b, str) else b.decode("utf-8", "replace")
        return {"cmd": " ".join(cmd), "exit": None, "out": txt(e.stdout)[-4000:],
                "err": txt(e.stderr)[-4000:], "secs": round(time.time() - t0, 2), "timeout": True}
    except OSError as e:
        return {"cmd": " ".join(cmd), "exit": -1, "out": "", "err": str(e),
                "secs": round(time.time() - t0, 2), "timeout": False}


def version():
    r = sh([BEND, "version"], ".", 10)
    return (r["out"] or r["err"]).strip()


def check(path, timeout=T_CHECK, verdict=False):
    """Check one file. With a pure `main`, the checker also normalizes and prints it."""
    path = pathlib.Path(path)
    cmd = [BEND, path.name] + (["--verdict"] if verdict else [])
    return sh(cmd, path.parent, timeout)


def classify(r):
    """Label a gate result from its text. The exit code alone is not evidence."""
    text = r["out"] + r["err"]
    if r["timeout"]:
        return "timeout"
    if STACK_OVERFLOW in text:
        return "excluded"
    if ALL_OK in text and SOME_FAIL not in text and r["exit"] == 0:
        return "pass"
    return "fail"


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


# ----------------------------------------------------------------------------- text gate

IMPORT_RE = re.compile(r"^import[ \t]+(.+?)[ \t]*$", re.M)
LOCAL_IMPORT_RE = re.compile(r"\./([A-Za-z0-9_]+\.bend) as [A-Za-z_][A-Za-z0-9_]*")


def strip_code(src):
    """Drop `#` comments and string literal bodies, so that the gate reads code only."""
    out = []
    for line in src.splitlines():
        line = re.sub(r'"(?:[^"\\]|\\.)*"', '""', line)
        out.append(line.split("#", 1)[0])
    return "\n".join(out)


def validate(name, content, allowed_local):
    """Text gate for one model-written Bend file. Returns (ok, reason)."""
    if len(content) > 20000:
        return False, f"{name} is over 20000 bytes"
    code = strip_code(content)
    for m in IMPORT_RE.finditer(code):
        spec = m.group(1).strip()
        if spec == "Base":
            continue
        mm = LOCAL_IMPORT_RE.fullmatch(spec)
        if mm and mm.group(1) in allowed_local and mm.group(1) != name:
            continue
        return False, f"forbidden import in {name}: {spec!r}"
    if "@unsafe" in code:
        return False, f"@unsafe in {name}"
    if re.search(r"\?[A-Za-z_]", code):
        return False, f"hole (?name or ?TODO) in {name}"
    if re.search(r"^law\b", code, re.M):
        return False, f"{name} states a law: only the harness-owned LAWS.bend states laws"
    if re.search(r"\bIO\b", code):
        return False, f"{name} uses IO"
    return True, ""


# ----------------------------------------------------------------------------- self-test

GOOD = """import Base

law add_zero:
  for x: Nat
  {Nat.add(x, 0n) == x : Nat}

def add_zero(x):
  match x:
    case 0n:
      {==}
    case 1n+p:
      %add_zero(p) : {1n+Nat.add(p, 0n) == 1n+_ : Nat}
      {==}
"""

BAD = """import Base

law one_is_zero:
  {1n == 0n : Nat}

def one_is_zero():
  {==}
"""


def selftest():
    ok = True
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "good.bend").write_text(GOOD)
        (d / "bad.bend").write_text(BAD)
        g = check(d / "good.bend")
        b = check(d / "bad.bend")
        print("good.bend ->", repr((g["out"] + g["err"]).strip()[-200:]), "exit", g["exit"])
        print("bad.bend  ->", repr((b["out"] + b["err"]).strip()[-300:]), "exit", b["exit"])
        if g["exit"] != 0 or "error" in (g["out"] + g["err"]).lower():
            ok = False
            print("FAIL: the true law did not check")
        if b["exit"] == 0:
            ok = False
            print("FAIL: the false law checked")
    for name, src, want in [
        ("a.bend", "import Base\ndef f() -> Nat:\n  0n\n", True),
        ("a.bend", "import Base\n@unsafe\ndef f() -> Nat:\n  0n\n", False),
        ("a.bend", "import Base\nlaw x:\n  Empty\n", False),
        ("a.bend", "import Base\nimport ./other.bend as O\n", False),
        ("a.bend", "import Base\ndef f() -> Nat:\n  ?TODO\n", False),
    ]:
        got, why = validate(name, src, {"LAWS.bend"})
        if got != want:
            ok = False
            print(f"FAIL: validate gave {got} ({why}), expected {want}")
    print("bend:", version())
    print("SELFTEST PASS" if ok else "SELFTEST FAIL")
    return ok


if __name__ == "__main__":
    if sys.argv[1:] == ["selftest"]:
        sys.exit(0 if selftest() else 1)
    sys.exit("usage: python3 harness/bend.py selftest")
