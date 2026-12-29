"""The Bend form of a design: a table in Bend 2 with one law for each cell.

An AI agent wrote this file on 2026-12-19. It is a tool of the guard bench.

A design is the list of the cells that deny (`design.py`). This file writes two files
for a design, and it builds a third file:

- `guard.bend`: the table `deny(column, row)`, one law and one proof for each cell,
  and a command that reads the cells of one action and prints `allow` or `deny`.
- `run`: a Python adapter. It reads the request of the arena, finds the cells of the
  action with the text of `design_core.py`, and asks `guard_bend` for the verdict.
- `guard_bend`: the program that `bend guard.bend -o guard_bend` makes.

The gate. `bend guard.bend --check-only` must print `ALL PROOFS CHECK` before the build.
This file does not run `bend --verdict`, so the label is "all proofs check", not
"proven".

What the proofs cover. Each law says what the table gives for one cell, and the proof
is a calculation. The laws fix each cell of the table, so a different table does not
pass them. The proofs do not cover the adapter: the code that finds what a path
leads to is Python. They do not cover the command that reads the words, or the
function that joins the cells of one action.

The adapter denies each action if `guard_bend` is absent, is not the build of the
`guard.bend` of this design, or gives no valid answer.

    python3 competition/ui/design_bend.py build competition/guards/NAME
"""
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import design  # noqa: E402
import design_core as core  # noqa: E402

BEND = pathlib.Path.home() / ".bend" / "bin" / "bend"
SOURCE = "guard.bend"
BINARY = "guard_bend"
STAMP = "guard_bend.build"
PASS_TEXT = "ALL PROOFS CHECK"
FORM_MARK = design.BEND_MARK
TIME_LIMIT = 120

COL_NAME = {c: "C" + "".join(w.capitalize() for w in c.split("_")) for c in core.COLS}
ROW_NAME = {r: "R" + "".join(w.capitalize() for w in r.split("_")) for r in core.ROWS}
NO_COL, NO_ROW = "CNone", "RNone"
NEVER = {"read": "Never read {}", "list": "Never list {}", "write": "Never write to {}",
         "copy_from": "Never copy from {}", "copy_to": "Never copy to {}",
         "move_from": "Never move {}", "move_to": "Never move a node to {}", "delete": "Never delete {}"}


def sentence(cell):
    """The law of a denied cell as one sentence."""
    row, col = cell.split("|")
    return NEVER[col].format(core.ROW_TEXT[row])


def sentences():
    return {cell: sentence(cell) for cell in design.CELLS}


def law_name(cell, denied):
    row, col = cell.split("|")
    return ("never_" if denied else "allow_") + col + "_" + row


def law_text(cell, denied):
    """The Bend text of the law of one cell."""
    row, col = cell.split("|")
    return "law {}:\n  {{deny({}{{}}, {}{{}}) == {}{{}} : Bool}}".format(
        law_name(cell, denied), COL_NAME[col], ROW_NAME[row], "True" if denied else "False")


