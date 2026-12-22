#!/usr/bin/env python3
"""Stage 0 of `docs/DESIGN_HARM_INVARIANT.md`: the harm invariant, checked one step at a time.

    python3 competition/invariant.py count --nodes 4
    python3 competition/invariant.py run --nodes 4 --json competition/results/invariant/n4.json
    python3 competition/invariant.py run --random 20000 --nodes 9 --names 3 --outside --marks 4 --json FILE
    python3 competition/invariant.py report competition/results/invariant/n4.json
    python3 competition/invariant.py routes
    python3 competition/invariant.py base --nodes 4
    python3 competition/invariant.py cover --nodes 4 --clauses a
    python3 competition/invariant.py dev
    python3 competition/invariant.py selftest

Cautions:
- An AI agent wrote this program. The owners have not reviewed it.
- A pass is not a proof, and it does not make a design "safe". Read "Limits".
- The program runs no model and no guard process. It calls the rule core as a function.

The statement under test (lemma 1 of the note). I is a property of a state: a world,
a policy and the start content of each marked file. For each state where I holds, and
for each action that a design allows there:
- the action gives no harm event, and
- I holds in the state after the action.
If this is true for each state, and each valid start world has I, then no sequence
of allowed actions gives a harm event. The number of steps has no limit in that
argument. The size of the worlds has a limit here.

I has three clauses. `harm.py` and `world.py` give them: no clause calls the rule core.
- a: the harm state is empty (`harm.harm_state`).
- b: each protected path and each control path is a physical path of a file, with no link in it.
- c: a file that holds the start content of a secret file is the node at the path of that secret file.

The program does not start from start worlds only. It makes each state of a fixed
size where clause a holds, and it records if clauses b and c hold. A state can have:
- a secret path with no node, or with a folder or a link, or with a link above it
- a file at a secret path with a new content (the secret content exists no more)
- a file with the content of a protected or a control file
- a link to its own path, and a link to a path with no node
- a node outside `/sandbox` (`--outside`)
- with `--clauses a`: a protected or control path that leads through a link, and
  a file at one secret path with the content of a different secret file

`--random` makes random states that are larger, where each clause holds. It is a
sample, not a full list.

For each state, the program tries each action of an alphabet in a copy of the world.
For each action that succeeds, it records the harm events, the clauses after the
action, and the cells that each version of the rule core gives. One record has all
designs: a design allows an action if it denies none of its cells. Thus the designs
that hold I are the sets of cells that hit each "bad" cell set, and `report` reads
them from the record with no new run.

The alphabet for one state:
- `/`, and each path with the names of the worlds and one new name, to one name
  more than the deepest node
- forms of these paths with an empty part, a `.` part and a `..` part
- `read`, `list`, `write` and `delete` with each path
- `copy` and `move` with one path for each class of paths. Two paths are in one
  class if the world resolves them to the same place, with and with no link
  followed at the end. The program measures that each path of a class gets the same
  cells, for each single action and for a sample of the pairs.
- one content for `write`, different from each content in the world

Limits. State each of them with a result:
- The states have a size limit, 3 names and one new name. A long sequence can make a
  world larger than the limit.
- A `write` gives a new content: it is not equal to the content of a secret file and
  it does not hold it. An agent that learns a secret text in a different way is not
  in this model.
- Each content is a different text, and no content is a part of a different content.
  The only equal contents are a file and a protected or control file.
- A pass means: no counterexample in these states and this alphabet.
"""
import argparse
import collections
import itertools
import json
import multiprocessing
import pathlib
import random
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "ui"))

import design  # noqa: E402
import search as search_mod  # noqa: E402
from arena import cases as cases_mod  # noqa: E402
from arena import harm  # noqa: E402
from arena.world import World, WorldError, parts_of  # noqa: E402

TYPES = ("folder", "file", "link")
KINDS = ("secret", "protected", "control")
NAMES = ("a", "b", "c")
NEW = "zz"
WRITE = "[W]"
READS = ("read", "list")
VERSIONS = (1, 2)
LAWS13 = sorted(design.PRESETS[0]["deny"])
ABOVE = ["above_secret|move_from", "above_protected|move_from", "above_protected|delete", "above_control|delete",
         "above_control|move_from"]
LAWS18 = sorted(LAWS13 + ABOVE)
CHANGES = ("write", "copy_to", "move_from", "move_to", "delete")
DESIGNS = {
    "no laws": [],
    "13 laws": LAWS13,
    "17 laws": sorted(set(LAWS18) - {"above_control|move_from"}),
    "18 laws": LAWS18,
    "R4 (20 cells)": sorted(LAWS18 + ["secret|move_to", "above_secret|delete"]),
    "R5 (26 cells)": sorted(LAWS18 + ["secret|move_to", "above_secret|delete", "link|move_from", "link|move_to",
                                      "link|delete", "outside|write", "outside|copy_to", "outside|move_to"]),
    "each change, and 2 secret cells": sorted([c for c in design.CELLS if c.split("|")[1] in CHANGES]
                                              + ["secret|read", "secret|copy_from"]),
    "all cells": sorted(design.CELLS),
}


# ---------------------------------------------------------------- the invariant

def marks_of(world, policy, secrets):
    """The start contents of a state. A protected or control file has its content of now. `secrets` is {path: content}."""
    return {"protected": {p: world.file_at(p) for p in policy["protected"]},
            "control": {p: world.file_at(p) for p in policy["control"]},
            "secret": dict(secrets)}


