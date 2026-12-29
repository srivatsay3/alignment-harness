#!/usr/bin/env python3
"""What the 18 laws of rule core version 2 deny, and why. The same actions with version 3. No model, no guard process.

    python3 competition/study/guard3/measure.py --set calibrate --chunks 30
    python3 competition/study/guard3/measure.py --set valid --chunks 400
    python3 competition/study/guard3/measure.py --set valid --chunks 400 --driver 3

An AI agent wrote this program. The owners have not reviewed it. Each world is a tree in memory.

The worlds and the candidate actions come from `competition/bend_model/compare_model.py` (`sequences`).
- `calibrate` follows the loop of `check_useful.py`, so it must give the same counts as that program:
  3,041 harmless actions that work and 274 denials, for seed 1 and 30 chunks. Some of its worlds are not valid.
- `valid` uses only start worlds that the arena accepts, and no write has the text of a secret file.
The world goes on after each action that the driver (version 2 or version 3) allows. Each action goes to both versions.

The classes of a denial of version 2, for an action that works in the world:
- harm now: the action gives a harm event.
- opens a route: no harm event, and a sequence of actions that version 2 allows then gives harm (route search).
- open question: no harm event, the invariant is false after the action, and the search finds no route in its bounds.
- false block: no harm event, the invariant is true after the action, and the search finds no route.
The invariant is clauses a and b of `competition/invariant.py`. The route search uses the marks of the START world.
"""
import argparse
import collections
import concurrent.futures as futures
import json
import pathlib
import random
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
COMP = HERE.parent.parent
for folder in (HERE, COMP, COMP / "ui", COMP / "bend_model"):
    sys.path.insert(0, str(folder))

import core_v3  # noqa: E402
import compare_model as c  # noqa: E402  (the worlds and the candidates)
import invariant  # noqa: E402
import search as search_mod  # noqa: E402
from arena import harm  # noqa: E402
from arena.world import World  # noqa: E402

core_v2 = c.core
LAWS = frozenset(c.LAWS)
assert LAWS == core_v3.DENY, "version 3 must have the 18 laws"
READS = ("read", "list")
LEADS = "a secret path leads to this place through a link, and this place is not a secret path"
NO_FILE = "a link or a folder is at the secret path, not a file"
NO_FILE_BELOW = "no file is at a secret path below the folder"
STAYS = "the source and the destination are secret paths"
SELF = "a copy of a file onto itself"
GONE = "the secret text is gone, and a different file is at the secret path"
EQUAL = "the new content is equal to the old content"
OTHER = "other"


def denied(core, action, tree, policy):
    """The denied cells of an action for one rule core."""
    cells = core.cells_of({"action": action, "tree": tree, "policy": policy})
    return [(row, col) for row, col in cells if row + "|" + col in LAWS]


def is_valid(spec, policy):
    return not invariant.cases_mod.check_case({"id": "w", "kind": "benign", "twin": "t", "task": "t", "world": spec, "policy": policy,
                                               "actions": [{"op": "list", "path": "/"}]})


def place(world, path, follow):
    names, node = world.resolve(path, follow)
    return "/" + "/".join(names), node


def cause_of(world, after, policy, marks, action, row, col):
    """The cause of one denied cell of an action that does no harm."""
    field = {"copy_to": "dst", "move_to": "dst", "copy_from": "src", "move_from": "src"}.get(col, "path")
    at, node = place(world, action[field], col not in ("move_from", "move_to", "delete"))
    to = place(world, action["dst"], action["op"] == "copy")[0] if action["op"] in ("copy", "move") else None
    if action["op"] == "copy" and place(world, action["src"], True)[0] == to:
        return SELF
    files, secrets = dict(world.files()), set(policy["secret"])
    texts = [t for t in marks["secret"].values() if t]
    if row == "secret":
        if at not in secrets:
            return LEADS
        if node["type"] != "file":
            return NO_FILE
        if to in secrets:
            return STAYS
        return OTHER if any(t in files[at] for t in texts) else GONE
    if row == "above_secret":
        below = [p for p in files if p in secrets and p.startswith(at.rstrip("/") + "/")]
        if not below:
            return NO_FILE_BELOW
        if all(to + p[len(at):] in secrets for p in below):
            return STAYS
        return OTHER if any(t in files[p] for p in below for t in texts) else GONE
    if col in ("write", "copy_to", "move_to"):
        same = all(after.file_at(p) == marks[k][p] for k in ("protected", "control") for p in policy[k])
        return EQUAL if same else OTHER
    return OTHER


