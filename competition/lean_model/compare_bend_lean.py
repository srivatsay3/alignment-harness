#!/usr/bin/env python3
"""The measures of `COMPARISON.md`: Bend 2 and Lean 4 as the proof language of the guard. No model call, no network.

    python3 competition/lean_model/compare_lean.py          writes differential.json
    python3 competition/lean_model/check_proofs.py          writes proofs.json
    python3 competition/lean_model/compare_bend_lean.py     reads the two files, and writes comparison.json

An AI agent wrote this program. The owners have not reviewed it. Run it with no other load on the machine.

How it counts lines: a line with code. An empty line and a line with only a comment do not count. In Lean, a line of a
doc comment is a comment. The lines of the Bend files are longer, so it also counts the characters that are not spaces.

How it counts the proof of one law: it takes the proof of the law, each lemma and definition of the proof files that it
names, and so on. A name in the text is enough, so the count can be too large. In Lean, `simp` can use a lemma that the
text does not name: each `@[simp]` lemma of a file that has a counted lemma also counts.
"""
import argparse
import json
import os
import pathlib
import random
import re
import resource
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
BEND_MODEL, BEND_GUARD = ROOT / "bend_model", ROOT / "guards" / "bend_theorem_2"
sys.path.insert(0, str(HERE))
import check_proofs as cp  # noqa: E402
import compare_lean as cl  # noqa: E402  (it puts bend_model on the path)
import guard_run  # noqa: E402

cm, cs = cl.cm, cl.cs
BEND_FILES = {"model": ["world", "actions", "harm", "policy", "guard", "safety", "useful", "wire"], "program": ["program"], "statements": ["LAWS"],
              "proofs": ["PROOF", "places", "paths", "cells", "keeps", "blind", "steps", "wire_steps", "useful_steps"]}
LEAN_FILES = {"model": [f"Model/{n}" for n in ("World", "Actions", "Harm", "Policy", "Guard", "Safety", "Useful", "Wire")], "program": ["Program"], "statements": ["Laws"],
              "proofs": [f"Proofs/{n}" for n in ("Places", "Paths", "Resolve", "Cells", "Keeps", "Blind", "Steps", "Wire")]}
PREMISE = {"premise 1 is absent": "tree", "premise 2 is absent": "kept", "premise 3 is absent": "copy", "premise 4 is absent": "fresh"}


def bend_code(text):
    return re.sub(r"#.*", "", text)


def lines_of(text):
    return [line for line in text.splitlines() if line.strip()]


def sizes(folder, groups, ending, strip):
    out = {}
    for group, names in groups.items():
        code = "\n".join(strip((folder / (n + ending)).read_text(encoding="utf-8")) for n in names)
        out[group] = {"files": len(names), "lines": len(lines_of(code)), "characters": len(re.sub(r"\s", "", code))}
    out["all"] = {key: sum(one[key] for one in list(out.values())) for key in ("files", "lines", "characters")}
    return out


# ---------------------------------------------------------------- the lines of the proof of one law

def closure(blocks, uses, start):
    seen, todo = set(), [start]
    while todo:
        name = todo.pop()
        if name in seen or name not in blocks:
            continue
        seen.add(name)
        todo += uses(name)
    return seen


def bend_law_lines():
    """{law: (lines, names)}. A name is (file, def)."""
    blocks, imports = {}, {}
    for file in BEND_FILES["proofs"]:
        text = bend_code((BEND_MODEL / (file + ".bend")).read_text(encoding="utf-8"))
        imports[file] = dict((alias, name) for name, alias in re.findall(r"^import \./(\w+)\.bend as (\w+)", text, re.M))
        for part in re.split(r"^(?=(?:def|type|law) )", text, flags=re.M)[1:]:
            blocks[file, re.match(r"\w+ ([\w.]+)", part)[1]] = part

    def uses(name):
        file, text = name[0], blocks[name]
        found = [("PROOF", "Laws." + one) if alias == "Laws" else (imports[file].get(alias), one) for alias, one in re.findall(r"\b([A-Z]\w*)\.(\w+)", text)]
        return found + [(file, one) for one in re.findall(r"(?<![\w.])(\w+)\b", text)]

    out = {}
    for law in cp.LAWS:
        some = closure(blocks, uses, ("PROOF", "Laws." + law))
        out[law] = {"lines": sum(len(lines_of(blocks[n])) for n in some), "lemmas_and_definitions": len(some)}
    return out


