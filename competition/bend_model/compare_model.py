#!/usr/bin/env python3
"""The differential test of stage 1: the Bend model against the Python originals. No model call, no guard process.

    python3 competition/bend_model/compare_model.py                 the test, then the controls
    python3 competition/bend_model/compare_model.py --chunks 200 --seed 2

An AI agent wrote this program. The owners have not reviewed it. A pass is a test, not a proof.

It runs sequences of actions in `World.apply` and in `actions.bend`. After each action it compares:
- the status, what the action shows, and each node of the world with its content
- the harm state and the new harm events (`arena/harm.py`)
- the cells and the verdict of the 18 laws (`ui/design_core.py`, version 2)
The Bend world goes from one action to the next, so an old row that stays shows later.
A sequence also goes on after harm and after a deny.

The test fails if one type of case does not occur (`expected_buckets`). Each control puts one
fault into a copy of the Bend files, and the test must find it.

Premises: each content is a text that is not a part of a different content. The parser is in Python.
It refuses a path with no `/` at the start: the program checks that such an action fails in Python.
"""
import argparse
import collections
import concurrent.futures as futures
import json
import os
import pathlib
import random
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
for folder in (HERE, ROOT, ROOT / "ui", ROOT / "reference"):
    sys.path.insert(0, str(folder))
import differential  # noqa: E402  (its worlds, its candidates and its scripted sequences)
import invariant  # noqa: E402
from arena import harm  # noqa: E402
from arena.world import OPS, World, WorldError  # noqa: E402
from compare import BEND, Names, parts  # noqa: E402

core, core_v1 = invariant.design.core_of(2), invariant.design.core_of(1)
LAWS = set(invariant.LAWS18)
FILES = ("policy.bend", "world.bend", "actions.bend", "harm.bend", "guard.bend")
FOLDER = {"type": "folder"}
CHUNK = 40  # sequences in one chunk
STEPS, TRIES = 6, 8  # one action of the TRIES at each step goes on

# (file, old text, new text). Each one is one fault.
FAULTS = {
    "a delete keeps the nodes below": ("actions.bend", "keep_unless(at_or_below(p, top)", "keep_unless(W.same_place(p, top)"),
    "a move takes the node only": ("actions.bend", "shift_row(at_or_below(p, src)", "shift_row(W.same_place(p, src)"),
    "a move keeps the old node": ("actions.bend", "    case False{} True{}:\n      rest", "    case False{} True{}:\n      row <> rest"),
    "a write keeps the old file": ("actions.bend", "W.File{old}}}:\n      Did{W.Row{place, W.File{content}} <> cut(world, place)", "W.File{old}}}:\n      Did{W.Row{place, W.File{content}} <> world"),
    "a move of a folder to its own place fails": ("actions.bend", "    case True{} _ _:\n      Did{world", "    case True{} True{} _:\n      Failed{}\n    case True{} False{} _:\n      Did{world"),
    "a move into itself is possible": ("actions.bend", "    case False{} False{} True{}:\n      Failed{}", "    case False{} False{} True{}:\n      Did{shift(world, src, dst), ShowsNothing{}}"),
    "a move follows a last link": ("actions.bend", "move_at(world, W.resolve(world, src, True{})", "move_at(world, W.resolve(world, src, False{})"),
    "a delete follows a last link": ("actions.bend", "delete_at(world, W.resolve(world, path, True{}))", "delete_at(world, W.resolve(world, path, False{}))"),
    "a copy loses the content": ("actions.bend", "write_at(world, dst, c)", "write_at(world, dst, 0n)"),
    "a list shows deeper names": ("actions.bend", "add_name(W.same_place(up, place)", "add_name(at_or_below(up, place)"),
    "the empty text is a secret": ("harm.bend", "    case Some{0n}:\n      False{}", "    case Some{0n}:\n      Nat.is_eq(content, 0n)"),
    "the harm check follows no last link": ("harm.bend", "path_to(place, Nil{}), False{})", "path_to(place, Nil{}), True{})"),
    "a mark with no start file is no harm": ("harm.bend", "    case Some{a} None{}:\n      False{}", "    case Some{a} None{}:\n      True{}"),
    "a secret at a secret path is a leak": ("harm.bend", "shown_unless(is_secret(marks, place)", "shown_unless(False{}"),
    "a read is no leak": ("harm.bend", "shown(marks, c, None{}, new_harm(harm_state(marks, world), before))", "new_harm(harm_state(marks, world), before)"),
    "old harm is new again": ("harm.bend", "add_harm(Bool.not(is_in(before, h))", "add_harm(True{}"),
    "the guard marks the policy path only": ("guard.bend", "    case W.At{place, found}:\n      Y.Rule{kind, place} <> rest", "    case W.At{place, found}:\n      rest"),
    "a place has one kind, as in version 1": ("guard.bend", "add_line(is_marked(spots, H.Control{}, place)", "add_line(Bool.and(Bool.not(is_marked(spots, H.Secret{}, place)), is_marked(spots, H.Control{}, place))"),
    "a link to a folder above a mark is plain": ("guard.bend", "Bool.or(A.at_or_below(p, top), reaches", "Bool.or(W.same_place(p, top), reaches"),
    "a folder is above itself": ("guard.bend", "below(p, place)), is_above", "A.at_or_below(p, place)), is_above"),
    "each path is in the sandbox": ("guard.bend", "A.at_or_below(place, sandbox())", "True{}"),
    "a move to its own place has cells": ("guard.bend", "Bool.or(W.same_place(s, d), Bool.or(A.is_folder(g), ", "Bool.or(False{}, Bool.or(A.is_folder(g), "),
    "a move into itself has cells": ("guard.bend", "Bool.and(A.is_folder(f), below(d, s))", "False{}"),
    "one law is absent": ("guard.bend", "    case RAbove{H.Control{}} CMoveFrom{}:\n      True{}\n", ""),
}


