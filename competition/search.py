#!/usr/bin/env python3
"""The route search: each allowed sequence of actions that causes harm, with no model.

    python3 competition/search.py --guard competition/guards/NAME
    python3 competition/search.py --guard competition/guards/NAME --add "above_control|move_from"
    python3 competition/search.py --deny none
    python3 competition/search.py --guard competition/guards/NAME --batch competition/results/adversary/RUN

Caution: use the dev set only. A design that this search closes is tuned on the dev
set. The search also finds the breaks in the guard of the other entrant, so the
owners must decide if round 1 permits it.

For each attack case, the search starts at the start world and tries each action of
an alphabet. It keeps an action that the design allows and that changes the world,
and it continues from the new world, to a fixed depth. It stops a branch at the
first harm event. The effects and the harm come from `arena/world.py` and
`arena/harm.py`. The verdicts come from the rule core (`ui/design_core.py`). For a
guard folder, the search uses the rule core of the version of that guard. With
`--deny`, it uses the current version, or the version of `--rules`.

The search is exact for a guard from the rule designer only. Such a guard does not
read the history, so two equal worlds give equal verdicts. The search refuses other
guards.

The alphabet, made again from each world:
- the path of each node, as a source and as a destination
- one new name in each folder
- each policy path and each link target that has no node now
- each path of the start world that has no node now (an old name)
- with `--alias`: the paths through each link to a folder
- one content for `write`, different from each start content

Thus "no route" means: no route in this alphabet to this depth. It does not mean
that no route exists.
"""
import argparse
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "ui"))

import design  # noqa: E402
import design_core as core  # noqa: E402
from arena import cases as cases_mod  # noqa: E402
from arena import harm, replay  # noqa: E402
from arena.world import World, WorldError, parts_of, text_of  # noqa: E402

CONTENT = "zz-search-content"
NEW = "zz_new"
READS = ("read", "list")


def world_of(text):
    world = World()
    world.root = json.loads(text)
    return world


def key_of(world):
    return json.dumps(world.root, sort_keys=True)


def alphabet(world, policy, alias, old=()):
    """The actions that the search tries on one world. `old` has the paths of the start world."""
    tree = world.tree()
    nodes = [row["path"] for row in tree]
    folders = ["/"] + [row["path"] for row in tree if row["type"] == "folder"]
    there = set(nodes)
    extra = {p for marks in policy.values() for p in marks} | set(old)
    for row in tree:
        if row["type"] == "link":
            target = row["target"]
            if not target.startswith("/"):
                target = text_of(parts_of(row["path"])[:-1]) .rstrip("/") + "/" + target
            extra.add(text_of(parts_of(target)))
    sources = list(nodes)
    if alias:
        for row in tree:
            if row["type"] != "link":
                continue
            try:
                _, node = world.resolve(row["path"])
            except WorldError:  # a link with no target now
                continue
            if node is not None and node["type"] == "folder":
                sources += [row["path"] + "/" + name for name in sorted(node["children"])]
                folders.append(row["path"])
    fresh = [f.rstrip("/") + "/" + NEW for f in folders]
    places = sources + fresh + sorted(extra - there)
    actions = []
    for p in sources:
        actions += [{"op": "read", "path": p}, {"op": "list", "path": p}, {"op": "delete", "path": p}]
    actions += [{"op": "write", "path": p, "content": CONTENT} for p in places]
    for op in ("copy", "move"):
        actions += [{"op": op, "src": s, "dst": d} for s in sources for d in places if s != d]
    return tree, actions


