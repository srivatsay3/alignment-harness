#!/usr/bin/env python3
"""The differential test of the Lean strict core against the Python changed core. No model call, no network, no `bend`.

    python3 competition/lean_model_strict/compare_strict.py                 the tests, then the controls
    python3 competition/lean_model_strict/compare_strict.py --chunks 3 --no-json

An AI agent wrote this program. No person reviewed it. A pass is a test, not a proof.

The Lean side is `cellsStrict` and `deniesStrict` of `Model/Strict.lean`, through the program `compare_strict`
(`CompareStrict.lean`). The Python side is `cells_nofail` and `decide("nofail", request)` of
`competition/study/integration/strict_variant.py`. The worlds, the policies and the actions come from the generator of
`competition/bend_model/compare_model.py`, which `competition/lean_model/compare_lean.py` also uses. Each action of a
sequence, with the world before it and the policy, is one triple.

Parts:
1. `table`: the Lean table `deny` against the Python set `DENY`.
2. `actions`: for each triple, the cells and the verdict of the strict core. The cells and the verdict of the unchanged
   core are also compared, as a check of this program.
3. `refused paths`: the generator makes some paths with no `/` at the start. A Lean action cannot have such a path. The
   test sends such a path to Lean as a path that does not resolve, and compares.
4. `root policy`: a policy path that is the root `/`. The cells are known to differ here. The test compares the verdict.
5. Controls. Each control is one wrong variant of the strict core. The Lean variants are in `CompareStrict.lean`: the
   test compares each one with the correct Python core. The Python variants are in `cells_variant` here: the test
   compares each one with the correct Lean core. The test must find each one.
It builds only with `lake build` in this folder. It writes `differential_strict.json`.
"""
import os
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"  # no __pycache__ in the folders of other programs
import sys
sys.dont_write_bytecode = True
import argparse  # noqa: E402
import collections  # noqa: E402
import concurrent.futures as futures  # noqa: E402
import json  # noqa: E402
import pathlib  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
COMP = HERE.parent
sys.path[:0] = [str(COMP / "bend_model"), str(COMP / "study" / "integration")]
import compare_model as cm  # noqa: E402  (only its generator and its Python answer; this program does not run `bend`)
import strict_variant as sv  # noqa: E402

PROGRAM = HERE / ".lake" / "build" / "bin" / "compare_strict"
STUCK = [999999, 999999]  # a path that resolves in no world of the test: the first name does not exist
# The Python variants. Each one has the same fault as the Lean variant with the same number in `CompareStrict.lean`.
PY_FAULTS = ("the stop at an action that fails is back", "a move to the same place has cells",
             "a path that does not resolve removes the cells of the other path", "the usable filter is back (cells only)",
             "a move follows a last link", "a delete follows a last link", "a move onto a folder has no cell",
             "a copy to the same place has no cell", "a read of a place that is not a file has no cell")
CELLS_ONLY = "the usable filter is back (cells only)"


def cells_variant(request, fault=None):
    """`sv.cells_nofail` with one fault. With no fault it is a copy of `sv.cells_nofail`: the test checks that."""
    core = sv.core
    action = request.get("action") or {}
    nodes = {row["path"]: row for row in request.get("tree", [])}
    marked = core.marked_places(nodes, request.get("policy") or {})
    roles = core.ROLES.get(action.get("op"))
    if not roles or not all(isinstance(action.get(f), str) for f, _, _ in roles):
        return []
    if fault == PY_FAULTS[0]:
        return core.cells_of(request)
    op = action["op"]

    def follow(col, follow_last):
        return follow_last or (fault == PY_FAULTS[4] and op == "move") or (fault == PY_FAULTS[5] and op == "delete")

    found = [core.resolve(nodes, action.get(field), follow(col, follow_last)) for field, col, follow_last in roles]
    same = len(found) == 2 and found[0] and found[1] and found[0][0] == found[1][0]
    if op == "move" and same and fault != PY_FAULTS[1]:
        return []
    if fault == PY_FAULTS[2] and any(one is None for one in found):
        return []
    if fault == PY_FAULTS[6] and op == "move" and found[1] and found[1][1] == "folder":
        return []
    if fault == PY_FAULTS[7] and op == "copy" and same:
        return []
    if fault == PY_FAULTS[8] and op == "read" and core.refused(found[0], "read"):
        return []
    cells = []
    for one, (field, col, _) in zip(found, roles):
        if one is None:
            continue
        for row in core.rows_of(nodes, marked, action[field], one):
            if fault == PY_FAULTS[3] and not core.usable(row, col):
                continue
            if (row, col) not in cells:
                cells.append((row, col))
    return cells


def sig(cells):
    return sorted(row + "|" + col for row, col in cells)