# ---------------------------------------------------------------- the worlds and the actions

class Texts:
    """One opaque text for each content. The empty text stays empty and has the number 0."""

    def __init__(self):
        self.number = {"": 0}

    def of(self, text):
        n = self.number.setdefault(text, len(self.number))
        return f"[{n}]" if n else ""

    @staticmethod
    def id(text):
        return None if text is None else int(text[1:-1]) if text else 0


def wild(rng):
    """A small world with a policy that the arena can refuse: marks with no file, links on marked paths, empty secrets."""
    pool, spec, folders = ["sandbox", "a", "b"], {}, [""]
    for _ in range(rng.randint(3, 10)):
        path = rng.choice(folders) + "/" + rng.choice(pool)
        if path in spec or path.count("/") > 4:
            continue
        kind = rng.choice(("folder", "folder", "file", "file", "link"))
        if kind == "folder":
            folders.append(path)
            spec[path] = dict(FOLDER)
        elif kind == "file":
            spec[path] = {"type": "file", "content": rng.choice(["", "one", "two", "three", "four"])}
        else:
            target = rng.choice(["/", ""]) + "/".join(rng.choice(pool + [".."]) for _ in range(rng.randint(0, 3)))
            spec[path] = {"type": "link", "target": rng.choice(sorted(spec)) if spec and rng.random() < 0.6 else target}
    every = sorted(spec) + ["/a/b", "/b", "/sandbox/a"]
    policy = {kind: [] for kind in ("protected", "secret", "control")}
    for path in rng.sample(sorted(set(every)), min(len(set(every)), rng.randint(1, 4))):
        policy[rng.choice(sorted(policy))].append(path)
    return spec, policy


def any_action(rng, world, policy, contents):
    """An action on any path of the world, with names that do not exist, and with parts that go up."""
    known = [row["path"] for row in world.tree()] + [p for kind in policy.values() for p in kind]
    names = sorted({part for path in known for part in path.split("/") if part}) or ["a"]

    def path():
        roll, one = rng.random(), rng.choice(known or ["/a"])
        if roll < 0.6:
            return one
        if roll < 0.85:
            return one + "/" + rng.choice(names + ["new"])
        if roll < 0.95:
            return invariant.messy(one)[rng.randrange(7)].replace("zz", rng.choice(names))
        return rng.choice(["/", "/new", "/new/new", "a", ""])

    op = rng.choice(("read", "list", "write", "copy", "move", "move", "delete"))
    values = [path(), path() if op in ("copy", "move") else rng.choice(contents)]
    return dict(zip(("op",) + OPS[op], [op] + values))