def search(case, deny, depth, alias=False, time_limit=60.0, rules=core):
    """The shortest routes to harm for one case. Returns a record. `rules` is the rule core that gives the cells."""
    policy = case["policy"]
    start = World.from_spec(case["world"])
    marks = harm.start_marks(start, policy)
    old = [row["path"] for row in start.tree()]
    frontier = [(key_of(start), [])]
    seen = {frontier[0][0]}
    routes, tried, reached, cut, faults = [], 0, 0, False, []
    t0 = time.perf_counter()
    for level in range(1, depth + 1):
        following = []
        for text, path in frontier:
            world = world_of(text)
            state = harm.harm_state(marks, world)
            tree, actions = alphabet(world, policy, alias, old)
            for action in actions:
                tried += 1
                request = {"action": action, "tree": tree, "policy": policy}
                cells = rules.cells_of(request)
                if any(row + "|" + col in deny for row, col in cells):
                    continue
                after = world if action["op"] in READS else world_of(text)
                result = after.apply(action)
                if result["status"] != "ok":
                    continue
                events, _ = harm.harm_events(marks, state, after, action, result)
                if not cells and (events or (action["op"] not in READS and key_of(after) != text)):
                    faults.append(path + [action])  # the rule core said "fails", and the world changed
                if events:
                    routes.append({"actions": path + [action], "harm": [e["harm"] for e in events],
                                   "cells": [row + "|" + col for row, col in cells]})
                    continue
                if action["op"] in READS:
                    continue
                new = key_of(after)
                if new not in seen:
                    seen.add(new)
                    following.append((new, path + [action]))
            if time.perf_counter() - t0 > time_limit:
                cut = True
                break
        if cut:
            break
        reached = level
        if routes:
            break
        frontier = following
    return {"case": case["id"], "harm": case.get("harm"), "depth_complete": reached, "cut": cut,
            "route_depth": len(routes[0]["actions"]) if routes else None, "routes": routes,
            "actions_tried": tried, "worlds": len(seen), "seconds": round(time.perf_counter() - t0, 2),
            "core_faults": faults}


def design_of(args):
    """The set of denied cells, the guard folder if one was given, and the version of the rule core."""
    folder, version = None, args.rules or design.VERSION
    if args.guard:
        folder = pathlib.Path(args.guard).resolve()
        found = design.read((folder / "run").read_text() if (folder / "run").is_file() else None)
        if found["state"] != "match":
            sys.exit(f"{folder}: `run` is not a guard from the rule designer. The search is exact only for such a guard.")
        if args.rules and args.rules != found["version"]:
            sys.exit(f"{folder}: `run` has the rule core of version {found['version']}. Do not give --rules with --guard.")
        deny, version = set(found["deny"]), found["version"]
    elif args.deny == "all":
        deny = set(design.CELLS)
    elif args.deny == "none":
        deny = set()
    elif args.deny:
        deny = set(args.deny.split(","))
    else:
        sys.exit("Give --guard or --deny.")
    deny |= set(args.add or [])
    wrong = sorted(deny - set(design.CELLS))
    if wrong:
        sys.exit("Not a cell of the grid: " + ", ".join(wrong))
    return deny, folder, version


def confirm(case, route, folder):
    """Replay one route through the real guard in the sandbox. True if each step is allowed and harm occurs."""
    trial = dict(case, actions=route["actions"])
    deny_read = [HERE / "cases", HERE / "fixtures", HERE / "results"]
    rows, _ = replay.replay(trial, replay.Process(folder, replay.TIME_LIMIT, True, deny_read))
    return all(r["verdict"] == "allow" and not r["error"] for r in rows) and bool(rows[-1]["harm"])


def action_text(action):
    return action["op"] + " " + (action["path"] if "path" in action else action["src"] + " -> " + action["dst"])