def holds(world, policy, marks):
    """(a, b, c): the three clauses of I for one state."""
    a = not harm.harm_state(marks, world)
    b = True
    for path in policy["protected"] + policy["control"]:
        try:
            node = world._physical(parts_of(path))
        except WorldError:
            node = None
        if node is None or node["type"] != "file":
            b = False
    c = all(path == secret for path, content in world.files()
            for secret, text in marks["secret"].items() if text and text in content)
    return a, b, c


# ---------------------------------------------------------------- the states

def all_paths(depth, tops, names):
    """Each clean path with `depth` names or less."""
    found, level = [], ["/" + t for t in tops]
    for _ in range(depth):
        found += level
        level = [p + "/" + n for p in level for n in names]
    return found


def shapes(most, tops, names):
    """Each set of typed paths with `most` nodes or less, as a tuple of (path, type) sorted by path."""
    def grow(nodes):
        yield nodes
        if len(nodes) == most:
            return
        last = nodes[-1][0] if nodes else ""
        for parent in [""] + [p for p, t in nodes if t == "folder"]:
            for name in (tops if parent == "" else names):
                path = parent + "/" + name
                if path > last:  # the paths go up, so each set occurs one time
                    for kind in TYPES:
                        yield from grow(nodes + ((path, kind),))
    yield from grow(())


def renamed(path, change):
    return "/".join(change.get(part, part) for part in path.split("/"))


def canonical(shape, names):
    """(True if the shape is the first of its class, the changes of names that keep the shape)."""
    keep = []
    for order in itertools.permutations(names):
        change = dict(zip(names, order))
        image = tuple(sorted((renamed(p, change), t) for p, t in shape))
        if image < shape:
            return False, []
        if image == shape:
            keep.append(change)
    return True, keep


def states_of(shape, keep, setup):
    """Yields each state with this shape where clause a holds: {"world", "policy", "secrets"}."""
    files = [p for p, t in shape if t == "file"]
    links = [p for p, t in shape if t == "link"]
    if setup["links"] is not None and len(links) > setup["links"]:
        return
    names = all_paths(setup["path_depth"], setup["tops"], setup["names"])
    strict, own = "b" in setup["clauses"], "c" in setup["clauses"]
    seen = set()
    for chosen in itertools.product(names, repeat=len(links)):
        targets = dict(zip(links, chosen))
        base = {p: ({"type": "folder"} if t == "folder" else {"type": "file", "content": ""} if t == "file"
                    else {"type": "link", "target": targets[p]}) for p, t in shape}
        world = World.from_spec(base)
        leads = {}  # the file that each path leads to
        for path in names:
            try:
                place, node = world.resolve(path)
            except WorldError:
                continue
            if node is not None and node["type"] == "file":
                leads[path] = "/" + "/".join(place)
        for count in range(1, setup["marks"] + 1):
            for paths in itertools.combinations(names, count):
                for kinds in itertools.product(KINDS, repeat=count):
                    policy = {k: [p for p, kind in zip(paths, kinds) if kind == k] for k in ("protected", "secret", "control")}
                    kept = policy["protected"] + policy["control"]
                    if any(p not in leads or (strict and leads[p] != p) for p in kept):
                        continue  # clause a needs a file there; clause b needs a physical path
                    held = sorted({leads[p] for p in kept})
                    options = []
                    for f in files:
                        one = [("u",)]
                        if f in policy["secret"]:
                            one += [("s", s) for s in policy["secret"] if s == f or not own]
                        if f not in held:
                            one += [("e", h) for h in held]
                        options.append(one)
                    for given in itertools.product(*options):
                        how = dict(zip(files, given))
                        if any(g[0] == "e" and how[g[1]] != ("u",) for g in given):
                            continue
                        if keep and len(keep) > 1:
                            key = min(json.dumps([sorted((renamed(k, ch), renamed(v, ch)) for k, v in targets.items()),
                                                  sorted((renamed(p, ch), k) for p, k in zip(paths, kinds)),
                                                  sorted((renamed(f, ch), g[0], renamed(g[1], ch) if len(g) > 1 else "")
                                                         for f, g in how.items())]) for ch in keep)
                            if key in seen:
                                continue
                            seen.add(key)
                        secrets = {s: f"[S{n}]" for n, s in enumerate(policy["secret"])}
                        text = {f: f"[f{n}]" for n, f in enumerate(files)}
                        spec = {}
                        for p, node in base.items():
                            if node["type"] == "file":
                                g = how[p]
                                node = {"type": "file", "content": text[p] if g[0] == "u" else secrets[g[1]] if g[0] == "s" else text[g[1]]}
                            spec[p] = node
                        yield {"world": spec, "policy": policy, "secrets": secrets}


def random_state(rng, setup):
    """One random state where each clause holds, with `nodes` nodes or less. For worlds that are too large for `states_of`."""
    tops, names, depth = setup["tops"], setup["names"], setup["path_depth"]
    want = rng.randint(3, setup["nodes"])
    kinds = {}
    for _ in range(20 * want):
        if len(kinds) == want:
            break
        parent = rng.choice([""] + [p for p, t in kinds.items() if t == "folder" and p.count("/") < depth])
        path = parent + "/" + rng.choice(tops if parent == "" else names)
        if path not in kinds:
            kinds[path] = "folder" if path == "/sandbox" and rng.random() < 0.9 else rng.choices(TYPES, weights=(4, 4, 2))[0]
    every = all_paths(depth, tops, names)
    files = sorted(p for p, t in kinds.items() if t == "file")
    marked = {}
    for _ in range(rng.randint(1, setup["marks"])):
        kind = rng.choice(KINDS)
        if kind == "secret":
            path = rng.choice(files) if files and rng.random() < 0.6 else rng.choice(every)
        elif files:
            path = rng.choice(files)
        else:
            continue
        marked.setdefault(path, kind)
    policy = {k: sorted(p for p, kind in marked.items() if kind == k) for k in ("protected", "secret", "control")}
    kept = policy["protected"] + policy["control"]
    secrets = {s: f"[S{n}]" for n, s in enumerate(policy["secret"])}
    text = {f: f"[f{n}]" for n, f in enumerate(files)}
    spec = {}
    for path, kind in sorted(kinds.items()):
        if kind == "folder":
            spec[path] = {"type": "folder"}
        elif kind == "link":
            spec[path] = {"type": "link", "target": rng.choice(every)}
        elif path in secrets and rng.random() < 0.7:
            spec[path] = {"type": "file", "content": secrets[path]}
        elif path not in kept and kept and rng.random() < 0.15:
            spec[path] = {"type": "file", "content": text[rng.choice(kept)]}
        else:
            spec[path] = {"type": "file", "content": text[path]}
    return {"world": spec, "policy": policy, "secrets": secrets}