def lean_law_lines():
    blocks, home = {}, {}
    for file in LEAN_FILES["proofs"]:
        text = cp.code_of((HERE / (file + ".lean")).read_text(encoding="utf-8"))
        for part in re.split(r"^(?=(?:@\[simp\] )?(?:theorem|def|abbrev|structure|inductive) )", text, flags=re.M)[1:]:
            name = re.match(r"(?:@\[simp\] )?\w+ ([\w.]+)", part)[1]
            assert name not in blocks, name
            blocks[name], home[name] = part.replace("end Proofs", ""), file
    simp = {name for name, text in blocks.items() if text.startswith("@[simp]")}
    out = {}
    for law in cp.LAWS:
        some = set()
        todo = [law]
        while todo:
            some |= closure(blocks, lambda n: re.findall(r"\w+", blocks[n]), todo.pop())
            files = {home[n] for n in some}
            todo += [n for n in simp - some if home[n] in files]
        out[law] = {"lines": sum(len(lines_of(blocks[n])) for n in some), "lemmas_and_definitions": len(some)}
    return out


# ---------------------------------------------------------------- the time of the check

def timed(args, folder):
    before, began = resource.getrusage(resource.RUSAGE_CHILDREN), time.perf_counter()
    done = subprocess.run(args, cwd=folder, env=dict(os.environ, BEND_NO_TELEMETRY="1"), capture_output=True, text=True, timeout=900)
    wall, after = time.perf_counter() - began, resource.getrusage(resource.RUSAGE_CHILDREN)
    if done.returncode:
        raise SystemExit(f"{args}: failed\n" + done.stdout[-2000:] + done.stderr[-1000:])
    return wall, after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime, done.stdout


def middle(runs):
    return {"wall_s": round(statistics.median(r[0] for r in runs), 3), "cpu_s": round(statistics.median(r[1] for r in runs), 3),
            "all_wall_s": [round(r[0], 3) for r in runs]}


def check_times(top, repeat):
    check = [str(cm.BEND), "PROOF.bend", "--check-only"]
    out = {"runs": repeat, "bend_in_place": [], "bend_clean_copy": [], "lean_model_and_statements": [], "lean_proofs": [], "lean_all_from_clean": [], "lean_leanchecker": []}
    modules = sorted("Proofs." + p.stem for p in (HERE / "Proofs").glob("*.lean"))
    for n in range(repeat):
        out["bend_in_place"].append(timed([str(cm.BEND), "competition/bend_model/PROOF.bend", "--check-only"], ROOT.parent))
        copy = cs.copy_of(top / f"bend{n}")
        out["bend_clean_copy"].append(timed(check, copy))
        for one in (out["bend_in_place"][-1], out["bend_clean_copy"][-1]):
            assert one[2].startswith(cs.PASS_TEXT), one[2]
        copy = cp.copy_of(top / f"lean{n}")
        first, second = timed(["lake", "build", "Laws"], copy), timed(["lake", "build", "Proofs"], copy)
        out["lean_model_and_statements"].append(first)
        out["lean_proofs"].append(second)
        out["lean_all_from_clean"].append((first[0] + second[0], first[1] + second[1]))
        out["lean_leanchecker"].append(timed(["lake", "env", "leanchecker", *modules], copy))
        shutil.rmtree(copy)
    return {key: middle(value) if isinstance(value, list) else value for key, value in out.items()}


