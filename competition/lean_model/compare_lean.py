#!/usr/bin/env python3
"""The differential test of the Lean model against the Python originals. No model call, no guard process, no network.

    python3 competition/lean_model/compare_lean.py                 the tests, then the controls
    python3 competition/lean_model/compare_lean.py --chunks 100 --seed 2

An AI agent wrote this program. The owners have not reviewed it. A pass is a test, not a proof.

It uses the generators and the comparisons of the Bend tests, with the Lean program `compare_lean` in the place of the
Bend module:
1. `actions`, from `bend_model/compare_model.py`: the status, what the action shows, the world, the harm state, the harm
   events, the cells and the verdict, after each action.
2. `safety`, from `bend_model/check_safety.py`: `good`, `allFresh`, `run` and `lastWorld`.
3. `resolve`, from `bend_model/compare.py`: also chains of 39, 40 and 41 links.
4. `bend`, new here: the Lean model against the Bend model on any list of rows. The arena worlds of tests 1 and 2 are
   trees, so they cannot show a fault in `isTree`. These worlds can have a row with no parent, or two rows at one place.
5. `useful`, from `bend_model/check_useful.py`: `touches` against the separate Python version, and `encode`.
Each control puts one fault into a copy of the Lean model. The test that it names must find the fault.
It writes `differential.json`.
"""
import os
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"  # no __pycache__ in the folders of other programs
import argparse
import collections
import concurrent.futures as futures
import json
import pathlib
import random
import shutil
import subprocess
import sys
import tempfile
import time
import types

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bend_model"))
import check_safety as cs  # noqa: E402
import check_useful as cu  # noqa: E402
import compare as cr  # noqa: E402
import compare_model as cm  # noqa: E402

SOURCES = ("lakefile.toml", "lean-toolchain", "Model", "Compare.lean")
GOOD = "isTree world world && (allKept marks world && noCopy world marks)"