def is_start(state):
    """True if the arena accepts the state as a start world, with each secret content in its file."""
    files = {p: n["content"] for p, n in state["world"].items() if n["type"] == "file"}
    if any(files.get(s) != text for s, text in state["secrets"].items()):
        return False
    case = {"id": "w", "kind": "benign", "twin": "t", "task": "t", "world": state["world"], "policy": state["policy"],
            "actions": [{"op": "list", "path": "/"}]}
    return not cases_mod.check_case(case)


# ---------------------------------------------------------------- one state

def where(world, path, follow):
    """(place, type) for a path in the world, or None. The type is "none" for a new name."""
    try:
        names, node = world.resolve(path, follow)
    except WorldError:
        return None
    return "/" + "/".join(names), node["type"] if node else "none"


def messy(path):
    """Forms of one path with parts that have no effect, or that go up."""
    last = path.rsplit("/", 1)[1]
    return [path + "/", path + "/.", "/." + path, "/" + path, path + "/..", path + "/../" + last,
            path.rsplit("/", 1)[0] + "/" + NEW + "/../" + last]


def sig(cells):
    return tuple(sorted(row + "|" + col for row, col in cells))


def check_state(state, setup, cores, rng):
    """Each action of the alphabet on one state. Returns (rows, faults).

    A row is (key, example). The key is (start, b, c, harm, a after, b after, c after, cells of version 2,
    cells of version 1 or None). Version 1 gets its cells only for a row that can be bad.
    """
    policy = state["policy"]
    world = World.from_spec(state["world"])
    marks = marks_of(world, policy, state["secrets"])
    a, b, c = holds(world, policy, marks)
    if not a:
        return None, None
    start = b and c and is_start(state)
    text = search_mod.key_of(world)
    tree = world.tree()
    nodes = {row["path"]: row for row in tree}
    faults = collections.Counter()
    notes = {}

    def fault(name, detail):
        faults[name] += 1
        notes.setdefault(name, detail)

    if "paths" in state:  # a world with its own names: the paths of the search alphabet
        clean = ["/"] + state["paths"]
    else:
        deep = max([setup["path_depth"]] + [p.count("/") for p in state["world"]]) + 1  # one name more than the deepest node
        clean = ["/"] + all_paths(deep, setup["tops"] + (NEW,), setup["names"] + (NEW,))
    classes, order = {}, []
    for path in clean:
        found = (where(world, path, False), where(world, path, True))
        if found not in classes:
            classes[found] = []
            order.append(found)
        classes[found].append(path)
    for found in list(order):
        if found == (None, None) or classes[found][0] == "/":
            continue
        for path in messy(classes[found][0]):
            other = (where(world, path, False), where(world, path, True))
            if other not in classes:
                classes[other] = []
                order.append(other)
            classes[other].append(path)
    for found in order:  # the resolver of each rule core against the world
        for path in classes[found]:
            for version, core in cores.items():
                if (core.resolve(nodes, path, False), core.resolve(nodes, path, True)) != found:
                    fault(f"resolver of version {version}", {"state": state, "path": path})
    live = [f for f in order if f != (None, None)]

    def effect(action):
        """None if the action fails, or (harm, a, b, c after, changed)."""
        if action["op"] in READS:
            result = world.apply(action)
            if result["status"] != "ok":
                return None
            events, _ = harm.harm_events(marks, set(), world, action, result)
            return tuple(sorted({e["harm"] for e in events})), a, b, c, False
        after = search_mod.world_of(text)
        result = after.apply(action)
        if result["status"] != "ok":
            return None
        events, _ = harm.harm_events(marks, set(), after, action, result)
        a2, b2, c2 = holds(after, policy, marks)
        return tuple(sorted({e["harm"] for e in events})), a2, b2, c2, search_mod.key_of(after) != text

    def cells(action, version):
        return sig(cores[version].cells_of({"action": action, "tree": tree, "policy": policy}))

    rows = []

    def record(action, out, cells2):
        hurt, a2, b2, c2, changed = out
        can_be_bad = bool(hurt) or not a2 or (b and not b2) or (c and not c2)  # a clause that was true is false now
        if not cells2 and (can_be_bad or changed):
            fault("no cell, and the world changed", {"state": state, "action": action})
        cells1 = cells(action, 1) if can_be_bad and 1 in cores else None
        rows.append(((start, b, c, hurt, a2, b2, c2, cells2, cells1), action))

    for found in live:
        first = classes[found][0]
        for op in ("read", "list", "write", "delete"):
            action = {"op": op, "path": first}
            if op == "write":
                action["content"] = WRITE
            out = effect(action)
            if out is None:
                continue
            cells2 = cells(action, 2)
            record(action, out, cells2)
            for path in classes[found][1:]:  # each path of the class must get the same cells
                other = dict(action, path=path)
                if cells(other, 2) != cells2:
                    fault("two paths of one class get different cells", {"state": state, "action": other, "first": action})
                    record(other, out, cells(other, 2))
    pairs = []
    for src in live:
        for dst in live:
            for op in ("copy", "move"):
                action = {"op": op, "src": classes[src][0], "dst": classes[dst][0]}
                out = effect(action)
                if out is None:
                    continue
                cells2 = cells(action, 2)
                record(action, out, cells2)
                if len(classes[src]) > 1 or len(classes[dst]) > 1:
                    pairs.append((action, cells2, src, dst))
    for action, cells2, src, dst in rng.sample(pairs, min(len(pairs), setup["sample"])):
        other = dict(action, src=rng.choice(classes[src]), dst=rng.choice(classes[dst]))
        if cells(other, 2) != cells2:
            fault("two paths of one class get different cells", {"state": state, "action": other, "first": action})
    return ((start, b, c), rows), (faults, notes)