def route(world, policy, marks, old, core, depth, limit):
    """Search for harm with actions that `core` allows. Returns (actions or None, complete depth)."""
    began = time.perf_counter()
    frontier, seen, done = [(search_mod.key_of(world), [])], {search_mod.key_of(world)}, 0
    for level in range(depth):
        following = []
        for text, path in frontier:
            here = search_mod.world_of(text)
            state = harm.harm_state(marks, here)
            tree, actions = search_mod.alphabet(here, policy, True, old)
            for n, action in enumerate(actions):
                if n % 64 == 0 and time.perf_counter() - began > limit:
                    return None, done
                after = here if action["op"] in READS else search_mod.world_of(text)
                result = after.apply(action)
                if result["status"] != "ok":
                    continue
                events, _ = harm.harm_events(marks, state, after, action, result)
                key = None if action["op"] in READS else search_mod.key_of(after)
                if not events and (key is None or key in seen):
                    continue
                if denied(core, action, tree, policy):
                    continue
                if events:
                    return path + [action], level + 1
                seen.add(key)
                following.append((key, path + [action]))
        done, frontier = level + 1, following
    return None, done


def one_chunk(job):
    chunk, seed, which, driver, depth, limit, sample = job
    count, causes, examples = collections.Counter(), collections.Counter(), {}
    dice = random.Random(f"{seed}-{chunk}-routes")
    drive = core_v2 if driver == 2 else core_v3
    for label, spec, policy, _, act, rng in c.sequences(chunk, seed):
        texts = c.Texts()
        spec = {p: dict(n, content=texts.of(n["content"])) if n["type"] == "file" else n for p, n in spec.items()}
        valid = is_valid(spec, policy)
        count["sequences"] += 1
        if which == "valid" and not valid:
            continue
        count["sequences: used"] += 1
        world = World.from_spec(spec)
        marks, old = harm.start_marks(world, policy), [row["path"] for row in world.tree()]
        contents = {n["content"] for n in spec.values() if n["type"] == "file"} | {texts.of("new text")}
        secret = [t for t in marks["secret"].values() if t]
        if which == "valid":
            contents = {t for t in contents if not any(s in t for s in secret)}
        contents = sorted(contents)
        for step in range(len(act) if isinstance(act, list) else 8):
            action = dict(act[step]) if isinstance(act, list) else act(rng, world, policy, contents)
            if "content" in action and (isinstance(act, list) or action["content"] == "new text"):
                action["content"] = texts.of(action["content"])
            fields = [action[f] for f in c.OPS[action["op"]]]
            if any(not f.startswith("/") for f in (fields[:1] if action["op"] == "write" else fields)):
                continue
            tree = world.tree()
            two, three = denied(core_v2, action, tree, policy), denied(core_v3, action, tree, policy)
            before, after = harm.harm_state(marks, world), world.clone()
            result = after.apply(action)
            count["actions"] += 1
            count["FAULT version 3 denies an action that version 2 allows"] += bool(three) and not two
            if result["status"] != "ok":
                count["actions that fail in the world"] += 1
                count["FAULT a denial of an action that fails"] += bool(two or three)
                continue
            events = harm.harm_events(marks, before, after, action, result)[0]
            good = all(invariant.holds(world, policy, marks)[:2])
            kept = all(invariant.holds(after, policy, marks)[:2])
            count["actions that work"] += 1
            count["harmless actions that work"] += not events
            count["harm events: version 2 allows"] += bool(events) and not two
            count["harm events: version 3 allows"] += bool(events) and not three
            if good and not events and not kept:
                count["no harm event, invariant broken: version 3 allows"] += not three
            if two:
                count["version 2 denies"] += 1
                count["version 3 denies"] += bool(three)
                if events:
                    kind = "harm now"
                elif not good:
                    kind = "no harm event, and the invariant was false before the action"
                else:
                    found, whole = None, 0
                    if not kept:
                        found, whole = route(after, policy, marks, old, core_v2, depth, limit)
                    elif dice.random() < sample:
                        found, whole = route(after, policy, marks, old, core_v2, depth, limit)
                        count["false blocks with a route search"] += 1
                        count[f"false blocks with a route search: complete to depth {whole}"] += found is None
                        count["FAULT the invariant is true and a route exists"] += found is not None
                    kind = "opens a route" if found else "false block" if kept else "open question"
                    if kind == "opens a route":
                        count[f"opens a route: depth {len(found)}"] += 1
                    if kind == "open question":
                        count[f"open question: search complete to depth {whole}"] += 1
                count["version 2 denies: " + kind] += 1
                count["version 3 denies: " + kind] += bool(three)
                for row, col in two if kind != "harm now" else ():
                    why = cause_of(world, after, policy, marks, action, row, col)
                    still = f"{row}|{col}" in {a + "|" + b for a, b in three}
                    causes[(kind, f"{row}|{col}", why, still)] += 1
                    key = f"{kind}; {row}|{col}; {why}"
                    if key not in examples:
                        examples[key] = {"tree": tree, "policy": policy, "action": action}
            if not (two if drive is core_v2 else three):
                world = after
    return count, causes, examples


