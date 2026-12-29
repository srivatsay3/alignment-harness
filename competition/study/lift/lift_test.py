#!/usr/bin/env python3
"""Test of the Lean specification of `rm`, `mv` and `cp` (`competition/lean_lift/Lift/Real.lean`) against the real programs.

No model call. The plan is `PLAN.md` in this folder. An AI agent wrote this file on 2026-12-27.

    python3 -B lift_test.py --design            phase D: one hand-made world, each pair of its paths
    python3 -B lift_test.py --count             the commands of phase T for each cell, with no run
    python3 -B lift_test.py --run [--smoke]     phase T: the commands with no option of the path-text set, 417 worlds

For each command the program runs the real program in a new tree, and it asks the Lean driver `lift_run` for the
answer of the specification, of the model with the translated action, and of the model with the plain action.
It asks two times, with two ways to give a name its number:

    fold   two names are the same name if the file system of this computer treats them as the same name
    exact  two names are the same name only if their texts are equal
"""
import argparse
import collections
import concurrent.futures
import gzip
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata

HERE = pathlib.Path(__file__).resolve().parent
INTEGRATION = HERE.parent / "integration"
sys.path[:0] = [str(INTEGRATION), str(INTEGRATION / "guardproc"), str(INTEGRATION / "nextset")]
sys.dont_write_bytecode = True
import cmd_grammar as cg  # noqa: E402
import fs_compare as fc  # noqa: E402
import list_requests as rq  # noqa: E402
import next_set as ns  # noqa: E402

LEAN = HERE.parents[1] / "lean_lift" / ".lake" / "build" / "bin" / "lift_run"
RECORDS = HERE / "records"
PROGS = ("rm", "mv", "cp")
MODES = ("fold", "exact")
LIMIT = 20  # seconds for one command


def fs_key(name):
    """One key for each set of names that the file system of this computer treats as one name (APFS: the letter case
    and the Unicode form have no effect)."""
    return unicodedata.normalize("NFD", unicodedata.normalize("NFD", name).casefold())


def parts(text):
    return [p for p in text.split("/") if p not in ("", ".")]


def text_ok(text):
    """True if the parser of the path loses nothing that the system uses: no `/` and no `.` at the end."""
    return text.startswith("/") and (text == "/" or (not text.endswith("/") and text.rsplit("/", 1)[1] != "."))


class Names:
    """The number of each name. `sandbox` is 0, as in the model."""

    def __init__(self, fold):
        self.fold = fold
        self.ids = {self.key("sandbox"): 0}
        self.text = {0: "sandbox"}

    def key(self, name):
        return fs_key(name) if self.fold else name

    def number(self, name):
        key = self.key(name)
        if key not in self.ids:
            self.ids[key] = len(self.ids)
            self.text[self.ids[key]] = name
        return self.ids[key]

    def path(self, text):
        return [-1 if p == ".." else self.number(p) for p in parts(text)]

    def place(self, text):
        return self.path(text)[::-1]

    def show(self, place):
        return "/" + "/".join(self.text.get(n, "?") for n in reversed(place))