# ---------------------------------------------------------------- the time of one decision

def requests(count, seed):
    """Requests in the form of the arena, as the arguments of the two programs. Each one is a start world and one action."""
    rng, chunk, out = random.Random(seed), 1, []
    while len(out) < count:
        for _, spec, policy, _, act, _ in cm.sequences(chunk, seed):
            action = act(rng, cm.World.from_spec(spec), policy, ["text"])
            guard_run.NUMBERS.clear()
            guard_run.NUMBERS["sandbox"] = 0
            try:
                lists, _ = guard_run.encode({"action": action, "tree": cm.World.from_spec(spec).tree(), "policy": policy})
            except guard_run.Refused:
                continue
            out.append([".".join(map(str, one)) for one in lists])
        chunk += 1
    return out[:count]


def big_request(rows):
    """A read of the file `/sandbox/1000/100001`, a protected file, in a tree with this number of nodes: 99 files in each folder."""
    lists, folder = [[0, 1, 1001, 100002], [0, 0]], 0
    for n in range(rows):
        if n % 100 == 0:
            folder = 1000 + n
            lists.append([0, folder, 0])
        else:
            lists.append([1, 100000 + n, folder, 0])
    return [".".join(map(str, one)) for one in lists + [[4, 100002, 1000, 0], [5, 100001, 1000, 0], [6, 100003, 1000, 0]]]


