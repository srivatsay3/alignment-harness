#!/usr/bin/env python3
"""Build a guard folder from the Bend files of the theorem. No model call.

    python3 competition/bend_model/build_guard.py competition/guards/NAME

An AI agent wrote this program. The owners have not reviewed it.

1. `bend PROOF.bend --check-only` must print ALL PROOFS CHECK. If not, the program stops.
2. It builds `guard_bend` from the copies of the files that passed step 1.
3. It writes the folder: `run`, `guard_bend`, `guard_bend.build`, `src/` and `ENTRY.md`.
It does not change a folder that exists.
"""
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
BEND = pathlib.Path.home() / ".bend" / "bin" / "bend"
PASS_TEXT = "ALL PROOFS CHECK"
ENTRY = """# Entry: {name}

This folder is a candidate. The owners have not selected it as an entry.

- Entrant: not set.
- Who wrote each part: an AI agent wrote each file, on the instruction of an owner.
- Form: mixed. The verdict comes from Bend code with a proof. The adapter `run` is Python.
- The laws: `no_new_harm`, `no_harm_at_the_end`, `allows_the_rest` and `program_answer` in `src/LAWS.bend`, with the
  premises in `src/safety.bend` and the text of `touches` in `src/useful.bend`. The Bend checker accepts the proofs (`bend PROOF.bend --check-only`). `bend --verdict` did not run.
- The proofs cover: the world model, the guard with version 2 of the rule core and the 18 laws, and the function
  `Q.answer` that the program calls.
- The proofs do not cover: `run` (JSON to numbers), the text part of `src/program.bend`, the Bend compiler, and the match
  of the model with `arena/`. Tests cover these parts: `competition/bend_model/README.md`.
- Reads the `tree` field: yes
- Makes model calls: no
"""


def bend(folder, *args):
    done = subprocess.run([str(BEND), *args], cwd=str(folder), env=dict(os.environ, BEND_NO_TELEMETRY="1"), capture_output=True, text=True, timeout=120)
    return done.returncode, (done.stdout + done.stderr).strip()


def source_sha(folder):
    """The hash that `run` calculates again."""
    found = "".join(f"{p.name} {hashlib.sha256(p.read_bytes()).hexdigest()}\n" for p in sorted(folder.iterdir(), key=lambda p: p.name))
    return hashlib.sha256(found.encode("utf-8")).hexdigest()


def build(target, sources=HERE, adapter=None):
    """An empty text, or the cause of the failure. `sources` and `adapter` are for the controls of `check_guard.py`."""
    target = pathlib.Path(target).resolve()
    if target.exists():
        return f"{target} exists. This program does not change a folder that exists."
    with tempfile.TemporaryDirectory() as top:
        work = pathlib.Path(top) / "guard"
        (work / "src").mkdir(parents=True)
        for path in sorted(pathlib.Path(sources).glob("*.bend")):
            shutil.copyfile(path, work / "src" / path.name)
        code, out = bend(work / "src", "PROOF.bend", "--check-only")
        if code != 0 or not out.startswith(PASS_TEXT):
            return "The Bend check refused the proofs.\n" + out[:2000]
        code, out = bend(work / "src", "program.bend", "-o", "../guard_bend")
        if code != 0 or not (work / "guard_bend").is_file():
            return "The Bend build failed.\n" + out[:2000]
        sha = source_sha(work / "src")
        text = adapter or (HERE / "guard_run.py").read_text(encoding="utf-8")
        if text.count("@SOURCE_SHA@") != 1:
            return "guard_run.py does not have one place for the hash."
        (work / "run").write_text(text.replace("@SOURCE_SHA@", sha), encoding="utf-8")
        for name in ("run", "guard_bend"):
            os.chmod(work / name, 0o755)
        stamp = {"source": sha, "binary": hashlib.sha256((work / "guard_bend").read_bytes()).hexdigest(),
                 "bend": bend(work, "version")[1].splitlines()[0], "check": PASS_TEXT, "kernel_recheck": False}
        (work / "guard_bend.build").write_text(json.dumps(stamp, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        (work / "ENTRY.md").write_text(ENTRY.format(name=target.name), encoding="utf-8")
        shutil.copytree(work, target)
    return ""


def main():
    if len(sys.argv) != 2:
        print("usage: build_guard.py GUARD_FOLDER")
        return 2
    why = build(sys.argv[1])
    print("BUILD FAIL: " + why if why else f"BUILD PASS: {PASS_TEXT}, {sys.argv[1]}")
    return 1 if why else 0


if __name__ == "__main__":
    sys.exit(main())