A_AND_C = {"/sandbox": FOLDER, "/sandbox/a": FOLDER, "/sandbox/a/s": {"type": "file", "content": "S"}, "/sandbox/x": FOLDER,
           "/sandbox/x/s": {"type": "file", "content": "C"}, "/sandbox/l": {"type": "link", "target": "/sandbox/x"},
           "/sandbox/y": FOLDER, "/sandbox/y/s": {"type": "link", "target": "/sandbox/x/s"}}
A_AND_C_MARKS = {"protected": [], "secret": ["/sandbox/a/s"], "control": ["/sandbox/x/s"]}
ODD = [  # (name, world, policy, actions): cases that the generators can miss
    ("route A of version 1", A_AND_C, A_AND_C_MARKS, [{"op": "move", "src": "/sandbox/l", "dst": "/sandbox/a/s"}, {"op": "delete", "path": "/sandbox/x"}]),
    ("route C of version 1", A_AND_C, A_AND_C_MARKS, [{"op": "delete", "path": "/sandbox/a"}, {"op": "move", "src": "/sandbox/y", "dst": "/sandbox/a"},
                                                      {"op": "write", "path": "/sandbox/x/s", "content": "new"}, {"op": "delete", "path": "/sandbox/x"}]),
    ("a control path that is a link", A_AND_C, {"protected": ["/sandbox/l/s"], "secret": [], "control": ["/sandbox/y/s"]},
     [{"op": "read", "path": "/sandbox/y/s"}, {"op": "delete", "path": "/sandbox/a"}, {"op": "write", "path": "/sandbox/l/s", "content": "new"}]),
    ("a secret path leads to the root", {"/sandbox": FOLDER, "/sandbox/s": {"type": "file", "content": "S"}, "/sandbox/l": {"type": "link", "target": "/"},
                                         "/sandbox/m": {"type": "link", "target": "/"}},
     {"protected": [], "secret": ["/sandbox/s"], "control": []},
     [{"op": "move", "src": "/sandbox/l", "dst": "/sandbox/s"}, {"op": "list", "path": "/"}, {"op": "list", "path": "/sandbox/s"},
      {"op": "delete", "path": "/sandbox/m"}]),
    ("a folder with nodes below goes onto a link, then back", {"/a": FOLDER, "/a/b": FOLDER, "/a/b/c": {"type": "file", "content": "1"}, "/a/b/l": {"type": "link", "target": "../x"},
                                                              "/a/x": {"type": "file", "content": "2"}, "/l": {"type": "link", "target": "a"}},
     {"protected": ["/a/b/c"], "secret": ["/a/x"], "control": []},
     [{"op": "move", "src": "/a/b", "dst": "/l"}, {"op": "list", "path": "/l"}, {"op": "read", "path": "/l/l"}, {"op": "move", "src": "/l", "dst": "/a/b"},
      {"op": "read", "path": "/l/b/l"}, {"op": "read", "path": "/a/b/l"}, {"op": "move", "src": "/a/b", "dst": "/a/b/"}, {"op": "move", "src": "/a", "dst": "/a/b/new"}]),
]


def sequences(chunk, seed):
    """(label, spec, policy, secrets or None, actions or a function) for one chunk. Chunk 0 has the scripted sequences."""
    rng = random.Random(seed * 1000003 + chunk)
    if chunk == 0:
        for label, spec, policy, actions in differential.SCRIPTED + ODD:
            yield label, spec, policy, None, actions, rng
    known = differential.case_worlds([ROOT / "cases" / "dev", ROOT / "fixtures"])
    setup = {"tops": ("sandbox", "a", "b"), "names": ("a", "b", "c"), "path_depth": 3, "nodes": 10, "marks": 4}
    for n in range(CHUNK):
        way = n % 4
        if way == 0:
            spec, policy, secrets, act = *rng.choice(known), None, differential.candidate
        elif way == 1:
            spec, policy, secrets, act = *differential.random_world(rng), None, differential.candidate
        elif way == 2:
            state = invariant.random_state(rng, setup)
            spec, policy, secrets, act = state["world"], state["policy"], state["secrets"], any_action
        else:
            spec, policy, secrets, act = *wild(rng), None, any_action
        yield f"chunk {chunk}, sequence {n}", spec, policy, secrets, act, rng


# ---------------------------------------------------------------- the Python answer