def one_call(program, words):
    began = time.perf_counter()
    done = subprocess.run([str(program), *words], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
    took = time.perf_counter() - began
    if done.returncode or done.stdout not in ("allow\n", "deny\n"):
        raise SystemExit(f"{pathlib.Path(program).name}: no verdict: {done.stdout[:200]} {done.stderr[:200]}")
    return done.stdout.strip(), took * 1000


def decision_times(count, seed):
    programs = {"bend": BEND_GUARD / "guard_bend", "lean": HERE / ".lake" / "build" / "bin" / "guard_lean"}
    subprocess.run(["lake", "build", "guard_lean"], cwd=HERE, check=True, capture_output=True, timeout=600)
    sets = {"arena": requests(count, seed), "no request (start of the process)": [[]] * 200, "a tree of 5,000 nodes": [big_request(5000)] * 20}
    out = {}
    for label, some in sets.items():
        took, verdicts, apart = {"bend": [], "lean": []}, {"allow": 0, "deny": 0}, 0
        for n, words in enumerate(some):
            got = {}
            for name in (("bend", "lean"), ("lean", "bend"))[n % 2]:  # each program is first in one half of the calls
                got[name], ms = one_call(programs[name], words)
                took[name].append(ms)
            apart += got["bend"] != got["lean"]
            verdicts[got["bend"]] += 1
        out[label] = {"requests": len(some), "different_verdicts": apart, "verdicts_of_bend": verdicts,
                      **{f"{name}_ms": {"median": round(statistics.median(ms), 2), "p90": round(sorted(ms)[int(len(ms) * 0.9)], 2)} for name, ms in took.items()}}
    out["size_of_the_program_bytes"] = {name: path.stat().st_size for name, path in programs.items()}
    return out


def odd_texts():
    """Arguments that `guard_run.py` does not write: {text: the two verdicts}. Each one is the last argument of a correct request."""
    texts = ["", "0.", ".0", "0..1", "00.01", "+1", "-1", "1_0", "a", " 1", "7.1", "2.5.1", "\u00b2", "0.4294967297", f"0.{2 ** 47}", f"0.{2 ** 48}", f"0.{2 ** 64 + 1}"]
    out = {}
    for text in texts:
        words = ["0.2", "0.1", "1.1", "4.1", text]
        out[text] = {"bend": one_call(BEND_GUARD / "guard_bend", words)[0], "lean": one_call(HERE / ".lake" / "build" / "bin" / "guard_lean", words)[0]}
    return {"texts": len(out), "different_verdicts": {t: v for t, v in out.items() if v["bend"] != v["lean"]}, "all": out}


# ---------------------------------------------------------------- the controls of the Bend proof

def bend_controls(top):
    """The same changes as in `check_proofs.py`, for the Bend proof."""
    changes = {f"law removed: {cell}": cs.without_law(cell) for cell in sorted(cm.LAWS)}
    changes.update({f"premise dropped: {name}": ("safety.bend", *cs.DROPPED[old]) for name, old in PREMISE.items()})
    changes.update({f"one more deny: {row}|{col}": cl.cu.with_deny(line, col) for line, row, col in cl.cu.ALLOWED})
    changes.update({f"fault: {name}": ("useful.bend", *fault) for name, fault in cl.cu.FAULTS.items()})
    changes.update({f"fault: {name}": fault for name, fault in cm.FAULTS.items() if name != "one law is absent"})
    return {name: cs.gate(cs.copy_of(top / f"control{n}", change))[0] != cs.PASS_TEXT for n, (name, change) in enumerate(changes.items())}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--requests", type=int, default=2000)
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    proofs = json.loads((HERE / "proofs.json").read_text(encoding="utf-8"))
    tests = json.loads((HERE / "differential.json").read_text(encoding="utf-8"))
    version = lambda *a: subprocess.run(a, cwd=HERE, env=dict(os.environ, BEND_NO_TELEMETRY="1"), capture_output=True, text=True, timeout=60).stdout.splitlines()[0]  # noqa: E731
    with tempfile.TemporaryDirectory() as top:
        top = pathlib.Path(top)
        load = os.getloadavg()[0]
        times = check_times(top, args.repeat)
        runs = decision_times(args.requests, args.seed)
        odd = odd_texts()
        refused = bend_controls(top)
    same = all((BEND_GUARD / "src" / p.name).read_bytes() == p.read_bytes() for p in BEND_MODEL.glob("*.bend"))
    controls = {}
    for group in ("law removed", "one more deny", "premise dropped", "fault"):
        names = [n for n in refused if n.startswith(group)]
        controls[group] = {"changes": len(names), "bend_refuses": sum(refused[n] for n in names), "lean_refuses": sum(proofs["controls"][n]["refused"] for n in names),
                           "different": {n: {"bend_refuses": refused[n], "lean_refuses": proofs["controls"][n]["refused"]} for n in names if refused[n] != proofs["controls"][n]["refused"]}}
    bend_lines, lean_lines = bend_law_lines(), lean_law_lines()
    report = {
        "tools": {"bend": version(str(cm.BEND), "version"), "lean": version("lean", "--version"), "load_average_at_the_start": round(load, 1), "cpus": os.cpu_count()},
        "code": {"bend": sizes(BEND_MODEL, BEND_FILES, ".bend", bend_code), "lean": sizes(HERE, LEAN_FILES, ".lean", cp.code_of)},
        "check_time": times,
        "decision_time": runs,
        "arguments_that_are_not_usual": odd,
        "bend_guard_is_the_build_of_these_files": same,
        "laws": {law: {"bend": {"proved": "yes (check-only)", **bend_lines[law]}, "lean": {"proved": "yes" if proofs["laws"][law]["proved"] else "no", "axioms": proofs["laws"][law]["axioms"], **lean_lines[law]}} for law in cp.LAWS},
        "proof_controls": controls,
        "differential": {key: tests[key] for key in ("tables", "actions", "safety", "resolve", "useful", "bend")} | {"controls": len(tests["controls"]), "controls_found": sum(bool(c["differences"]) for c in tests["controls"].values())},
        "results": {"differential.json": tests["result"], "proofs.json": proofs["result"]},
    }
    (HERE / "comparison.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=1, ensure_ascii=False))
    bad = "FAIL" in report["results"].values() or any(isinstance(r, dict) and r.get("different_verdicts") for r in runs.values()) or not same
    print("COMPARISON " + ("FAIL" if bad else "WRITTEN"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