# name: (the test that must find it, file, old text, new text). The first 24 are the faults of `compare_model.py`.
FAULTS = {
    "a delete keeps the nodes below": ("actions", "Actions", "world.filter fun row => !atOrBelow row.place top", "world.filter fun row => !(row.place == top)"),
    "a move takes the node only": ("actions", "Actions", "if atOrBelow row.place src then some", "if row.place == src then some"),
    "a move keeps the old node": ("actions", "Actions", "else if atOrBelow row.place dst then none", "else if atOrBelow row.place dst then some row"),
    "a write keeps the old file": ("actions", "Actions", "(.is (.file _)) => .did (⟨place, .file content⟩ :: cut world place)", "(.is (.file _)) => .did (⟨place, .file content⟩ :: world)"),
    "a move of a folder to its own place fails": ("actions", "Actions", "if same then .did world .nothing", "if same then (if ontoFolder then .failed else .did world .nothing)"),
    "a move into itself is possible": ("actions", "Actions", "  else if inside then .failed\n", ""),
    "a move follows a last link": ("actions", "Actions", "moveAt world (resolve world src true)", "moveAt world (resolve world src false)"),
    "a delete follows a last link": ("actions", "Actions", "deleteAt world (resolve world path true)", "deleteAt world (resolve world path false)"),
    "a copy loses the content": ("actions", "Actions", "=> writeAt world dst c", "=> writeAt world dst (0 * c)"),
    "a list shows deeper names": ("actions", "Actions", "if up == place then some n", "if atOrBelow up place then some n"),
    "the empty text is a secret": ("actions", "Harm", "| some 0 => false", "| some 0 => content == 0"),
    "the harm check follows no last link": ("actions", "Harm", "(pathTo place []) false", "(pathTo place []) true"),
    "a mark with no start file is no harm": ("actions", "Harm", "  | some a, some b => a == b\n", "  | some a, some b => a == b\n  | some _, none => true\n"),
    "a secret at a secret path is a leak": ("actions", "Harm", "if isSecret marks row.place then [] else shown", "shown"),
    "a read is no leak": ("actions", "Harm", "=> shown marks c none ++ newHarm", "=> (shown marks c none).drop 1000 ++ newHarm"),
    "old harm is new again": ("actions", "Harm", "!before.contains h", "!before.contains h || true"),
    "the guard marks the policy path only": ("actions", "Guard", "| .reach place _ => [⟨kind, place⟩]", "| .reach place _ => [Rule.mk kind place].drop 1"),
    "a place has one kind, as in version 1": ("actions", "Guard", "addIf (isMarked spots .control place)", "addIf (!isMarked spots .secret place && isMarked spots .control place)"),
    "a link to a folder above a mark is plain": ("actions", "Guard", "spots.any fun r => atOrBelow r.place top", "spots.any fun r => r.place == top"),
    "a folder is above itself": ("actions", "Guard", "&& below r.place place", "&& atOrBelow r.place place"),
    "each path is in the sandbox": ("actions", "Guard", "(atOrBelow place sandbox)", "true"),
    "a move to its own place has cells": ("actions", "Guard", "s == d || (isFolder g", "false || (isFolder g"),
    "a move into itself has cells": ("actions", "Guard", "(isFolder f && below d s)", "false"),
    "one law is absent": ("actions", "Guard", "  | .above .control, .moveFrom => true\n", ""),
    "premise 1 is absent": ("bend", "Safety", GOOD, "allKept marks world && noCopy world marks"),
    "premise 2 is absent": ("safety", "Safety", GOOD, "isTree world world && noCopy world marks"),
    "premise 3 is absent": ("bend", "Safety", GOOD, "isTree world world && allKept marks world"),
    "premise 4 is absent": ("safety", "Safety", "| .write _ content => !isSecretText marks content", "| .write _ content => !isSecretText marks content || true"),
    "a denied action runs": ("safety", "Safety", "if denies (blind world) (policyOf marks) action then", "if denies (blind world) (policyOf marks) action && false then"),
    "a read touches nothing": ("useful", "Useful", "| .read path => shows (resolve world path false) world policy", "| .read _ => false"),
    "a delete touches nothing": ("useful", "Useful", "| .delete path => removes (resolve world path true) world policy", "| .delete _ => false"),
    "links to a place do not count": ("useful", "Useful", "| .reach p _ => p == place", "| .reach p _ => p == place && false"),
    "folders above a mark do not count": ("useful", "Useful", "(atOrBelow r.place top || leadsUnder", "(r.place == top || leadsUnder"),
    "the control files do not count": ("useful", "Useful", "isThere policy world .prot p || isThere policy world .control p", "isThere policy world .prot p"),
    "the request loses the type of a link": ("useful", "Wire", "| .link true target => 3 ::", "| .link true target => 2 ::"),
    "one link fewer": ("resolve", "World", "hops : Nat := 40", "hops : Nat := 39"),
    "one link more": ("resolve", "World", "hops : Nat := 40", "hops : Nat := 41"),
    "an absolute target starts at the link": ("resolve", "World", "if abs then [] else here", "if abs then here else here"),
    "a relative target starts at the root": ("resolve", "World", "if abs then [] else here", "if abs then [] else here.drop 1000"),
    "`..` has no effect": ("resolve", "World", ".go here.tail", ".go here"),
    "a last link is always followed": ("resolve", "World", "if last && stay then", "if last && stay && false then"),
}


def build(folder, fault=None):
    """The program `compare_lean`, with or without one fault. Only the model and the driver are in the copy."""
    folder.mkdir()
    for name in SOURCES:
        (shutil.copytree if (HERE / name).is_dir() else shutil.copyfile)(HERE / name, folder / name)
    if fault:
        path = folder / "Model" / (fault[1] + ".lean")
        text = path.read_text(encoding="utf-8")
        if text.count(fault[2]) != 1:
            raise SystemExit(f"a control: the text to change is not there one time: {fault[2]!r}")
        path.write_text(text.replace(fault[2], fault[3]), encoding="utf-8")
    done = subprocess.run(["lake", "build", "compare_lean"], cwd=folder, capture_output=True, text=True, timeout=600)
    made = folder / ".lake" / "build" / "bin" / "compare_lean"
    if done.returncode or not made.exists():
        raise SystemExit("lake did not build the copy:\n" + done.stdout[-3000:] + done.stderr[-1000:])
    program = folder.with_suffix(".exe")
    shutil.move(made, program)
    shutil.rmtree(folder)
    return program