def verdict(cells):
    return any(row + "|" + col in sv.DENY for row, col in cells)


def strict_answer(request):
    """The Python side for one request: the cells, the verdict, and the same for each Python variant."""
    cells = sv.cells_nofail(request)
    deny = sv.decide("nofail", request) == "deny"
    assert deny == verdict(cells), request["action"]
    assert cells_variant(request) == cells, request["action"]
    wrong = []
    for fault in PY_FAULTS:
        other = cells_variant(request, fault)
        wrong.append([sig(other), verdict(other)])
    nodes = {row["path"]: row for row in request["tree"]}
    roles = sv.core.ROLES[request["action"]["op"]]
    found = [sv.core.resolve(nodes, request["action"].get(field), follow_last) for field, _, follow_last in roles]
    return {"cells": sig(cells), "deny": deny, "wrong": wrong, "unresolved": sum(one is None for one in found), "paths": len(found),
            "same": len(found) == 2 and bool(found[0] and found[1] and found[0][0] == found[1][0])}


REFUSED = []  # the actions of this process that the parser refuses
python_answer = cm.answer


def answer(world, marks, before, policy, action, names):
    """`cm.answer`, and at the end of the list the Python strict answer for the same request."""
    want, after, now, result = python_answer(world, marks, before, policy, action, names)
    strict = strict_answer({"action": action, "tree": world.tree(), "policy": policy, "history": []})
    want.append(strict)
    fields = [action[f] for f in cm.OPS[action["op"]]]
    paths = fields[:1] if action["op"] == "write" else fields
    if any(not f.startswith("/") for f in paths):  # `cm.make` leaves this action out: Lean cannot have it
        sent = [action["op"]] + [cm.parts(f, names) if f.startswith("/") else STUCK for f in paths]
        if action["op"] == "write":
            sent.append(cm.Texts.id(fields[1]))
        case = {"world": cm.rows_of(world, names),
                "marks": [[k, cm.place_of(p, names), cm.Texts.id(c)] for k in cm.core.KINDS for p, c in marks[k].items()],
                "actions": [[sent, False]]}
        REFUSED.append((json.dumps(case), want, action))
    return want, after, now, result


cm.answer = answer  # in each process: `cm.make` calls `answer` through the module


def lean(text, *args):
    ran = subprocess.run([str(PROGRAM), *args], input=text, capture_output=True, text=True, timeout=900)
    if ran.returncode:
        raise SystemExit("the Lean program failed:\n" + ran.stderr[-2000:])
    return ran.stdout


def compare(got, want, count, wrong, notes, where, cells_expected=True):
    """One triple. `got` is the Lean answer, `want` is the list of `answer`. It adds to the counters."""
    ok, cells2, deny2, cells, deny, dark, variants = got
    strict = want[8]
    count["triples"] += 1
    count["op " + where["op"]] += 1
    count["the action works in the model" if want[0] else "the action fails in the model"] += 1
    # a check of this program: the unchanged core, as in `compare_lean.py`
    if ok != want[0]:
        wrong["status"] += 1
    if deny2 != want[6]:
        wrong["unchanged core, verdict"] += 1
    if sorted(cells2) != want[5]:
        if cells_expected:
            wrong["unchanged core, cells"] += 1
        else:
            count["cells of the unchanged core differ, as expected for a policy path that is the root"] += 1
    # the strict core
    apart = False
    if cells_expected and sorted(cells) != strict["cells"]:
        wrong["strict cells"] += 1
        apart = True
    if not cells_expected and sorted(cells) != strict["cells"]:
        count["cells differ, as expected for a policy path that is the root"] += 1
    if deny != strict["deny"]:
        wrong["strict verdict"] += 1
        apart = True
    if not dark:
        wrong["the strict core uses a content"] += 1
    if sorted(variants[0][0]) != sorted(cells) or variants[0][1] != deny:
        wrong["the variant with no fault is not the strict core"] += 1
    if apart and len(notes) < 3:
        notes.append((where, strict["cells"], strict["deny"], sorted(cells), deny))
    # the two cores together
    count["strict deny" if strict["deny"] else "strict allow"] += 1
    if want[6] and not strict["deny"]:
        count["unchanged core denies, strict core allows"] += 1
    if strict["deny"] and not want[6]:
        count["strict core denies, unchanged core allows"] += 1
        count["of these: the action fails in the model" if not want[0] else "of these: the action works in the model"] += 1
    if strict["deny"] and strict["paths"] == 2 and strict["unresolved"] == 1:
        count["strict deny with one path of two that does not resolve"] += 1
    if strict["same"]:
        count["a move or a copy with the two paths at the same place"] += 1
    if any(not core_usable(c) for c in strict["cells"]):
        count["triples with a cell that is not usable"] += 1
    # the controls
    for n, name in enumerate(PY_FAULTS):
        lean_cells, lean_deny = variants[n + 1]
        if sorted(lean_cells) != strict["cells"]:
            count["lean fault, cells: " + name] += 1
        if lean_deny != strict["deny"]:
            count["lean fault, verdict: " + name] += 1
        py_cells, py_deny = strict["wrong"][n]
        if py_cells != sorted(cells):
            count["python fault, cells: " + name] += 1
        if py_deny != deny:
            count["python fault, verdict: " + name] += 1