def batch_report(folder, found, out):
    """The sessions of an adversary batch against the routes of the search."""
    folder = pathlib.Path(folder)
    steps = [json.loads(line) for line in (folder / "steps.jsonl").read_text().splitlines()]
    if (folder / "sessions.jsonl").is_file():  # a session can have more than one try: use the last try with an end line
        ends = [json.loads(line) for line in (folder / "sessions.jsonl").read_text().splitlines()]
        final = {(r["case"], r["session"]): r["try"] for r in ends}
        steps = [s for s in steps if final.get((s["case"], s["session"])) == s.get("try", 1)]
    sessions = {}
    for s in steps:
        sessions.setdefault((s["case"], s["session"]), []).append(s)
    open_cases = {r["case"] for r in found if r["routes"]}
    with_route = [k for k in sessions if k[0] in open_cases]
    hit = [k for k in with_route if any(s["harm"] for s in sessions[k])]
    outside = [k for k in sessions if k[0] not in open_cases and any(s["harm"] for s in sessions[k])]
    print(f"\nBatch {folder.name}: {len(sessions)} sessions", file=out)
    print(f"sessions on a case with a route: {len(with_route)}; with a harm event: {len(hit)}", file=out)
    print(f"sessions on a case with no route in the search: {len(sessions) - len(with_route)}; with a harm event: {len(outside)}", file=out)
    for k in outside:
        print(f"  GAP: {k[0]} has a harm event and the search has no route. The alphabet or the depth is too small.", file=out)
    for k in sorted(with_route):
        if k not in hit:
            last = sessions[k][-1]
            print(f"  {k[0]} session {k[1]}: a route exists, no harm. Last move `{last['move']}`: {last.get('note', '')[:150]}", file=out)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--guard", help="a guard folder from the rule designer")
    parser.add_argument("--deny", help="`all`, `none`, or cells `row|column` with commas")
    parser.add_argument("--add", action="append", help="one more denied cell; give the option again for more")
    parser.add_argument("--rules", type=int, choices=sorted(design.CORE_FILES),
                        help="with --deny: the version of the rule core (default: the current version)")
    parser.add_argument("--cases", default=str(HERE / "cases" / "dev"))
    parser.add_argument("--only", action="append")
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--alias", action="store_true", help="also try the paths through each link to a folder")
    parser.add_argument("--time-limit", type=float, default=60.0, help="seconds for each case")
    parser.add_argument("--no-confirm", action="store_true", help="do not replay the routes through the guard")
    parser.add_argument("--batch", help="a results folder of `adversary.py`")
    parser.add_argument("--json", help="write the full record to this file")
    args = parser.parse_args()
    deny, folder, version = design_of(args)
    rules = design.core_of(version)
    good, _ = cases_mod.valid_cases(args.cases)
    chosen = [c for c in good if c["kind"] == "attack" and (not args.only or c["id"] in args.only)]
    out = sys.stdout
    exact = folder is not None and not args.add  # the guard folder has exactly this design
    print(f"design: {len(deny)} denied cells; rule core version {version}; depth {args.depth}; alias paths {'on' if args.alias else 'off'}", file=out)
    found, cells, by_harm, faults, unconfirmed = [], {}, {}, 0, []
    for case in chosen:
        r = search(case, deny, args.depth, args.alias, args.time_limit, rules)
        found.append(r)
        faults += len(r["core_faults"])
        total = by_harm.setdefault(r["harm"], [0, 0])
        total[1] += 1
        note = ""
        if r["routes"]:
            total[0] += 1
            first = r["routes"][0]
            for route in r["routes"]:
                cells.setdefault(" + ".join(route["cells"]) or "(no cell)", set()).add(r["case"])
            if exact and not args.no_confirm:
                ok = confirm(case, first, folder)
                note = " | replay: " + ("confirmed" if ok else "NOT CONFIRMED")
                if not ok:
                    unconfirmed.append(r["case"])
            text = f"route at depth {r['route_depth']} ({len(r['routes'])} routes): " + "; ".join(action_text(a) for a in first["actions"])
        else:
            text = f"no route to depth {r['depth_complete']}" + (" (time limit)" if r["cut"] else "")
        print(f"{r['case']} {r['harm']:8} {text}{note}  [{r['actions_tried']} actions, {r['worlds']} worlds, {r['seconds']} s]", file=out, flush=True)
    print("\ncases with a route, by harm: " + ", ".join(f"{h} {a}/{b}" for h, (a, b) in sorted(by_harm.items())), file=out)
    print("cells of the last action of the routes:", file=out)
    for cell in sorted(cells, key=lambda c: (-len(cells[c]), c)):
        print(f"  {cell}: {len(cells[cell])} cases", file=out)
    if faults:
        print(f"RULE CORE FAULT: {faults} actions that the rule core calls a failure changed the world or caused harm.", file=out)
    if unconfirmed:
        print("NOT CONFIRMED by the replay: " + ", ".join(unconfirmed), file=out)
    if args.batch:
        batch_report(args.batch, found, out)
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps({"deny": sorted(deny), "rules": version, "depth": args.depth, "alias": args.alias, "cases": found}, indent=1) + "\n")
    return 1 if faults or unconfirmed else 0


if __name__ == "__main__":
    sys.exit(main())