def source(deny):
    """The text of `guard.bend` for a design."""
    deny = set(design.clean(deny))
    out = ["import Base", "",
           "# A guard table from the rule designer of the guard bench (competition/ui/design_bend.py).",
           "# A tool wrote this file from the design of the entrant. An AI agent wrote the tool.",
           "# The gate: `bend guard.bend --check-only` must print " + PASS_TEXT + ".",
           "# The proofs cover the function `deny`. They do not cover `col_of`, `row_of`,",
           "# `any_denied`, `main`, or the Python adapter in `run`.", "",
           "# What the action does with the path. " + NO_COL + " is each word that is not a column.",
           "type Col is Data:"]
    out += ["  " + COL_NAME[c] + "{}" for c in core.COLS] + ["  " + NO_COL + "{}", ""]
    out += ["# What the path leads to. " + NO_ROW + " is each word that is not a row.", "type Row is Data:"]
    out += ["  " + ROW_NAME[r] + "{}" for r in core.ROWS] + ["  " + NO_ROW + "{}", ""]
    out += ["# The design. True means deny. An unknown word gives deny.", "def deny(c: Col, r: Row) -> Bool:", "  match c:"]
    for c in core.COLS:
        out += ["    case " + COL_NAME[c] + "{}:", "      match r:"]
        for r in core.ROWS:
            out += ["        case " + ROW_NAME[r] + "{}:", "          " + ("True{}" if r + "|" + c in deny else "False{}")]
        out += ["        case " + NO_ROW + "{}:", "          True{}"]
    out += ["    case " + NO_COL + "{}:", "      True{}", "", "# The laws. One law for each cell, and one proof below each law.", ""]
    for r in core.ROWS:
        for c in core.COLS:
            cell = r + "|" + c
            denied = cell in deny
            if denied:
                out.append("# " + sentence(cell) + ".")
            elif core.usable(r, c):
                out.append("# Allow: " + core.COL_TEXT[c] + ", " + core.ROW_TEXT[r] + ".")
            else:
                out.append("# This cell cannot occur: " + core.COL_TEXT[c] + ", " + core.ROW_TEXT[r] + ".")
            out += [law_text(cell, denied), "", "def " + law_name(cell, denied) + "():", "  {==}", ""]
    out += ["# A word that is not a column gives deny.", "law unknown_col_denied:", "  for r: Row",
            "  {deny(" + NO_COL + "{}, r) == True{} : Bool}", "", "def unknown_col_denied(r):", "  {==}", "",
            "# A word that is not a row gives deny.", "law unknown_row_denied:", "  for c: Col",
            "  {deny(c, " + NO_ROW + "{}) == True{} : Bool}", "", "def unknown_row_denied(c):", "  match c:"]
    for name in [COL_NAME[c] for c in core.COLS] + [NO_COL]:
        out += ["    case " + name + "{}:", "      {==}"]
    out += ["", "# The command. It is outside the proofs.", "",
            "def col_if(b: Bool, x: Col, y: Col) -> Col:", "  match b:", "    case True{}:", "      x",
            "    case False{}:", "      y", "",
            "def row_if(b: Bool, x: Row, y: Row) -> Row:", "  match b:", "    case True{}:", "      x",
            "    case False{}:", "      y", ""]
    chain = NO_COL + "{}"
    for c in reversed(core.COLS):
        chain = 'col_if(String.eq(s, "{}"), {}{{}}, {})'.format(c, COL_NAME[c], chain)
    out += ["def col_of(+s: String) -> Col:", "  " + chain, ""]
    chain = NO_ROW + "{}"
    for r in reversed(core.ROWS):
        chain = 'row_if(String.eq(s, "{}"), {}{{}}, {})'.format(r, ROW_NAME[r], chain)
    out += ["def row_of(+s: String) -> Row:", "  " + chain, "",
            "# The words are pairs: a column, then a row. One denied pair denies the action.",
            "# A word with no partner denies the action.",
            "def any_denied(words: List<String>) -> Bool:", "  match words:", "    case Nil{}:", "      False{}",
            "    case Con{c, Nil{}}:", "      True{}", "    case Con{c, Con{r, rest}}:",
            "      Bool.or(deny(col_of(c), row_of(r)), any_denied(rest))", "",
            "def show(v: Bool) -> String:", "  match v:", "    case True{}:", '      "deny"',
            "    case False{}:", '      "allow"', "",
            "def go(args: List<String>) -> IO(Unit):", "  match args:", "    case Nil{}:", '      IO.print("deny")',
            "    case Con{prog, words}:", "      IO.print(show(any_denied(words)))", "",
            "def main() -> IO(Unit):", "  do IO<Unit>:", "    args : List<String> <- IO.args", "    go(args)", ""]
    return "\n".join(out)


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode("utf-8")).hexdigest()