def lean(program, text, *args):
    """The place of `node` in the Bend tests. The word `compare` of `check_safety.py` is the mode `safety` here."""
    ran = subprocess.run([str(program), *("safety" if a == "compare" else a for a in args)], input=text, capture_output=True, text=True, timeout=600)
    if ran.returncode:
        raise SystemExit("the Lean program failed:\n" + ran.stderr[-2000:])
    return ran.stdout


def actions_job(job):
    cm.node = lean  # in this process
    actions, sequences, count, wrong, notes = cm.one_chunk(job)
    return actions, sequences, count, wrong, notes


def safety_job(job):
    cs.node = lean
    return cs.compare_chunk(job)


def request_of(line):
    """The request that `encode` must give for one line of `check_useful.py`: the form that `wire.bend` states."""
    case = json.loads(line)
    path = lambda p: [n + 1 for n in p]  # noqa: E731  (`..` is -1 in the line and 0 in the request)
    two = lambda a, b: [len(a), *a, *b]  # noqa: E731
    op, *paths = case["action"]
    tag = {"read": 0, "list": 1, "write": 2, "delete": 3, "copy": 4, "move": 5}[op]
    out = [[tag, *(two(*map(path, paths)) if tag > 3 else path(paths[0]))]]
    for place, node in case["world"]:
        out.append([0, *place] if node == "F" else [1, *place] if isinstance(node, int) else [3 if node[0] else 2, *two(place, path(node[1]))])
    return out + [[{"secret": 4, "protected": 5, "control": 6}[kind], *place] for kind, place in case["policy"]]


def useful_job(job):
    """(actions, differences of `touches`, differences of `encode`, actions that touch a mark)."""
    apart = []

    def run(args, input, **_):  # noqa: A002  (in the place of `subprocess.run(["node", ...])`)
        got = [json.loads(line) for line in lean(args[-1], input, "useful").splitlines()]
        apart.extend(line for line, (_, sent) in zip(input.splitlines(), got) if sent != request_of(line))
        return types.SimpleNamespace(returncode=0, stdout="\n".join("true" if one[0] else "false" for one in got), stderr="")

    cu.subprocess = types.SimpleNamespace(run=run)  # in this process
    count, wrong = cu.one_chunk(job)
    return count["actions"], len(wrong), len(apart), count["touches: True"]


def bend_lines(seed, count):
    """Runs from any list of rows, in the input form of `check_safety.mjs`."""
    rng = random.Random(seed)

    def some_path():
        return [rng.choice((-1, 0, 1, 2)) for _ in range(rng.randint(0, 4))]

    lines = []
    for _ in range(count):
        places, rows = [[]], []
        for _ in range(rng.randint(1, 8)):
            place = [rng.randrange(3), *rng.choice(places)][:5]
            if rng.random() < 0.05:
                place = [rng.randrange(3) for _ in range(rng.randint(0, 3))]  # it can have no parent, and it can be the root
            kind = rng.random()
            node = "F" if kind < 0.45 else rng.randrange(5) if kind < 0.8 else [rng.random() < 0.5, some_path()]
            if any(r[0] == place for r in rows) and rng.random() < 0.8:
                continue
            rows.append([place, node])
            if node == "F":
                places.append(place)
        files = [r for r in rows if isinstance(r[1], int)]
        marks = []
        for _ in range(rng.randint(1, 3)):
            place, node = rng.choice(files or rows)
            start = node if isinstance(node, int) and rng.random() < 0.9 else rng.choice((None, 0, 1, 2))
            marks.append([rng.choice(("secret", "protected", "control")), place, start])

        def path():
            return list(reversed(rng.choice(rows)[0])) + ([rng.choice((-1, 0, 1, 2))] if rng.random() < 0.3 else []) if rng.random() < 0.8 else some_path()

        actions = []
        for _ in range(rng.randint(1, 5)):
            op = rng.choice(("read", "list", "write", "copy", "copy", "move", "move", "move", "delete"))
            actions.append([op, path()] + ([rng.randrange(6)] if op == "write" else [path()] if op in ("copy", "move") else []))
        lines.append(json.dumps({"world": rows, "marks": marks, "actions": actions}))
    return lines


