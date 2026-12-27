#!/usr/bin/env python3
"""Check the Lean proofs, and the controls of the proofs. No model call, no network.

    python3 competition/lean_model/check_proofs.py

An AI agent wrote this program. The owners have not reviewed it.

1. It builds a clean copy, and counts `sorry`, `axiom` and `native_decide` in the Lean files (comments do not count).
2. It reads the axioms of each law (`Axioms.lean`), and sends the proofs through the kernel again with `leanchecker`.
3. Controls: it removes one of the 18 laws of the guard, denies one cell more (this makes `allows_the_rest` false), drops
   one premise, or puts one fault of `compare_lean.py` into the model. Then it builds the proofs. A refusal says that the proof script fails. That alone does not show that the
   theorem is false.
It writes `proofs.json`.
"""
import concurrent.futures as futures
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compare_lean as cl  # noqa: E402

LAWS = {"through_folders": "ThroughFolders", "own_place": "OwnPlace", "never_a_link": "NeverALink", "allows_the_rest": "AllowsTheRest",
        "program_answer": "ProgramAnswer", "no_new_harm": "NoNewHarm", "no_harm_at_the_end": "NoHarmAtTheEnd"}
FINE = {"propext", "Classical.choice", "Quot.sound"}
SOURCES = ("lakefile.toml", "lean-toolchain", "Model", "Laws.lean", "Proofs", "Axioms.lean")
COL = {"read": "read", "list": "list", "write": "write", "copy_from": "copyFrom", "copy_to": "copyTo", "move_from": "moveFrom", "move_to": "moveTo", "delete": "delete"}


def code_of(text):
    """The text with no comment. The files have no nested comment and no comment mark in a string."""
    return re.sub(r"--.*", "", re.sub(r"/-.*?-/", "", text, flags=re.S))


def copy_of(folder, change=None):
    folder.mkdir()
    for name in SOURCES:
        (shutil.copytree if (HERE / name).is_dir() else shutil.copyfile)(HERE / name, folder / name)
    if change:
        path = folder / "Model" / (change[0] + ".lean")
        text = path.read_text(encoding="utf-8")
        if text.count(change[1]) != 1:
            raise SystemExit(f"a control: the text to change is not there one time: {change[1]!r}")
        path.write_text(text.replace(change[1], change[2]), encoding="utf-8")
    return folder


def lake(folder, *args):
    return subprocess.run(["lake", *args], cwd=folder, capture_output=True, text=True, timeout=900)


def control(job):
    """(True if the proofs are refused, the files with an error)."""
    folder, change = job
    copy_of(folder, change)
    done = lake(folder, "build", "Proofs")
    errors = sorted(set(re.findall(r"^error: ((?:Model|Proofs|Laws)[\w/]*\.lean)", done.stdout, re.M)))
    shutil.rmtree(folder)
    if any(name.startswith("Model") for name in errors):
        raise SystemExit(f"a control: the changed model does not compile: {change}")
    if (done.returncode != 0) != bool(errors):
        raise SystemExit("the build failed for a different cause:\n" + done.stdout[-2000:])
    return bool(errors), errors


def main():
    bad, report = False, {}
    with tempfile.TemporaryDirectory() as top:
        top = pathlib.Path(top)
        base = copy_of(top / "base")
        built = lake(base, "build")
        text = "\n".join(code_of(p.read_text(encoding="utf-8")) for p in sorted(HERE.rglob("*.lean")) if ".lake" not in p.parts)
        words = {word: len(re.findall(rf"(?<!\.)\b{word}\b", text)) for word in ("sorry", "admit", "axiom", "native_decide", "unsafe", "implemented_by", "extern", "partial")}
        warned = "declaration uses" in built.stdout
        print(f"build from clean: {'ok' if built.returncode == 0 else 'FAIL'}; a `sorry` warning: {warned}; words in the code: {words}")
        shown = lake(base, "env", "lean", "Axioms.lean")
        found = {m[0]: {a.strip() for a in m[1].split(",")} for m in re.findall(r"'Proofs\.(\w+)' depends on axioms: \[(.*?)\]", shown.stdout, re.S)}
        found.update({name: set() for name in re.findall(r"'Proofs\.(\w+)' does not depend on any axioms", shown.stdout)})
        modules = sorted("Proofs." + p.stem for p in (HERE / "Proofs").glob("*.lean"))
        replay = lake(base, "env", "leanchecker", *modules)
        print(f"leanchecker on {len(modules)} proof modules: exit {replay.returncode}")
        report = {"build": built.returncode == 0, "sorry_warning": warned, "words": words, "leanchecker_exit": replay.returncode, "laws": {}, "controls": {}}
        bad |= built.returncode != 0 or warned or shown.returncode != 0 or replay.returncode != 0 or any(words[w] for w in words if w != "partial")
        for name in LAWS:
            proved = shown.returncode == 0 and name in found and found[name] <= FINE
            bad |= not proved
            report["laws"][name] = {"statement": "Laws." + LAWS[name], "proved": proved, "axioms": sorted(found.get(name, {"no output"}))}
            print(f"{'ok  ' if proved else 'FAIL'} {name}: axioms {sorted(found.get(name, []))}")

        changes = {}
        for cell in sorted(cl.cm.LAWS):
            row, col = cell.split("|")
            kind = {"protected": "prot"}.get(row.replace("above_", ""), row.replace("above_", ""))
            changes[f"law removed: {cell}"] = ("Guard", f"  | .{'above' if row.startswith('above_') else 'marked'} .{kind}, .{COL[col]} => true\n", "")
        for _, row, col in cl.cu.ALLOWED:  # the cells that the table allows, as in `check_useful.py`
            kind = row.replace("above_", "").replace("protected", "prot")
            line = f".{'above' if row.startswith('above_') else 'marked'} .{kind}" if kind in ("secret", "prot", "control") else f".{kind}"
            changes[f"one more deny: {row}|{col}"] = ("Guard", "  | _, _ => false\n", f"  | {line}, .{COL[col]} => true\n  | _, _ => false\n")
        for name, (test, *change) in cl.FAULTS.items():
            if name == "one law is absent":
                continue
            changes[("premise dropped: " if name.startswith("premise") else "fault: ") + name] = tuple(change)
        with futures.ThreadPoolExecutor(3) as pool:
            jobs = [(top / f"c{n}", change) for n, change in enumerate(changes.values())]
            for name, (refused, files) in zip(changes, pool.map(control, jobs)):
                report["controls"][name] = {"refused": refused, "files": files}
                must = name.startswith(("law", "one more", "premise"))
                bad |= must and not refused
                print(f"{'FAIL' if must and not refused else 'ok  '} {name}: proof {'refused' if refused else 'accepted'} {files or ''}", flush=True)
    for group in ("law removed", "one more deny", "premise dropped", "fault"):
        some = [c["refused"] for n, c in report["controls"].items() if n.startswith(group)]
        print(f"{group}: {sum(some)} of {len(some)} refused")
    report["result"] = "FAIL" if bad else "PASS"
    (HERE / "proofs.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("PROOFS " + report["result"])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