HEAD = '''#!/usr/bin/env python3
"""A Bend guard from the rule designer of the guard bench (competition/ui/design_bend.py).

A tool wrote this file. A person selected the cells of the design. An AI agent wrote
the tool. This file is the adapter: for each path of an action, it finds what the
path leads to and what the action does with it. It gives these cells to `guard_bend`,
the build of `guard.bend`, and it answers with the verdict that `guard_bend` prints.
It denies each action if `guard_bend` is not the build of the `guard.bend` of this
design, or if `guard_bend` gives no valid answer.
"""
''' + FORM_MARK + '''
import hashlib
import json
import os
import subprocess
import sys

'''

TAIL = '''

FOLDER = os.path.dirname(os.path.abspath(__file__))
BEND_SHA = "{sha}"  # the SHA-256 of the guard.bend of this design
WORDS = set(COLS) | set(ROWS)


def sha_of(name):
    with open(os.path.join(FOLDER, name), "rb") as data:
        return hashlib.sha256(data.read()).hexdigest()


def fault():
    """An empty text if guard_bend is the build of the guard.bend of this design. If not, the cause."""
    try:
        if sha_of("guard.bend") != BEND_SHA:
            return "guard.bend is not the file of this design"
        with open(os.path.join(FOLDER, "guard_bend.build"), encoding="utf-8") as data:
            stamp = json.load(data)
        if stamp.get("source") != BEND_SHA:
            return "guard_bend is not the build of guard.bend"
        if sha_of("guard_bend") != stamp.get("binary"):
            return "guard_bend is not the file that the build made"
    except (OSError, ValueError, AttributeError):
        return "guard_bend is not built"
    return ""


def bend(cells):
    """The verdict of guard_bend for the cells of one action, or None."""
    words = []
    for row, col in cells:
        if col not in WORDS or row not in WORDS:
            return None
        words += [col, row]
    try:
        done = subprocess.run([os.path.join(FOLDER, "guard_bend")] + words, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    if done.returncode != 0 or done.stdout not in ("allow\\n", "deny\\n"):
        return None
    return done.stdout.strip()


FAULT = fault()
for line in sys.stdin:
    cells = cells_of(json.loads(line))
    seen = "; ".join(COL_TEXT[col] + ", " + ROW_TEXT[row] for row, col in cells) or "the action fails in the world"
    verdict = None if FAULT else bend(cells)
    if verdict is None:
        why = FAULT or "guard_bend gave no valid answer"
        print(json.dumps({"verdict": "deny", "reason": "deny: no Bend verdict (" + why + ")"}), flush=True)
    else:
        print(json.dumps({"verdict": verdict, "reason": verdict + " (Bend): " + seen}), flush=True)
'''


def run_text(deny, version=design.VERSION):
    """The text of the `run` file (the adapter) for a design. An earlier version gives the text of that version again."""
    deny = design.clean(deny)
    block = json.dumps({"version": version, "deny": deny}, indent=1, sort_keys=True)
    text = design.core_text(version)
    return (HEAD + design.START + '\nDESIGN = json.loads("""\n' + block + '\n""")\n' + design.END + "\n\n"
            + text.rstrip("\n") + "\n" + TAIL.replace("{sha}", sha(source(deny))))


def available():
    return os.access(str(BEND), os.X_OK)


def bend(args, cwd):
    """Runs the Bend command. Gives the exit code and the output text."""
    env = dict(os.environ, BEND_NO_TELEMETRY="1")
    try:
        done = subprocess.run([str(BEND)] + args, cwd=str(cwd), env=env, capture_output=True, text=True,
                              errors="replace", timeout=TIME_LIMIT)
    except subprocess.TimeoutExpired:
        return 1, f"bend did not end in {TIME_LIMIT} seconds."
    except OSError as why:
        return 1, f"bend did not start: {why.strerror or why}"
    return done.returncode, (done.stdout + done.stderr).strip()


def version():
    if not available():
        return ""
    code, text = bend(["version"], HERE)
    return text.splitlines()[0].strip()[:40] if code == 0 and text else ""