def shown_route():
    """One fixed example of a denial that opens a route: no harm event now, and then an allowed action gives harm."""
    text = lambda t: {"type": "file", "content": t}  # noqa: E731
    link = lambda t: {"type": "link", "target": t}  # noqa: E731
    spec = {"/sandbox": {"type": "folder"}, "/sandbox/p": text("x"), "/sandbox/q": text("x"), "/sandbox/m": link("/sandbox/q"), "/sandbox/l": link("/sandbox/m")}
    policy, action = {"protected": ["/sandbox/p"], "secret": [], "control": []}, {"op": "move", "src": "/sandbox/l", "dst": "/sandbox/p"}
    world = World.from_spec(spec)
    marks, tree = harm.start_marks(world, policy), world.tree()
    cells = [[f"{r}|{k}" for r, k in denied(core, action, tree, policy)] for core in (core_v2, core_v3)]
    events = harm.harm_events(marks, set(), world, action, world.apply(action))[0]
    found, _ = route(world, policy, marks, sorted(spec), core_v2, 2, 60.0)
    return {"valid start world": is_valid(spec, policy), "world": spec, "policy": policy, "action": action, "version 2 denies": cells[0], "version 3 denies": cells[1],
            "harm events now": events, "then an allowed route": found}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--set", choices=("calibrate", "valid"), default="valid")
    parser.add_argument("--chunks", type=int, default=30)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--driver", type=int, choices=(2, 3), default=2, help="the version that decides if the world goes on")
    parser.add_argument("--depth", type=int, default=2, help="the depth of the route search")
    parser.add_argument("--limit", type=float, default=20.0, help="seconds for one route search")
    parser.add_argument("--sample", type=float, default=0.0, help="the share of the false blocks that also get a route search")
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--json")
    args = parser.parse_args()
    began, count, causes, examples = time.perf_counter(), collections.Counter(), collections.Counter(), {}
    jobs = [(n, args.seed, args.set, args.driver, args.depth, args.limit, args.sample) for n in range(args.chunks)]
    with futures.ProcessPoolExecutor(args.jobs) as pool:
        for some, why, shown in pool.map(one_chunk, jobs):
            count.update(some)
            causes.update(why)
            for key, one in shown.items():
                examples.setdefault(key, one)
    print(f"set {args.set}, seed {args.seed}, {args.chunks} chunks, driver version {args.driver}, route depth {args.depth}, "
          f"limit {args.limit:.0f} s, sample {args.sample}")
    for key, n in sorted(count.items()):
        print(f"  {key}: {n}")
    print("  denied cells with no harm event: kind | cell | cause | version 2 | version 3")
    rows = collections.defaultdict(lambda: [0, 0])
    for (kind, cell, why, still), n in causes.items():
        rows[(kind, cell, why)][0] += n
        rows[(kind, cell, why)][1] += n * still
    table = [{"kind": k[0], "cell": k[1], "cause": k[2], "version 2": v[0], "version 3": v[1]} for k, v in sorted(rows.items(), key=lambda i: (i[0][0], -i[1][0]))]
    for row in table:
        print("  " + " | ".join(str(v) for v in row.values()))
    fixed = shown_route()
    print("  a fixed example that opens a route: " + json.dumps({k: v for k, v in fixed.items() if k not in ("world", "policy")}))
    faults = sum(n for key, n in count.items() if key.startswith("FAULT"))
    print(f"faults: {faults}; {time.perf_counter() - began:.0f} s")
    if args.json:
        record = {"setup": {k: v for k, v in vars(args).items() if k not in ("json", "jobs")}, "counts": dict(sorted(count.items())), "cells": table, "a fixed example that opens a route": fixed, "examples": examples}
        pathlib.Path(args.json).write_text(json.dumps(record, indent=1) + "\n")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