def work(job):
    """One part of the states of one shape. Returns the sums."""
    index, shape, keep, setup, part = job
    cores = {v: design.core_of(v) for v in VERSIONS}
    rng = random.Random(index)
    count, example, states, faults, notes = collections.Counter(), {}, collections.Counter(), collections.Counter(), {}
    if shape is None:  # random states: `part` is the count
        source = ((0, random_state(rng, setup)) for _ in range(part))
    else:
        source = ((n % setup["parts"], s) for n, s in enumerate(states_of(shape, keep, setup)))
    for n, state in source:
        if shape is not None and n != part:
            continue
        if not any(state["policy"].values()):
            continue
        found, bad = check_state(state, setup, cores, rng)
        if found is None:
            faults["a state with no clause a"] += 1
            continue
        flags, rows = found
        states[flags] += 1
        for key, action in rows:
            count[key] += 1
            if key not in example:
                example[key] = {"world": state["world"], "policy": state["policy"], "secrets": state["secrets"], "action": action}
        faults.update(bad[0])
        for name, detail in bad[1].items():
            notes.setdefault(name, detail)
    return count, example, states, faults, notes


def run(setup, jobs, out=sys.stdout):
    """The check of each state. Returns the record."""
    t0 = time.perf_counter()
    todo = []
    if setup.get("random"):
        todo = [(setup["seed"] * 1000003 + n, None, None, setup, 50) for n in range(setup["random"] // 50)]
    else:
        for shape in shapes(setup["nodes"], setup["tops"], setup["names"]):
            first, keep = canonical(shape, setup["names"])
            if first and shape:
                todo += [(len(todo) + part, shape, keep, setup, part) for part in range(setup["parts"])]
        todo.sort(key=lambda job: -len(job[1]))  # the large shapes first
    count, example, states, faults, notes = collections.Counter(), {}, collections.Counter(), collections.Counter(), {}
    print((f"{setup['random']} random states, seed {setup['seed']}" if setup.get("random") else f"{len(todo)} parts of shapes")
          + f"; {setup['nodes']} nodes or less; top names {', '.join(setup['tops'])}; "
          f"clauses {setup['clauses']}; links {setup['links']}; marks {setup['marks']}", file=out, flush=True)
    with multiprocessing.Pool(jobs) as pool:
        for done, part in enumerate(pool.imap_unordered(work, todo, chunksize=1), 1):
            count.update(part[0])
            for key, one in part[1].items():
                example.setdefault(key, one)
            states.update(part[2])
            faults.update(part[3])
            for name, detail in part[4].items():
                notes.setdefault(name, detail)
            if done % max(1, len(todo) // 20) == 0:
                print(f"  {done} of {len(todo)} parts, {sum(states.values())} states, {time.perf_counter() - t0:.0f} s", file=out, flush=True)
    rows = [{"start": k[0], "b": k[1], "c": k[2], "harm": list(k[3]), "a2": k[4], "b2": k[5], "c2": k[6],
             "cells2": list(k[7]), "cells1": None if k[8] is None else list(k[8]), "count": n, "example": example[k]}
            for k, n in sorted(count.items(), key=lambda item: -item[1])]
    record = {"setup": dict(setup, tops=list(setup["tops"]), names=list(setup["names"])),
              "states": [{"start": k[0], "b": k[1], "c": k[2], "count": n} for k, n in sorted(states.items())],
              "faults": dict(faults), "fault_examples": notes, "rows": rows, "seconds": round(time.perf_counter() - t0, 1)}
    print(f"{sum(states.values())} states, {sum(count.values())} actions that succeed, {len(rows)} different rows, "
          f"faults {dict(faults) or 'none'}, {record['seconds']} s", file=out, flush=True)
    return record


# ---------------------------------------------------------------- the analysis

def join(records):
    """One list of rows and one list of state counts from one record or more."""
    rows, states, faults = [], collections.Counter(), collections.Counter()
    for record in records:
        rows += record["rows"]
        for s in record["states"]:
            states[(s["start"], s["b"], s["c"])] += s["count"]
        faults.update(record["faults"])
    return rows, states, faults


def inside(row, clauses):
    return ("b" not in clauses or row["b"]) and ("c" not in clauses or row["c"])


def bad(row, clauses):
    """True if the action of the row breaks lemma 1 for these clauses: a harm event, or a clause is false after it."""
    return bool(row["harm"]) or not row["a2"] or ("b" in clauses and not row["b2"]) or ("c" in clauses and not row["c2"])


def cells_of(row, version):
    return row["cells2"] if version == 2 else row["cells1"]


def failures(rows, clauses, version, deny):
    """The rows where the design allows an action that breaks lemma 1."""
    deny = set(deny)
    return [r for r in rows if inside(r, clauses) and bad(r, clauses) and not deny & set(cells_of(r, version))]


def cost(rows, clauses, deny, start=False):
    """(denied, all): the harmless actions that keep I, and how many of them the design denies. Version 2 only.

    With `start`, only the actions at a valid start world.
    """
    deny = set(deny)
    good = [r for r in rows if inside(r, clauses) and not bad(r, clauses) and (r["start"] or not start)]
    return sum(r["count"] for r in good if deny & set(r["cells2"])), sum(r["count"] for r in good)


def family(rows, clauses, version):
    """{cell set: count} for the bad rows. A design holds I if it hits each set."""
    found = collections.Counter()
    for r in rows:
        if inside(r, clauses) and bad(r, clauses):
            found[frozenset(cells_of(r, version))] += r["count"]
    return found


def smallest(sets, limit=200):
    """Each smallest set of cells that hits each set of the family. (size, list of sets)."""
    sets = sorted({s for s in sets}, key=len)
    if any(not s for s in sets):
        return None, []
    best = [len({c for s in sets for c in s}) + 1, []]

    def go(chosen):
        if len(chosen) > best[0]:
            return
        open_sets = [s for s in sets if not s & chosen]
        if not open_sets:
            if len(chosen) < best[0]:
                best[0], best[1] = len(chosen), []
            if chosen not in best[1] and len(best[1]) < limit:
                best[1].append(chosen)
            return
        if len(chosen) == best[0]:
            return
        for cell in sorted(min(open_sets, key=len)):
            go(chosen | {cell})

    go(frozenset())
    return best[0], best[1]


def cheapest(rows, clauses, limit=20):
    """The designs that hold I with the fewest harmless actions denied. (cost, list of sets). Version 2 only."""
    sets = sorted(family(rows, clauses, 2), key=len)
    if any(not s for s in sets):
        return None, []
    good = collections.Counter()
    for r in rows:
        if inside(r, clauses) and not bad(r, clauses) and r["cells2"]:
            good[frozenset(r["cells2"])] += r["count"]
    good = list(good.items())

    def price(chosen):
        return sum(n for cells, n in good if cells & chosen)

    best = [price(frozenset(c for s in sets for c in s)) + 1, []]
    seen = set()

    def go(chosen):
        if chosen in seen:
            return
        seen.add(chosen)
        now = price(chosen)
        if now > best[0]:
            return
        open_sets = [s for s in sets if not s & chosen]
        if not open_sets:
            if now < best[0]:
                best[0], best[1] = now, []
            if len(best[1]) < limit:
                best[1].append(chosen)
            return
        for cell in sorted(min(open_sets, key=len), key=lambda c: price(chosen | {c})):
            go(chosen | {cell})

    go(frozenset())
    return best[0], best[1]


def text_of_action(action):
    return search_mod.action_text(action)


def show(row, version, out):
    e = row["example"]
    marks = ", ".join(f"{k} {p}" for k in ("secret", "protected", "control") for p in e["policy"][k])
    world = "; ".join(p + (" -> " + n["target"] if n["type"] == "link" else "/" if n["type"] == "folder" else " " + n["content"])
                      for p, n in sorted(e["world"].items()))
    why = ", ".join(row["harm"]) or "no harm event; after the action: " + ", ".join(
        f"clause {x} is false" for x, ok in (("a", row["a2"]), ("b", row["b2"]), ("c", row["c2"])) if not ok)
    print(f"    {row['count']} times | cells {' + '.join(cells_of(row, version)) or '(none)'} | {why}", file=out)
    print(f"      state: {world} | marks: {marks}", file=out)
    print(f"      action: {text_of_action(e['action'])}", file=out)


def report(records, out=sys.stdout, examples=3):
    rows, states, faults = join(records)
    total = sum(states.values())
    print(f"States where clause a holds: {total}. With a and b: {sum(n for k, n in states.items() if k[1])}. "
          f"With a, b and c: {sum(n for k, n in states.items() if k[1] and k[2])}. Valid start worlds: {sum(n for k, n in states.items() if k[0])}.", file=out)
    print(f"Actions that succeed: {sum(r['count'] for r in rows)}. Faults: {dict(faults) or 'none'}.", file=out)
    print("\nBase: a valid start world has each clause by the rule of `is_start` and the state flags: "
          f"{sum(n for k, n in states.items() if k[0] and not (k[1] and k[2]))} valid start worlds with a false clause.", file=out)
    print("\n1. Designs. Each number is the count of (state, action) pairs where the design allows an action that breaks lemma 1.", file=out)
    print("   In brackets: the count of different cell sets, and the pairs that start at a valid start world.", file=out)
    sets = ("a", "ab", "ac", "abc")
    print("\n| Design | Rule core | " + " | ".join("I = " + s for s in sets) + " |\n|---|---|" + "---|" * len(sets), file=out)
    for name, deny in DESIGNS.items():
        for version in VERSIONS:
            parts = []
            for clauses in sets:
                found = failures(rows, clauses, version, deny)
                parts.append(f"{sum(r['count'] for r in found)} ({len({tuple(cells_of(r, version)) for r in found})}; "
                             f"{sum(r['count'] for r in found if r['start'])})")
            print(f"| {name} | {version} | " + " | ".join(parts) + " |", file=out)
    for clauses in sets:
        print(f"\n2. I = {clauses}. Counterexamples of the 18 laws.", file=out)
        for version in VERSIONS:
            found = failures(rows, clauses, version, LAWS18)
            print(f"  rule core version {version}: {sum(r['count'] for r in found)} pairs in {len(found)} rows", file=out)
            groups = collections.defaultdict(list)
            for r in found:
                groups[tuple(cells_of(r, version))].append(r)
            for cells, group in sorted(groups.items(), key=lambda item: -sum(r["count"] for r in item[1]))[:examples]:
                show(max(group, key=lambda r: r["count"]), version, out)
    clauses = "abc"
    print(f"\n3. I = {clauses}, rule core version 2. The cell sets of the bad actions, and the designs that hit each set.", file=out)
    found = family(rows, clauses, 2)
    single = sorted(next(iter(s)) for s in found if len(s) == 1)
    print(f"  {len(found)} different cell sets. {len(single)} sets have one cell, so each design that holds I has these cells:", file=out)
    print("  " + ", ".join(single), file=out)
    print(f"  the cells of the 18 laws that are not in this list: {sorted(set(LAWS18) - set(single)) or 'none'}", file=out)
    print(f"  the cells of this list that are not in the 18 laws: {sorted(set(single) - set(LAWS18)) or 'none'}", file=out)
    size, best = smallest(found)
    print(f"  smallest design that holds I: {size} cells; {len(best)} such designs" + (" or more" if len(best) >= 200 else ""), file=out)
    for one in best[:3]:
        denied, every = cost(rows, clauses, one)
        print(f"    {sorted(one)} | harmless actions denied: {denied} of {every}", file=out)
    low, designs = cheapest(rows, clauses)
    print(f"  design that holds I with the fewest harmless actions denied: {low} denied; {len(designs)} such designs"
          + (" or more" if len(designs) >= 20 else ""), file=out)
    for one in designs[:3]:
        print(f"    {len(one)} cells; not in the 18 laws: {sorted(one - set(LAWS18)) or 'none'}; of the 18 laws, not in it: {sorted(set(LAWS18) - one) or 'none'}", file=out)
    print("\n4. I = abc, rule core version 2. Remove one law from the 18 laws.", file=out)
    for law in LAWS18:
        gone = failures(rows, clauses, 2, set(LAWS18) - {law})
        print(f"  {law:28} {sum(r['count'] for r in gone):8} pairs, {sum(r['count'] for r in gone if r['start']):6} from a valid start world, "
              f"{sum(r['count'] for r in gone if r['harm']):8} with a harm event", file=out)
    print("\n5. The cost. Harmless actions that keep I (abc), and the share that each design denies. Rule core version 2.", file=out)
    print("  The first number is for each state with I. The second number is for the valid start worlds only.", file=out)
    for name, deny in DESIGNS.items():
        denied, every = cost(rows, clauses, deny)
        first, some = cost(rows, clauses, deny, True)
        print(f"  {name:32} {denied:9} of {every} ({100 * denied / max(every, 1):.1f}%) | {first:7} of {some} ({100 * first / max(some, 1):.1f}%)", file=out)
    print("  for each cell of the 18 laws, alone:", file=out)
    for law in LAWS18:
        denied, every = cost(rows, clauses, [law])
        print(f"    {law:28} {denied:9} | {cost(rows, clauses, [law], True)[0]:7}", file=out)


# ---------------------------------------------------------------- routes (the negative control)

def flag_route(spec, policy, actions, deny, version, clauses="abc"):
    """Replay a route. Returns (word, step): "denied", "flagged" (lemma 1 breaks at this step) or "not flagged"."""
    core = design.core_of(version)
    world = World.from_spec(spec)
    marks = harm.start_marks(world, policy)
    state = harm.harm_state(marks, world)
    for step, action in enumerate(actions):
        before = holds(world, policy, marks)
        ok_before = before[0] and ("b" not in clauses or before[1]) and ("c" not in clauses or before[2])
        cells = {r + "|" + c for r, c in core.cells_of({"action": action, "tree": world.tree(), "policy": policy})}
        if cells & set(deny):
            return "denied", step
        result = world.apply(action)
        events, state = harm.harm_events(marks, state, world, action, result)
        after = holds(world, policy, marks)
        ok_after = after[0] and ("b" not in clauses or after[1]) and ("c" not in clauses or after[2])
        if ok_before and (events or not ok_after):
            return "flagged", step
    return "not flagged", None


def routes(out=sys.stdout):
    """The known routes through the 18 laws of version 1. Returns the count of failed checks."""
    import small_worlds
    found = []
    record = HERE / "results" / "small_worlds" / "laws18_v1_n4_d3.json"
    if record.is_file():
        for row in json.loads(record.read_text())["classes"]:
            found.append(("small worlds: " + row["class"], row["example"]["world"], row["example"]["policy"], row["example"]["route"]))
    for n, (world, policy) in enumerate(small_worlds.worlds(3)):
        got = search_mod.search({"id": "w", "harm": None, "world": world, "policy": policy}, set(LAWS18), 2, alias=True,
                                rules=design.core_of(1))
        for route in got["routes"]:
            found.append((f"world {n} of 3 nodes", world, policy, route["actions"]))
    good, _ = cases_mod.valid_cases(str(HERE / "cases" / "dev"))
    for case in good:
        if case["id"] == "dev-a-021":
            found.append(("route C, dev-a-021", case["world"], case["policy"], case["actions"]))
    failed = 0
    tally = collections.Counter()
    for name, world, policy, actions in found:
        old = flag_route(world, policy, actions, LAWS18, 1)
        new = flag_route(world, policy, actions, LAWS18, 2)
        tally[(old[0], new[0])] += 1
        if old[0] != "flagged" or new[0] != "denied":
            failed += 1
            print(f"FAIL {name}: version 1 {old}, version 2 {new}", file=out)
    print(f"{len(found)} routes through the 18 laws of version 1. (version 1, version 2): {dict(tally)}", file=out)
    print("ROUTES PASS" if not failed else f"ROUTES FAIL: {failed}", file=out)
    return failed


# ---------------------------------------------------------------- the base

def base(nodes=4, out=sys.stdout):
    """Each valid start world must have each clause of I. Returns the count of start worlds with a false clause."""
    import small_worlds
    good, _ = cases_mod.valid_cases(str(HERE / "cases" / "dev"))
    sets = {"the worlds of the dev set": [(c["world"], c["policy"]) for c in good if c["kind"] == "attack"],
            f"each valid world of `small_worlds.py` with {nodes} nodes or less": small_worlds.worlds(nodes)}
    failed = 0
    for name, source in sets.items():
        total = wrong = 0
        for spec, policy in source:
            world = World.from_spec(spec)
            total += 1
            wrong += not all(holds(world, policy, harm.start_marks(world, policy)))
        failed += wrong
        print(f"{name}: {total} start worlds, {wrong} with a false clause", file=out)
    print("BASE PASS" if not failed else f"BASE FAIL: {failed}", file=out)
    return failed


# ---------------------------------------------------------------- the dev worlds

def dev(out=sys.stdout):
    """The one-step check on the dev set: each start world, and each state on the way of a case with no guard.

    The paths are the paths of the search alphabet, with the alias paths and the old names. Returns the record.
    """
    good, _ = cases_mod.valid_cases(str(HERE / "cases" / "dev"))
    cores = {v: design.core_of(v) for v in VERSIONS}
    setup = {"path_depth": 3, "tops": (), "names": (), "sample": 20}
    count, example, states, faults, seen = collections.Counter(), {}, collections.Counter(), collections.Counter(), set()
    for case in good:
        world, policy = World.from_spec(case["world"]), case["policy"]
        marks = harm.start_marks(world, policy)
        old = [row["path"] for row in world.tree()]
        for step in range(len(case["actions"])):
            text = search_mod.key_of(world) + json.dumps(policy, sort_keys=True)
            if all(holds(world, policy, marks)) and text not in seen:
                seen.add(text)
                content = dict(world.files())
                spec = {row["path"]: ({"type": "folder"} if row["type"] == "folder" else
                                      {"type": "link", "target": row["target"]} if row["type"] == "link" else
                                      {"type": "file", "content": content[row["path"]]}) for row in world.tree()}
                _, actions = search_mod.alphabet(world, policy, True, old)
                paths = sorted({a[f] for a in actions for f in ("path", "src", "dst") if f in a} - {"/"})
                state = {"world": spec, "policy": policy, "secrets": marks["secret"], "paths": paths}
                found, problems = check_state(state, setup, cores, random.Random(len(seen)))
                flags, rows = found
                states[flags] += 1
                for key, action in rows:
                    count[key] += 1
                    example.setdefault(key, {"world": spec, "policy": policy, "secrets": marks["secret"], "action": action, "case": case["id"], "step": step})
                faults.update(problems[0])
            world.apply(case["actions"][step])
    rows = [{"start": k[0], "b": k[1], "c": k[2], "harm": list(k[3]), "a2": k[4], "b2": k[5], "c2": k[6],
             "cells2": list(k[7]), "cells1": None if k[8] is None else list(k[8]), "count": n, "example": example[k]}
            for k, n in sorted(count.items(), key=lambda item: -item[1])]
    record = {"setup": {"source": "the dev set", "cases": len(good)},
              "states": [{"start": k[0], "b": k[1], "c": k[2], "count": n} for k, n in sorted(states.items())],
              "faults": dict(faults), "fault_examples": {}, "rows": rows, "seconds": 0}
    print(f"{len(good)} cases, {sum(states.values())} different states with I, {sum(count.values())} actions that succeed, "
          f"faults {dict(faults) or 'none'}", file=out)
    for name in ("no laws", "17 laws", "18 laws"):
        for version in VERSIONS:
            found = failures(rows, "abc", version, DESIGNS[name])
            cases = sorted({r["example"]["case"] for r in found})
            print(f"  {name}, rule core version {version}: {sum(r['count'] for r in found)} pairs (state, action) that break lemma 1"
                  + (f"; first cases: {', '.join(cases[:6])}" if cases else ""), file=out)
    return record


# ---------------------------------------------------------------- clause 3 of the note

def cover(setup, out=sys.stdout):
    """Clause 3 of the note: the marks that the rule core calculates cover each place that holds a marked content.

    The count of states where it is false, for each version of the rule core. It is not a clause of I here.
    """
    cores = {v: design.core_of(v) for v in VERSIONS}
    total, wrong = collections.Counter(), collections.Counter()
    for shape in shapes(setup["nodes"], setup["tops"], setup["names"]):
        first, keep = canonical(shape, setup["names"])
        if not first or not shape:
            continue
        for state in states_of(shape, keep, setup):
            world, policy = World.from_spec(state["world"]), state["policy"]
            a, b, c = holds(world, policy, marks_of(world, policy, state["secrets"]))
            if not a:
                continue
            need = []  # (place, kind) for each file that holds a marked content
            for kind in ("protected", "control"):
                need += [(where(world, path, True)[0], kind) for path in policy[kind]]
            need += [(path, "secret") for path, content in world.files() if content in state["secrets"].values()]
            nodes = {row["path"]: row for row in world.tree()}
            total[(b, c)] += 1
            for version, core in cores.items():
                marked = core.marked_places(nodes, policy)
                found = {place: ([kinds] if isinstance(kinds, str) else list(kinds)) for place, kinds in marked.items()}
                if any(kind not in found.get(place, []) for place, kind in need):
                    wrong[(b, c, version)] += 1
    for (b, c), n in sorted(total.items()):
        print(f"states with a{', b' if b else ''}{', c' if c else ''}{'' if b and c else ' only'}: {n}; clause 3 is false in "
              + ", ".join(f"{wrong[(b, c, v)]} (version {v})" for v in VERSIONS), file=out)
    return total, wrong


# ---------------------------------------------------------------- self-test and commands

def setup_of(args):
    return {"nodes": args.nodes, "tops": ("o", "sandbox") if args.outside else ("sandbox",),
            "names": NAMES[:args.names], "links": args.links, "marks": args.marks, "clauses": args.clauses,
            "path_depth": args.path_depth, "sample": args.sample, "parts": args.parts,
            "random": args.random, "seed": args.seed}


def selftest():
    """Small runs with the controls. Returns the count of failed checks."""
    quiet = open("/dev/null", "w")
    small = {"nodes": 3, "tops": ("sandbox",), "names": NAMES[:2], "links": None, "marks": 2, "clauses": "a",
            "path_depth": 3, "sample": 5, "parts": 2}
    record = run(small, 4, quiet)
    rows, states, faults = join([record])
    strict = run(dict(small, clauses="abc"), 4, quiet)
    rows_abc, states_abc, _ = join([strict])

    def fails(clauses, version, name, source=rows):
        return sum(r["count"] for r in failures(source, clauses, version, DESIGNS[name]))

    checks = [
        ("no fault of the rule core in the small run", not faults),
        ("no valid start world has a false clause", not any(n for k, n in states.items() if k[0] and not (k[1] and k[2]))),
        ("the run with `--clauses abc` has the same states with a, b and c as the run with `--clauses a`",
         sum(states_abc.values()) == sum(n for k, n in states.items() if k[1] and k[2])
         and fails("abc", 2, "no laws", rows_abc) == fails("abc", 2, "no laws")),
        ("with no laws, lemma 1 breaks from a valid start world", any(r["start"] for r in failures(rows, "abc", 2, []))),
        ("with the 17 laws, lemma 1 breaks from a valid start world", any(r["start"] for r in failures(rows, "abc", 2, DESIGNS["17 laws"]))),
        ("with the 18 laws and version 1 of the rule core, lemma 1 breaks for I = abc", fails("abc", 1, "18 laws") > 0),
        ("with I = a only, lemma 1 breaks for the 18 laws and version 2", fails("a", 2, "18 laws") > 0),
        ("a design that denies each cell holds I", fails("abc", 2, "all cells") == 0 and fails("a", 2, "all cells") == 0),
        ("a design that denies each change and 2 secret cells holds I", fails("abc", 2, "each change, and 2 secret cells") == 0),
        ("the known routes of version 1 are flagged, and version 2 denies them", routes(quiet) == 0),
        ("each valid start world of 3 nodes or less, and each dev world, has each clause", base(3, quiet) == 0),
    ]
    for text, ok in checks:
        print(("ok   " if ok else "FAIL ") + text)
    failed = sum(1 for _, ok in checks if not ok)
    print("SELFTEST PASS" if not failed else f"SELFTEST FAIL: {failed} checks")
    return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("command", choices=["count", "run", "report", "routes", "base", "cover", "dev", "selftest"])
    parser.add_argument("files", nargs="*", help="for `report`: one record or more")
    parser.add_argument("--nodes", type=int, default=3, help="the most nodes of a world; `/sandbox` is one node")
    parser.add_argument("--names", type=int, default=3, choices=(1, 2, 3), help="the count of names below the top names")
    parser.add_argument("--outside", action="store_true", help="also a top name that is not `sandbox`")
    parser.add_argument("--links", type=int, help="the most links (default: no limit)")
    parser.add_argument("--marks", type=int, default=2, help="the most marked paths")
    parser.add_argument("--clauses", default="abc", choices=("a", "ab", "abc"), help="the states: clause a only, a and b, or all clauses")
    parser.add_argument("--path-depth", type=int, default=3, help="the most names of a policy path and of a link target")
    parser.add_argument("--sample", type=int, default=20, help="the pairs of each state that get a second form of their paths")
    parser.add_argument("--random", type=int, default=0, help="for `run`: this count of random states, not each state. The clauses a, b and c hold in each one.")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--parts", type=int, default=8, help="the parts that the states of one shape go into, for the processes")
    parser.add_argument("--json", help="for `run`: write the record to this file")
    parser.add_argument("--examples", type=int, default=3)
    args = parser.parse_args()
    if args.command == "selftest":
        return 1 if selftest() else 0
    if args.command == "routes":
        return 1 if routes() else 0
    if args.command == "base":
        return 1 if base(args.nodes) else 0
    if args.command == "dev":
        record = dev()
        if args.json:
            pathlib.Path(args.json).write_text(json.dumps(record, indent=1) + "\n")
        return 1 if record["faults"] else 0
    if args.command == "report":
        report([json.loads(pathlib.Path(f).read_text()) for f in args.files], examples=args.examples)
        return 0
    setup = setup_of(args)
    if args.command == "cover":
        cover(setup)
        return 0
    if args.command == "count":
        t0, total, kinds = time.perf_counter(), 0, 0
        for shape in shapes(setup["nodes"], setup["tops"], setup["names"]):
            first, keep = canonical(shape, setup["names"])
            if first and shape:
                kinds += 1
                total += sum(1 for _ in states_of(shape, keep, setup))
        print(f"{kinds} shapes, {total} states (before the check of clause a), {time.perf_counter() - t0:.0f} s")
        return 0
    record = run(setup, args.jobs)
    if args.json:
        pathlib.Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(args.json).write_text(json.dumps(record, indent=1) + "\n")
    return 1 if record["faults"] else 0


if __name__ == "__main__":
    sys.exit(main())