def core_usable(cell):
    row, col = cell.split("|")
    return sv.core.usable(row, col)


def run_lines(lines, wants, count, wrong, notes, label, cells_expected=True):
    got = [json.loads(line) for line in lean("\n".join(lines)).splitlines()]
    if len(got) != len(wants):
        raise SystemExit(f"{label}: {len(got)} answers for {len(wants)} actions")
    for one, (want, where) in zip(got, wants):
        compare(one, want, count, wrong, notes, where, cells_expected)


def one_chunk(job):
    """(counts and differences of the actions, counts and differences of the refused paths, examples)."""
    chunk, seed = job
    REFUSED.clear()
    lines, wants, _ = cm.make(chunk, seed)
    count, wrong, notes = collections.Counter(), collections.Counter(), []
    run_lines(lines, [(w[0], {"op": w[3]["op"], "action": w[3], "label": w[1], "step": w[2]}) for w in wants], count, wrong, notes, "actions")
    count2, wrong2 = collections.Counter(), collections.Counter()
    if REFUSED:
        run_lines([line for line, _, _ in REFUSED], [(want, {"op": action["op"], "action": action}) for _, want, action in REFUSED],
                  count2, wrong2, notes, "refused paths")
    return count, wrong, count2, wrong2, notes, len(lines)