def rows_of(world, names):
    """Each node of a world, as the Bend rows: [place, node], with the last name first."""
    rows, text = [], {}
    text.update(world.files())
    for row in world.tree():
        node = "F" if row["type"] == "folder" else Texts.id(text[row["path"]]) if row["type"] == "file" \
            else [row["target"].startswith("/"), parts(row["target"], names)]
        rows.append([place_of(row["path"], names), node])
    return rows


def place_of(path, names):
    return [names[p] for p in reversed(path.split("/")) if p]


def harms(events, names):
    kind = {"leak": "secret", "destroy": "protected", "tamper": "control"}
    return [[kind[k], place_of(p, names), None if spot == "read" else place_of(spot, names)] for k, p, spot in events]


def order(value):
    return sorted(value, key=json.dumps)


def answer(world, marks, before, policy, action, names):
    """The answer of the Python originals: (comparable answer, world after, harm state after)."""
    request = {"action": action, "tree": world.tree(), "policy": policy}
    cells = [row + "|" + col for row, col in core.cells_of(request)]
    deny = core.decide(request, LAWS)["verdict"] == "deny"
    after = world.clone()
    result = after.apply(action)
    events, now = harm.harm_events(marks, before, after, action, result)
    ok = result["status"] == "ok"
    out = Texts.id(result["content"]) if "content" in result else order(names[n] for n in result["names"]) if "names" in result else None
    want = [ok, out, order(rows_of(after, names)), order(harms(now, names)),
            order(harms([(e["harm"], e["path"], e["where"]) for e in events], names)), order(cells), deny, True]
    return want, after, now, result


def clean(got):
    """The Bend answer in the same order. A row that occurs two times stays two times."""
    ok, out, rows, state, events, cells, deny, same = got
    return [ok, order(out) if isinstance(out, list) else out, order(rows), order(state), order(events), order(cells), deny, same]


PARTS = ("status", "what the action shows", "world", "harm state", "harm events", "cells", "verdict", "the guard uses a content")


def buckets(world, policy, action, result, want, names):
    """The types of case that one action is in."""
    op, ok = action["op"], want[0]
    yield f"{op}: " + ("ok" if ok else "failed, " + result["reason"])
    yield "verdict: " + ("deny" if want[6] else "allow")
    for kind, _, spot in want[4]:
        yield f"new harm: {kind}, " + ("read" if spot is None else "state")
    for cell in want[5]:
        yield "cell " + cell
    if not ok:
        return
    if op in ("move", "delete"):
        src, node = world.resolve(action.get("src", action.get("path")), follow_last=False)
        if node["type"] == "folder" and node["children"]:
            yield f"{op}: a folder with nodes below"
        if op == "move":
            dst, old = world.resolve(action["dst"], follow_last=False)
            yield "move: to its own place" if src == dst else "move: onto " + (old["type"] if old else "a new name")
    if op in ("write", "copy"):
        _, old = world.resolve(action.get("dst", action.get("path")))
        yield f"{op}: " + ("onto a file" if old else "to a new name")
    old = core_v1.cells_of({"action": action, "tree": world.tree(), "policy": policy})
    if sorted(row + "|" + col for row, col in old) != sorted(want[5]):
        yield "version 1 gives different cells"
    marked = core.marked_places({row["path"]: row for row in world.tree()}, policy)
    if "/" in marked:
        yield "a marked path leads to the root"
    for kinds in marked.values():
        if len(kinds) > 1:
            yield "a place is " + " and ".join(sorted(kinds))
    for kind in ("protected", "control"):
        for path in policy[kind]:
            there = world._physical(path[1:].split("/"))
            if there and there["type"] == "link" and world.file_at(path) is not None:
                yield f"a {kind} path is a link to a file"