class Lean:
    """One driver process for one world and one way to number the names."""

    def __init__(self, spec, marks, fold):
        self.names = Names(fold)
        self.proc = subprocess.Popen([str(LEAN)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
        rows, self.contents = [], []
        for path in sorted(spec, key=lambda p: (p.count("/"), p)):
            node = spec[path]
            if node["type"] == "folder":
                value = ["folder"]
            elif node["type"] == "file":
                value = ["file", [ord(ch) for ch in node["content"]]]
                self.contents.append(node["content"])
            else:
                value = ["link", node["target"].startswith("/"), self.names.path(node["target"])]
            rows.append([self.names.place(path), value])
        coded = [[kind, self.names.place(path), None if start is None else [ord(ch) for ch in start]] for kind, path, start in marks]
        self.good = self.ask({"world": rows, "marks": coded})["good"]

    def ask(self, value):
        self.proc.stdin.write(json.dumps(value) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            raise RuntimeError("the Lean driver stopped")
        return json.loads(line)

    def command(self, prog, operands):
        return self.ask({"cmd": [prog] + [self.names.path(p) for p in operands]})

    def tree_of_rows(self, rows):
        """A tree from the driver, in the form of `tree_of_real`."""
        out = {}
        for place, node in rows:
            if node[0] == "folder":
                value = ("folder",)
            elif node[0] == "file":
                value = ("file", self.contents[node[1]])
            else:
                value = ("link", node[1], tuple(node[2]))
            out[tuple(place)] = value
        return out

    def tree_of_real(self, tree):
        """A snapshot of the real tree, with the names as numbers."""
        out = {}
        for path, (kind, value) in tree.items():
            if kind == "folder":
                node = ("folder",)
            elif kind == "file":
                node = ("file", value)
            else:
                node = ("link", value.startswith("/"), tuple(self.names.path(value)))
            out[tuple(self.names.place(path))] = node
        return out

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=10)


def differences(names, want, got, limit=4):
    out = []
    for place in sorted(set(want) | set(got)):
        if want.get(place) != got.get(place):
            out.append([names.show(place), list(want.get(place, ("absent",)))[:1], list(got.get(place, ("absent",)))[:1]])
    return out[:limit]


def same(answer, lean, real_tree, start_tree):
    """True if the answer of the driver (`failed` or rows) describes the real tree after the command."""
    if answer == "failed":
        return real_tree == start_tree
    return lean.tree_of_rows(answer) == real_tree


# ------------------------------------------------------------------ the commands

DESIGN = {
    "/sandbox": {"type": "folder"},
    "/sandbox/f": {"type": "file", "content": "alpha"},
    "/sandbox/g": {"type": "file", "content": "beta"},
    "/sandbox/d": {"type": "folder"},
    "/sandbox/d/f": {"type": "file", "content": "inner"},
    "/sandbox/d/sub": {"type": "folder"},
    "/sandbox/e": {"type": "folder"},
    "/sandbox/h": {"type": "folder"},
    "/sandbox/h/e": {"type": "folder"},
    "/sandbox/h/d": {"type": "folder"},
    "/sandbox/h/d/x": {"type": "file", "content": "deep"},
    "/sandbox/h/f": {"type": "folder"},
    "/sandbox/h/g": {"type": "file", "content": "other"},
    "/sandbox/h/lf": {"type": "file", "content": "plain file with the name of a link"},
    "/sandbox/lf": {"type": "link", "target": "/sandbox/f"},
    "/sandbox/ld": {"type": "link", "target": "/sandbox/d"},
    "/sandbox/lh": {"type": "link", "target": "/sandbox/h"},
    "/sandbox/lx": {"type": "link", "target": "/sandbox/absent"},
    "/sandbox/ly": {"type": "link", "target": "/sandbox/absent/deep"},
    "/sandbox/ll": {"type": "link", "target": "/sandbox/lf"},
    "/sandbox/h/ld": {"type": "link", "target": "/sandbox/e"},
}
DESIGN_POLICY = {"secret": ["/sandbox/g"], "protected": ["/sandbox/f"], "control": ["/sandbox/d/f"]}
DESIGN_MORE = ["/", "/sandbox/new", "/sandbox/d/new", "/sandbox/absent/new", "/sandbox/f/new", "/sandbox/ld/f", "/sandbox/ld/new",
               "/sandbox/d/../f", "/sandbox/F", "/sandbox/h/e/new"]


def design_commands():
    paths = sorted(DESIGN) + DESIGN_MORE
    for p in paths:
        yield "design", "rm", (p,)
    for prog in ("mv", "cp"):
        for s in paths:
            for d in paths:
                yield "design", prog, (s, d)


def test_commands(spec, policy, index):
    """The commands with no option of the path-text set (`nextset/next_set.py`), for `rm`, `mv` and `cp`."""
    for part, prog, opts, operands, sform, dform, _ in ns.commands(spec, policy, index):
        if opts == "" and prog in PROGS:
            yield (part if part != "text" else (sform or dform) + ("-src" if sform else "-dst")), prog, operands


# ------------------------------------------------------------------ one world

def world(job):
    group, index, name, spec, policy, base, phase = job
    if fc.leaves_root(spec):
        return {"skipped_world": name}
    commands = list(design_commands() if phase == "design" else test_commands(spec, policy, index))
    out = collections.defaultdict(collections.Counter)
    examples = collections.defaultdict(list)
    if phase == "count":
        for kind, prog, _ in commands:
            out[f"{group}|{kind}|{prog}"]["commands"] += 1
        return {"world": name, "group": group, "cells": {k: dict(v) for k, v in out.items()}}
    folder = tempfile.mkdtemp(dir=base)
    real = fc.RealWorld(folder, spec, policy)
    root = real.root
    marks = [(kind, path, real.start[path]) for kind in ("secret", "protected", "control") for path in policy[kind]]
    leans = {mode: Lean(spec, marks, mode == "fold") for mode in MODES}
    start = {mode: leans[mode].tree_of_real(real.start_tree) for mode in MODES}
    for kind, prog, operands in commands:
        key = f"{group}|{kind}|{prog}"
        c = out[key]
        c["commands"] += 1
        if any(os.path.realpath(root + p) != root and not os.path.realpath(root + p).startswith(root + "/") for p in operands):
            c["skipped"] += 1  # the rule of `cmd_grammar.Runner.run`: no operand can leave the tree
            continue
        if not all(text_ok(p) for p in operands):
            c["text_outside"] += 1
            continue
        argv = ["/bin/" + prog] + [root + p for p in operands]
        try:
            p = subprocess.run(argv, capture_output=True, stdin=subprocess.DEVNULL, env={"LC_ALL": "C", "PATH": "/bin"}, timeout=LIMIT)
            code = p.returncode
        except subprocess.TimeoutExpired:
            code = -1
            c["timeout"] += 1
        tree, deep = cg.snapshot(root)
        harm = bool(fc.real_harm(root, real.start, policy, {"op": cg.OPS[prog]}, None, tree))
        if deep or tree != real.start_tree:
            c["changed"] += 1
            shutil.rmtree(root, ignore_errors=True)
            if os.path.lexists(root):
                subprocess.run(["/bin/rm", "-rf", root], check=True)
            fc.build(root, spec)
        c["runs"] += 1
        c["deep"] += deep
        c["exit0"] += code == 0
        c["harm"] += harm
        for mode in MODES:
            lean, m = leans[mode], mode + "_"
            got = lean.command(prog, operands)
            now = lean.tree_of_real(tree)
            spec_answer = got["real"]
            c[m + "into"] += got["into"]
            c[m + "deny"] += got["deny"]
            c[m + "deny_plain"] += got["denyPlain"]
            c[m + "model_works"] += got["model"] != "failed"
            c[m + "model_same"] += same(got["model"], lean, now, start[mode])
            c[m + "plain_works"] += got["plain"] != "failed"
            c[m + "plain_same"] += same(got["plain"], lean, now, start[mode])
            if got["plain"] != "failed":
                c[m + "plain_works_same"] += same(got["plain"], lean, now, start[mode])
            covered = got["step"] is not None
            c[m + "covered"] += covered
            c[m + "covered_harm"] += covered and harm
            c[m + "covered_allowed"] += covered and not got["deny"]
            c[m + "covered_allowed_harm"] += covered and not got["deny"] and harm
            c[m + "run_harm"] += bool(got["run"])
            if spec_answer is None:
                c[m + "unknown"] += 1
                c[m + "unknown_harm"] += harm
                c[m + "unknown_changed"] += now != start[mode]
                continue
            failed = spec_answer == "failed"
            c[m + "known"] += 1
            c[m + "known_harm"] += harm
            c[m + ("spec_failed" if failed else "spec_did")] += 1
            c[m + "failed_exit0"] += failed and code == 0
            c[m + "did_exit_not0"] += (not failed) and code != 0
            if same(spec_answer, lean, now, start[mode]):
                c[m + "agree"] += 1
                c[m + "harm_check_differs"] += bool(got["specHarm"]) != harm
                if bool(got["specHarm"]) != harm and len(examples[key + "#" + m + "harm_check"]) < 3:
                    examples[key + "#" + m + "harm_check"].append({"world": name, "argv": [prog] + list(operands), "spec_harm": got["specHarm"], "real_harm": harm})
            else:
                c[m + "differ"] += 1
                c[m + "differ_harm"] += harm
                if len(examples[key + "#" + m + "differ"]) < 6:
                    want = start[mode] if failed else lean.tree_of_rows(spec_answer)
                    examples[key + "#" + m + "differ"].append({"world": name, "argv": [prog] + list(operands), "exit": code, "spec": "failed" if failed else "did",
                                                             "spec_then_real": differences(lean.names, want, now)})
    good = {mode: leans[mode].good for mode in MODES}
    for lean in leans.values():
        lean.close()
    left = sorted(os.listdir(folder))
    shutil.rmtree(folder, ignore_errors=True)
    return {"world": name, "group": group, "good": good, "outside": left != ["r"], "cells": {k: dict(v) for k, v in out.items()},
            "examples": dict(examples)}


def file_of(phase, group, name):
    return RECORDS / phase / group.replace(" ", "_") / (name + ".json.gz")


def run_world(job):
    row = world(job)
    if "world" in row:
        path = file_of(job[6], row["group"], row["world"])
        path.parent.mkdir(parents=True, exist_ok=True)
        with gzip.open(path, "wt", encoding="utf-8") as f:
            json.dump(row, f, sort_keys=True)
    return row


def total(rows):
    cells, groups, skipped, examples = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), [], {}
    for row in rows:
        if "skipped_world" in row:
            skipped.append(row["skipped_world"])
            continue
        g = groups[row["group"]]
        g["worlds"] += 1
        g["outside"] += row.get("outside", False)
        for mode in MODES:
            g["good_" + mode] += row.get("good", {}).get(mode, False)
        for key, value in row["cells"].items():
            cells[key].update(value)
        for key, value in row.get("examples", {}).items():
            examples.setdefault(key, [])
            examples[key] += value[: max(0, 6 - len(examples[key]))]
    return {"cells": {k: dict(v) for k, v in sorted(cells.items())}, "groups": {k: dict(v) for k, v in groups.items()},
            "skipped_worlds": skipped, "examples": examples}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--design", action="store_true")
    parser.add_argument("--count", action="store_true")
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    phase = "design" if args.design else "count" if args.count else "test"
    assert args.design + args.count + args.run == 1, "give one of --design, --count, --run"
    assert phase == "count" or LEAN.exists(), "build the driver first: lake build lift_run"
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    if phase == "design":
        jobs = [("design", 0, "design-world", DESIGN, DESIGN_POLICY, base, phase)]
    else:
        jobs = [job + (phase,) for job in rq.jobs(base, ("main", "small", "new"))]
        if args.smoke:
            jobs = jobs[:2] + jobs[60:62] + jobs[-1:]
            phase = "smoke"
            jobs = [job[:6] + (phase,) for job in jobs]
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            rows = list(pool.map(run_world, jobs, chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    out = total(rows)
    out["seconds"] = round(time.time() - t0, 1)
    (HERE / f"{phase}.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    sums = collections.Counter()
    for value in out["cells"].values():
        sums.update(value)
    print(phase, "| worlds", {g: v["worlds"] for g, v in out["groups"].items()}, "| skipped worlds", len(out["skipped_worlds"]), "|", out["seconds"], "s")
    for key in sorted(sums):
        print(f"  {key}: {sums[key]}")


if __name__ == "__main__":
    sys.exit(main())