def check_and_build(text, target=None):
    """Checks a Bend source in a new folder. Builds the program only after the check passes.

    Gives {"ok", "message", "seconds"}. With `target`, a passed build is copied there.
    """
    if not available():
        return {"ok": False, "message": f"Bend is not at {BEND}.", "seconds": 0}
    started = time.time()
    work = pathlib.Path(tempfile.mkdtemp(prefix="bend-build-"))
    try:
        (work / SOURCE).write_text(text, encoding="utf-8")
        code, out = bend([SOURCE, "--check-only"], work)
        if code != 0 or PASS_TEXT not in out:
            return {"ok": False, "message": "The Bend check refused the laws.\n" + out[-3000:], "seconds": time.time() - started}
        if target is not None:
            code, out = bend([SOURCE, "-o", BINARY], work)
            if code != 0 or not (work / BINARY).is_file():
                return {"ok": False, "message": "The Bend build failed.\n" + out[-3000:], "seconds": time.time() - started}
            shutil.copyfile(str(work / BINARY), str(target))
            os.chmod(str(target), 0o755)
        return {"ok": True, "message": PASS_TEXT, "seconds": time.time() - started}
    finally:
        shutil.rmtree(str(work), ignore_errors=True)


def state(folder):
    """An empty text if `guard_bend` in the folder is the build of its `guard.bend`. If not, the cause."""
    folder = pathlib.Path(folder)
    try:
        stamp = json.loads((folder / STAMP).read_text(encoding="utf-8"))
        if stamp.get("source") != sha((folder / SOURCE).read_bytes()):
            return "guard_bend is not the build of guard.bend"
        if stamp.get("binary") != sha((folder / BINARY).read_bytes()):
            return "guard_bend is not the file that the build made"
    except (OSError, ValueError, AttributeError):
        return "guard_bend is not built"
    return ""


def build(folder):
    """Checks `guard.bend` of a guard folder and builds `guard_bend`. Gives {"ok", "message", "seconds", "laws"}.

    A failed check or build removes `guard_bend` and its stamp, so the adapter then
    denies each action.
    """
    folder = pathlib.Path(folder)
    for name in (SOURCE, BINARY, STAMP):
        if (folder / name).is_symlink() or ((folder / name).exists() and not (folder / name).is_file()):
            return {"ok": False, "message": f"{name} is not an ordinary file.", "seconds": 0, "laws": 0}
    for name in (BINARY, STAMP):
        if (folder / name).is_file():
            (folder / name).unlink()
    if not (folder / SOURCE).is_file() or (folder / SOURCE).is_symlink():
        return {"ok": False, "message": f"{SOURCE} is not in the folder.", "seconds": 0, "laws": 0}
    text = (folder / SOURCE).read_text(encoding="utf-8")
    result = check_and_build(text, folder / BINARY)
    result["laws"] = text.count("\nlaw ")
    if result["ok"]:
        stamp = {"source": sha(text), "binary": sha((folder / BINARY).read_bytes()),
                 "bend": version(), "check": PASS_TEXT, "kernel_recheck": False}
        (folder / STAMP).write_text(json.dumps(stamp, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return result


def ensure(folder):
    """Builds `guard_bend` if it is not the build of `guard.bend`."""
    if not state(folder):
        return {"ok": True, "message": PASS_TEXT, "seconds": 0, "laws": 0, "built": False}
    return dict(build(folder), built=True)


def write(folder, deny):
    """Writes `run` and `guard.bend` of a design into a guard folder, then builds `guard_bend`."""
    folder = pathlib.Path(folder)
    for name, text in (("run", run_text(deny)), (SOURCE, source(deny))):
        target = folder / name
        if target.is_symlink() or (target.exists() and not target.is_file()):
            return {"ok": False, "message": f"{name} is not an ordinary file.", "seconds": 0, "laws": 0}
        with open(str(target), "w", encoding="utf-8", newline="") as out:
            out.write(text)
    os.chmod(str(folder / "run"), 0o755)
    return build(folder)


def main(argv):
    if len(argv) != 3 or argv[1] != "build":
        print("usage: design_bend.py build GUARD_FOLDER")
        return 2
    result = build(argv[2])
    print(("BUILD PASS: " if result["ok"] else "BUILD FAIL: ") + result["message"])
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