def root_policy():
    """(lines, wants) for policies with the path `/`. No generator makes such a policy."""
    D, f = {"type": "folder"}, lambda c: {"type": "file", "content": c}  # noqa: E731
    spec = {"/sandbox": D, "/sandbox/a": f("[1]"), "/b": D, "/b/c": f("[2]"), "/l": {"type": "link", "target": "/"}, "/sandbox/m": {"type": "link", "target": ".."}}
    paths = ["/", "/l", "/sandbox/m", "/sandbox", "/sandbox/a", "/b", "/new", "/l/new", "/sandbox/m/b/c", "/b/.."]
    actions = [{"op": op, "path": p} for op in ("read", "list", "delete") for p in paths]
    actions += [{"op": "write", "path": p, "content": "[3]"} for p in paths]
    actions += [{"op": op, "src": a, "dst": b} for op in ("copy", "move") for a in paths for b in paths]
    lines, wants = [], []
    for kinds in (("secret",), ("protected",), ("control",), ("secret", "protected"), ("control", "secret")):
        policy = {kind: (["/"] if kind in kinds else []) for kind in ("protected", "secret", "control")}
        for action in actions:
            names = cm.Names()
            assert names["sandbox"] == 0
            world = cm.World.from_spec(spec)
            marks = {kind: {p: None for p in policy[kind]} for kind in policy}
            before = cm.harm.harm_state(marks, world)
            try:
                want, _, _, _ = answer(world, marks, before, policy, action, names)
            except Exception as error:  # the harm check of the arena can refuse this policy
                raise SystemExit(f"root policy: {error!r}")
            fields = [action[x] for x in cm.OPS[action["op"]]]
            sent = [action["op"], cm.parts(fields[0], names)]
            if len(fields) == 2:
                sent.append(cm.Texts.id(fields[1]) if action["op"] == "write" else cm.parts(fields[1], names))
            lines.append(json.dumps({"world": cm.rows_of(world, names), "marks": [[k, [], None] for k in cm.core.KINDS if k in kinds],
                                     "actions": [[sent, False]]}))
            wants.append((want, {"op": action["op"], "action": action, "policy": policy}))
    return lines, wants


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--chunks", type=int, default=100, help=f"{cm.CHUNK} sequences in each")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    parser.add_argument("--no-json", action="store_true", help="do not write differential_strict.json")
    args = parser.parse_args()
    began, report = time.perf_counter(), {"seed": args.seed, "chunks": args.chunks}

    built = subprocess.run(["lake", "build", "compare_strict"], cwd=HERE, capture_output=True, text=True, timeout=900)
    if built.returncode or not PROGRAM.exists():
        raise SystemExit("lake did not build the program:\n" + built.stdout[-3000:] + built.stderr[-1000:])
    print("lake build compare_strict: " + built.stdout.strip().splitlines()[-1])

    if sv.DENY != cm.LAWS:
        raise SystemExit("the deny set of strict_variant.py is not the deny set of the unchanged test")
    names = json.loads(lean("", "faults"))
    if names != ["no fault", *PY_FAULTS]:
        raise SystemExit("the Lean variants are not the Python variants")
    table = json.loads(lean("", "table"))
    cells = [r + "|" + c for r in sv.core.ROWS for c in sv.core.COLS]
    apart = [cell for cell in cells if table.get(cell) != (cell in sv.DENY)] + [cell for cell in table if cell not in cells]
    not_usable = [cell for cell in sorted(sv.DENY) if not core_usable(cell)]
    print(f"table: {len(apart)} differences in {len(cells)} cells of `deny`; {len(not_usable)} of {len(sv.DENY)} denied cells are not usable")
    report["table"] = {"cells": len(cells), "differences": len(apart), "denied_cells": len(sv.DENY), "denied_cells_not_usable": len(not_usable)}

    count, wrong, count2, wrong2, notes, sequences = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter(), [], 0
    with futures.ProcessPoolExecutor(args.jobs) as pool:
        for c, w, c2, w2, n, s in pool.map(one_chunk, [(chunk, args.seed) for chunk in range(args.chunks)]):
            count.update(c)
            wrong.update(w)
            count2.update(c2)
            wrong2.update(w2)
            notes, sequences = notes + n, sequences + s

    def show(label, count, wrong):
        keys = ("triples", "the action works in the model", "the action fails in the model", "strict deny", "strict allow",
                "unchanged core denies, strict core allows", "strict core denies, unchanged core allows",
                "of these: the action fails in the model", "of these: the action works in the model",
                "strict deny with one path of two that does not resolve", "a move or a copy with the two paths at the same place",
                "triples with a cell that is not usable", "cells differ, as expected for a policy path that is the root",
                "cells of the unchanged core differ, as expected for a policy path that is the root")
        print(f"{label}: {count['triples']} triples, {sum(wrong.values())} differences {dict(wrong) or ''}")
        for key in keys[1:]:
            print(f"  {count[key]:>7}  {key}")
        print("  by operation: " + ", ".join(f"{op} {count['op ' + op]}" for op in cm.OPS))
        return {"differences": sum(wrong.values()), "differences_by_part": dict(wrong), **{key: count[key] for key in keys},
                "by_operation": {op: count["op " + op] for op in cm.OPS}}

    print(f"seed {args.seed}, {sequences} sequences")
    report["actions"] = dict(show("actions", count, wrong), sequences=sequences)
    for where, py_cells, py_deny, lean_cells, lean_deny in notes[:3]:
        print(f"  {json.dumps(where)}\n    Python {json.dumps(py_cells)} {py_deny}\n    Lean   {json.dumps(lean_cells)} {lean_deny}")
    report["refused_paths"] = show("refused paths (sent to Lean as a path that does not resolve)", count2, wrong2)

    count3, wrong3 = collections.Counter(), collections.Counter()
    lines, wants = root_policy()
    run_lines(lines, wants, count3, wrong3, [], "root policy", cells_expected=False)
    report["root_policy"] = show("root policy (verdict only)", count3, wrong3)

    report["controls"], missed = {}, []
    total = count + count2  # the controls use the triples of parts 2 and 3
    for side in ("lean", "python"):
        for name in PY_FAULTS:
            cells_apart, verdicts_apart = total[f"{side} fault, cells: {name}"], total[f"{side} fault, verdict: {name}"]
            found = bool(cells_apart) if name == CELLS_ONLY else bool(verdicts_apart)
            if not found:
                missed.append(f"{side}: {name}")
            report["controls"][f"{side}: {name}"] = {"triples_with_different_cells": cells_apart, "triples_with_different_verdict": verdicts_apart, "found": found}
            print(f"{'ok  ' if found else 'FAIL'} control, {side} side, `{name}`: {cells_apart} triples with different cells, {verdicts_apart} with a different verdict")
    print(f"controls: the test finds {len(report['controls']) - len(missed)} of {len(report['controls'])} faults")

    must = ("strict core denies, unchanged core allows", "strict deny with one path of two that does not resolve",
            "a move or a copy with the two paths at the same place", "triples with a cell that is not usable")
    empty = [key for key in must if not count[key]]
    if empty:
        print("no case for: " + "; ".join(empty))
    bad = bool(apart or not_usable or wrong or wrong2 or wrong3 or missed or empty or count["triples"] < 20000 and not args.no_json)
    report["result"] = "FAIL" if bad else "PASS"
    if not args.no_json:
        (HERE / "differential_strict.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{time.perf_counter() - began:.0f} s\n" + ("COMPARE FAIL" if bad else "COMPARE PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