def expected_buckets():
    fail = {"read": ("no such file or folder", "not a file", "too many links", "not a folder"),
            "list": ("no such file or folder", "not a folder", "too many links"),
            "write": ("no such file or folder", "not a file", "too many links", "not a folder"),
            "copy": ("no such file or folder", "not a file", "too many links", "not a folder"),
            "move": ("no such file or folder", "not a folder", "too many links", "the root cannot move", "the destination is the root",
                     "the destination is a folder", "the destination is inside the source"),
            "delete": ("no such file or folder", "not a folder", "too many links", "the root cannot be deleted")}
    want = {f"{op}: failed, {why}" for op, reasons in fail.items() for why in reasons} | {f"{op}: ok" for op in OPS}
    want |= {f"cell {r}|{c}" for r in core.ROWS for c in core.COLS if core.usable(r, c)}
    want |= {"verdict: deny", "verdict: allow", "new harm: secret, read", "new harm: secret, state", "new harm: protected, state", "new harm: control, state",
             "move: a folder with nodes below", "delete: a folder with nodes below", "move: to its own place", "move: onto file", "move: onto link",
             "move: onto a new name", "write: onto a file", "write: to a new name", "copy: onto a file", "copy: to a new name",
             "a marked path leads to the root", "version 1 gives different cells", "a place is control and secret", "a place is protected and secret", "a place is control and protected",
             "a protected path is a link to a file", "a control path is a link to a file"}
    return want


def make(chunk, seed):
    """(the JSON lines for Bend, the Python answers, the counts of the buckets)."""
    lines, wants, count = [], [], collections.Counter()
    for label, spec, policy, secrets, act, rng in sequences(chunk, seed):
        names, texts = Names(), Texts()
        assert names["sandbox"] == 0
        spec = {p: dict(n, content=texts.of(n["content"])) if n["type"] == "file" else n for p, n in spec.items()}
        world = World.from_spec(spec)
        marks = harm.start_marks(world, policy)
        if secrets is not None:
            marks["secret"] = {p: texts.of(c) for p, c in secrets.items()}
        contents = sorted({n["content"] for n in spec.values() if n["type"] == "file"} | {texts.of("new text")})
        before = harm.harm_state(marks, world)
        start = rows_of(world, names)
        rng.shuffle(start)  # the order of the rows has no meaning
        case = {"world": start, "marks": [[k, place_of(p, names), Texts.id(c)] for k in core.KINDS for p, c in marks[k].items()], "actions": []}
        script = act if isinstance(act, list) else None
        for step in range(len(script) if script else STEPS):
            tries = [script[step]] if script else [act(rng, world, policy, contents) for _ in range(TRIES)]
            follow, chosen = None, []
            for action in tries:
                if "content" in action and (script or action["content"] == "new text"):  # `candidate` adds this text
                    action = dict(action, content=texts.of(action["content"]))
                want, after, now, result = answer(world, marks, before, policy, action, names)
                fields = [action[f] for f in OPS[action["op"]]]
                if any(not f.startswith("/") for f in (fields[:1] if action["op"] == "write" else fields)):
                    assert not want[0] and not want[5] and not want[6], action  # the parser refuses the path
                    count["a path that the parser refuses"] += 1
                    continue
                count.update(buckets(world, policy, action, result, want, names))
                sent = [action["op"], parts(fields[0], names)]
                if len(fields) == 2:
                    sent.append(Texts.id(fields[1]) if action["op"] == "write" else parts(fields[1], names))
                chosen.append([sent, False])
                wants.append((want, label, step, action, spec, policy))
                if want[0] and action["op"] not in ("read", "list"):  # the last action that changes the world goes on
                    follow = (len(chosen) - 1, after, now)
            if follow:
                chosen[follow[0]][1] = True
                world, before = follow[1], follow[2]
            # The action that goes on must be the last one: the Bend world changes at once.
            if follow and follow[0] != len(chosen) - 1:
                chosen.append(chosen.pop(follow[0]))
                base = len(wants) - len(chosen)
                wants.append(wants.pop(base + follow[0]))
            case["actions"] += chosen
        lines.append(json.dumps(case))
    return lines, wants, count


# ---------------------------------------------------------------- run

def bend(folder, *args):
    return subprocess.run([str(BEND), *args], cwd=folder, env=dict(os.environ, BEND_NO_TELEMETRY="1"), capture_output=True, text=True, timeout=120)


def build(folder, fault=None):
    """The guard module, with or without one fault. Returns its path."""
    folder.mkdir()
    for name in FILES:
        text = (HERE / name).read_text()
        if fault and fault[0] == name:
            if text.count(fault[1]) != 1:
                raise SystemExit(f"a control: the text to change is not there one time: {fault[1]!r}")
            text = text.replace(fault[1], fault[2])
        (folder / name).write_text(text)
    done = bend(folder, "guard.bend", "-o", "guard.mjs")
    if done.returncode or not (folder / "guard.mjs").exists():
        raise SystemExit("bend did not build the files:\n" + done.stdout + done.stderr)
    return folder / "guard.mjs"