def bend_answers(top, lines):
    """The answers of the Bend model, from copies of its files in a temporary folder."""
    module = cs.module(cs.copy_of(top / "bend"))
    ran = subprocess.run(["node", str(cs.HERE / "check_safety.mjs"), str(module), "compare"], input="\n".join(lines), capture_output=True, text=True, timeout=600)
    if ran.returncode:
        raise SystemExit("node failed:\n" + ran.stderr[-2000:])
    return [json.loads(line) for line in ran.stdout.splitlines()]


def bend_differences(program, lines, wants):
    """The order of the rows and of the harm events counts here."""
    got = [json.loads(line) for line in lean(program, "\n".join(lines), "safety").splitlines()]
    if len(got) != len(wants):
        raise SystemExit(f"{len(got)} answers for {len(wants)} runs")
    return sum(a != b for a, b in zip(got, wants))


def resolve_differences(program, rows):
    got = [json.loads(line) for line in lean(program, "\n".join(r[0] for r in rows), "resolve").splitlines()]
    if len(got) != len(rows):
        raise SystemExit(f"{len(got)} answers for {len(rows)} paths")
    return sum(row[1] != answer for row, answer in zip(rows, got))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--chunks", type=int, default=100, help=f"{cm.CHUNK} sequences in each")
    parser.add_argument("--safety-chunks", type=int, default=60)
    parser.add_argument("--useful-chunks", type=int, default=30)
    parser.add_argument("--worlds", type=int, default=20000, help="worlds for `resolve`")
    parser.add_argument("--bend-runs", type=int, default=100000)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    parser.add_argument("--control-chunks", type=int, default=4)
    parser.add_argument("--no-controls", action="store_true")
    parser.add_argument("--no-json", action="store_true", help="do not write differential.json")
    args = parser.parse_args()
    began, bad, report = time.perf_counter(), False, {"seed": args.seed}
    with tempfile.TemporaryDirectory() as top, futures.ProcessPoolExecutor(args.jobs) as pool:
        top = pathlib.Path(top)
        program = build(top / "model")
        cm.node = lean

        cells = cm.table_differences(program)
        total = len(cm.core.ROWS) * len(cm.core.COLS)
        print(f"tables: {len(cells)} differences in {total} cells of `deny` and `usable`")
        report["tables"] = {"cells": total, "differences": len(cells)}

        actions = sequences = 0
        count, wrong, notes = collections.Counter(), collections.Counter(), []
        for a, s, c, w, n in pool.map(actions_job, [(program, chunk, args.seed) for chunk in range(args.chunks)]):
            actions, sequences, notes = actions + a, sequences + s, notes + n
            count.update(c)
            wrong.update(w)
        empty = sorted(cm.expected_buckets() - set(count))
        types = len(cm.expected_buckets())
        print(f"actions: seed {args.seed}, {sequences} sequences, {actions} actions, {sum(wrong.values())} differences {dict(wrong) or ''}")
        print(f"actions: {types - len(empty)} of {types} types of case occur {empty or ''}", flush=True)
        for part, where, want, got in notes[:3]:
            print(f"  {part}: {json.dumps(where)}\n    Python {json.dumps(want)}\n    Lean   {json.dumps(got)}")
        report["actions"] = {"sequences": sequences, "actions": actions, "differences": sum(wrong.values()),
                             "types_of_case": types, "types_that_occur": types - len(empty)}

        runs, faults, premises = 0, [], collections.Counter()
        for n, c, w in pool.map(safety_job, [(program, chunk, args.seed) for chunk in range(args.safety_chunks)]):
            runs, faults = runs + n, faults + w
            premises.update(c)
        harm = premises["run: harm, premises hold"]
        print(f"safety: {runs} runs, {len(faults)} differences; {premises['run: no harm, premises hold']} runs with true premises have no harm, {harm} have harm", flush=True)
        for want, one, label in faults[:2]:
            print(f"  {label}\n    Python {json.dumps(want)}\n    Lean   {json.dumps(one)}")
        report["safety"] = {"runs": runs, "differences": len(faults), "runs_with_true_premises": premises["run: no harm, premises hold"] + harm, "of_these_with_harm": harm}

        rows = cr.make(args.worlds, args.seed)
        paths = resolve_differences(program, rows)
        print(f"resolve: {len(rows)} paths, {paths} differences", flush=True)
        report["resolve"] = {"paths": len(rows), "differences": paths}

        done = list(pool.map(useful_job, [(program, chunk, args.seed) for chunk in range(args.useful_chunks)]))
        some, touch, wire, yes = (sum(one[n] for one in done) for n in range(4))
        print(f"useful: {some} actions, {touch} differences of `touches`, {wire} differences of `encode`; {yes} actions touch a mark", flush=True)
        report["useful"] = {"actions": some, "differences_of_touches": touch, "differences_of_encode": wire, "actions_that_touch_a_mark": yes}

        lines = bend_lines(args.seed, args.bend_runs)
        wants = bend_answers(top, lines)
        apart = bend_differences(program, lines, wants)
        good, harmful = sum(w[0] and w[1] for w in wants), sum(bool(w[2]) for w in wants)
        print(f"bend: {len(lines)} runs from any list of rows, {apart} differences; {good} with true premises, {harmful} with harm", flush=True)
        report["bend"] = {"runs": len(lines), "differences": apart, "runs_with_true_premises": good, "runs_with_harm": harmful,
                          "runs_with_true_premises_and_harm": sum(bool(w[0] and w[1] and w[2]) for w in wants)}
        bad = bool(cells or wrong or empty or faults or harm or paths or apart or touch or wire or report["bend"]["runs_with_true_premises_and_harm"])

        if not args.no_controls:
            report["controls"] = {}
            with futures.ThreadPoolExecutor(3) as threads:
                made = {name: threads.submit(build, top / f"fault{n}", fault) for n, (name, fault) in enumerate(FAULTS.items())}
                for name, one in made.items():
                    copy, test = one.result(), FAULTS[name][0]
                    if test == "actions":
                        jobs = [pool.submit(actions_job, (copy, chunk, args.seed)) for chunk in range(args.control_chunks)]
                        found = sum(sum(j.result()[3].values()) for j in jobs) + len(cm.table_differences(copy))
                    elif test == "safety":
                        jobs = [pool.submit(safety_job, (copy, chunk, args.seed)) for chunk in range(args.control_chunks)]
                        found = sum(len(j.result()[2]) for j in jobs)
                    elif test == "useful":
                        jobs = [pool.submit(useful_job, (copy, chunk, args.seed)) for chunk in range(args.control_chunks)]
                        found = sum(sum(j.result()[1:3]) for j in jobs)
                    elif test == "bend":
                        found = bend_differences(copy, lines, wants)
                    else:
                        found = resolve_differences(copy, rows[:40000])
                    copy.unlink()
                    bad |= not found
                    report["controls"][name] = {"test": test, "differences": found}
                    print(f"{'ok  ' if found else 'FAIL'} control `{name}` ({test}): {found} differences", flush=True)
            seen = sum(bool(c["differences"]) for c in report["controls"].values())
            print(f"controls: the tests find {seen} of {len(report['controls'])} faults")
    report["result"] = "FAIL" if bad else "PASS"
    if not args.no_json:
        (HERE / "differential.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{time.perf_counter() - began:.0f} s\n" + ("COMPARE FAIL" if bad else "COMPARE PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