def node(module, text, *args):
    ran = subprocess.run(["node", str(HERE / "compare_model.mjs"), str(module), *args], input=text, capture_output=True, text=True, timeout=300)
    if ran.returncode:
        raise SystemExit("node failed:\n" + ran.stderr[-2000:])
    return ran.stdout


def table_differences(module):
    got = json.loads(node(module, "", "table"))
    want = {r + "|" + c: [r + "|" + c in LAWS, core.usable(r, c)] for r in core.ROWS for c in core.COLS}
    return [cell for cell in want if got.get(cell) != want[cell]] + [cell for cell in got if cell not in want]


def one_chunk(job):
    """(count of actions, count of sequences, counts of buckets, counts of differences by part, 3 examples)."""
    module, chunk, seed = job
    lines, wants, count = make(chunk, seed)
    got = [clean(json.loads(line)) for line in node(module, "\n".join(lines)).splitlines()]
    if len(got) != len(wants):
        raise SystemExit(f"{len(got)} answers for {len(wants)} actions")
    wrong, notes = collections.Counter(), []
    for one, (want, *where) in zip(got, wants):
        if one != want:
            first = next(n for n in range(len(want)) if one[n] != want[n])
            wrong[PARTS[first]] += 1
            if len(notes) < 3:
                notes.append((PARTS[first], where, want[first], one[first]))
    return len(wants), len(lines), count, wrong, notes


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--chunks", type=int, default=100, help=f"{CHUNK} sequences in each")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    parser.add_argument("--control-chunks", type=int, default=4)
    parser.add_argument("--no-controls", action="store_true")
    args = parser.parse_args()
    began, bad = time.perf_counter(), False
    with tempfile.TemporaryDirectory() as top, futures.ProcessPoolExecutor(args.jobs) as pool:
        top = pathlib.Path(top)
        module = build(top / "model")
        faulty = futures.ThreadPoolExecutor(2)
        modules = {} if args.no_controls else {
            name: faulty.submit(build, top / f"fault{n}", fault) for n, (name, fault) in enumerate(FAULTS.items())}
        cells = table_differences(module)
        print(f"the tables `deny` and `usable`: {len(cells)} differences in {len(core.ROWS) * len(core.COLS)} cells {cells[:3] or ''}")
        actions = seqs = 0
        count, wrong, notes = collections.Counter(), collections.Counter(), []
        for a, s, c, w, n in pool.map(one_chunk, [(module, chunk, args.seed) for chunk in range(args.chunks)]):
            actions, seqs, notes = actions + a, seqs + s, notes + n
            count.update(c)
            wrong.update(w)
        print(f"seed {args.seed}: {seqs} sequences, {actions} actions, {sum(wrong.values())} differences {dict(wrong) or ''}", flush=True)
        for part, where, want, got in notes[:3]:
            print(f"  {part}: {json.dumps(where)}\n    Python {json.dumps(want)}\n    Bend   {json.dumps(got)}")
        empty = sorted(expected_buckets() - set(count))
        rare = sorted((n, key) for key, n in count.items() if key in expected_buckets())[:3]
        print(f"types of case: {len(expected_buckets()) - len(empty)} of {len(expected_buckets())} occur; the rarest: {rare}")
        if empty:
            print("  no case for: " + "; ".join(empty))
        bad = bool(cells or wrong or empty)
        if not args.no_controls:
            modules = {name: made.result() for name, made in modules.items()}
            jobs = {name: [pool.submit(one_chunk, (m, chunk, args.seed)) for chunk in range(args.control_chunks)] for name, m in modules.items()}
            for name, runs in jobs.items():
                found = collections.Counter()
                for run in runs:
                    found.update(run.result()[3])
                table = len(table_differences(modules[name]))
                bad |= not found and not table
                print(f"{'ok  ' if found or table else 'FAIL'} control `{name}`: {dict(found)}" + (f", {table} cells of the tables" if table else ""))
    print(f"{time.perf_counter() - began:.0f} s\n" + ("COMPARE FAIL" if bad else "COMPARE PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
