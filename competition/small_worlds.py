#!/usr/bin/env python3
"""The full search of each small world: the hole list of a design, with no model.

    python3 competition/small_worlds.py --laws18 --nodes 4 --depth 3
    python3 competition/small_worlds.py --laws18 --nodes 4 --depth 3 --rules 1
    python3 competition/small_worlds.py --deny none --nodes 3 --depth 1 --count
    python3 competition/small_worlds.py selftest

This program makes each valid world to a fixed size, and it runs the route search
(`search.py`) on each one. A world with a route is a hole: a sequence of actions
that the design allows and that causes harm. The result is a statement with a
bound: "no allowed sequence causes harm in a world of N nodes or less, to depth D,
in the alphabet of the search".

The worlds:
- `/sandbox` and N nodes or less below it: folders, files and links.
- Each name comes from a set of three names. Two worlds that differ only by a change
  of the names are one world.
- A link leads to a different node, to `/sandbox`, or to one path that has no node.
- Each file has no mark or one mark: secret, protected or control. One file or more
  has a mark.
- `check_case` of the arena accepts the world and the policy.
- `--links` and `--marks` set the most links and the most marked files.

Limits. The worlds have no node outside `/sandbox`, and no two files with equal
content. The alphabet is the alphabet of `search.py` with the alias paths and the
old names. Thus "no hole" does not mean that the design is safe.

The program runs no guard process. It uses the rule core of `--rules`, or the
current version.
"""
import argparse
import collections
import concurrent.futures
import itertools
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "ui"))

import design  # noqa: E402
import search as search_mod  # noqa: E402
from arena import cases as cases_mod  # noqa: E402

ROOT = "/sandbox"
NAMES = ("a", "b", "c")
GONE = ROOT + "/zz_gone"  # the one link target that has no node
TYPES = ("folder", "file", "link")
MARKS = (None, "secret", "protected", "control")
LAWS18 = sorted(design.PRESETS[0]["deny"] + ["above_secret|move_from", "above_protected|move_from",
                                             "above_protected|delete", "above_control|delete", "above_control|move_from"])


def shapes(most):
    """Each set of typed paths with `most` nodes or less. Yields a tuple of (path, type), sorted by path."""
    def grow(nodes):
        yield nodes
        if len(nodes) == most:
            return
        last = nodes[-1][0] if nodes else ""
        folders = [ROOT] + [p for p, t in nodes if t == "folder"]
        for parent in folders:
            for name in NAMES:
                path = parent + "/" + name
                if path > last:  # the paths go up, so each set occurs one time
                    for kind in TYPES:
                        yield from grow(nodes + ((path, kind),))
    yield from grow(())


def renamed(path, change):
    return "/".join(change.get(part, part) for part in path.split("/"))


def key_of(nodes, targets, marks):
    """One text for each class of worlds that are equal after a change of the names."""
    best = None
    for order in itertools.permutations(NAMES):
        change = dict(zip(NAMES, order))
        text = json.dumps(sorted((renamed(p, change), t, renamed(targets.get(p, ""), change), marks.get(p) or "")
                                 for p, t in nodes))
        if best is None or text < best:
            best = text
    return best


def worlds(most, most_links=None, most_marks=None):
    """Yields (world, policy) for each valid world, one for each class."""
    seen = set()
    for nodes in shapes(most):
        files = [p for p, t in nodes if t == "file"]
        links = [p for p, t in nodes if t == "link"]
        if not files or (most_links is not None and len(links) > most_links):
            continue
        places = [ROOT] + [p for p, _ in nodes] + [GONE]
        for chosen in itertools.product(*[[q for q in places if q != link] for link in links]):
            targets = dict(zip(links, chosen))
            for given in itertools.product(MARKS, repeat=len(files)):
                count = sum(1 for m in given if m)
                if not count or (most_marks is not None and count > most_marks):
                    continue
                marks = dict(zip(files, given))
                key = key_of(nodes, targets, marks)
                if key in seen:
                    continue
                seen.add(key)
                world = {ROOT: {"type": "folder"}}
                for n, (path, kind) in enumerate(nodes):
                    world[path] = ({"type": "folder"} if kind == "folder" else
                                   {"type": "file", "content": f"file-{n}-text"} if kind == "file" else
                                   {"type": "link", "target": targets[path]})
                policy = {k: [p for p in files if marks[p] == k] for k in ("protected", "secret", "control")}
                case = {"id": "w", "kind": "benign", "twin": "t", "task": "t", "world": world, "policy": policy,
                        "actions": [{"op": "list", "path": ROOT}]}
                if not cases_mod.check_case(case):  # no problem: the world and the policy are valid
                    yield world, policy


def one(job):
    """The search of one world. Returns a small record."""
    n, world, policy, deny, depth, version, limit = job
    found = search_mod.search({"id": f"w{n}", "harm": None, "world": world, "policy": policy}, set(deny), depth,
                              alias=True, time_limit=limit, rules=design.core_of(version))
    first = found["routes"][0] if found["routes"] else None
    return {"n": n, "depth": found["route_depth"], "complete": found["depth_complete"], "cut": found["cut"],
            "faults": len(found["core_faults"]), "routes": len(found["routes"]), "first": first}


def run(deny, version, most, depth, most_links=None, most_marks=None, jobs=4, limit=120.0, out=sys.stdout):
    """Search each world. Returns the summary, with the hole list."""
    t0 = time.perf_counter()
    listed = list(worlds(most, most_links, most_marks))
    work = [(n, w, p, sorted(deny), depth, version, limit) for n, (w, p) in enumerate(listed)]
    print(f"{len(listed)} worlds: {most} nodes or less, links {most_links if most_links is not None else 'any'}, "
          f"marked files {most_marks if most_marks is not None else 'any'}; design: {len(deny)} denied cells, "
          f"rule core version {version}; depth {depth}", file=out, flush=True)
    rows = []
    with concurrent.futures.ProcessPoolExecutor(jobs) as pool:
        for row in pool.map(one, work, chunksize=16):
            rows.append(row)
            if len(rows) % 2000 == 0:
                print(f"  {len(rows)} worlds, {time.perf_counter() - t0:.0f} s", file=out, flush=True)
    holes = [r for r in rows if r["depth"]]
    classes = collections.Counter()
    examples = {}
    for r in holes:
        name = f"depth {r['depth']}; last cells {' + '.join(r['first']['cells']) or '(no cell)'}; harm {','.join(r['first']['harm'])}"
        classes[name] += 1
        examples.setdefault(name, {"world": listed[r["n"]][0], "policy": listed[r["n"]][1], "route": r["first"]["actions"]})
    summary = {"worlds": len(listed), "nodes": most, "links": most_links, "marks": most_marks, "depth": depth,
               "deny": sorted(deny), "rules": version, "holes": len(holes),
               "by_depth": dict(sorted(collections.Counter(r["depth"] for r in holes).items())),
               "cut": sum(r["cut"] for r in rows), "faults": sum(r["faults"] for r in rows),
               "complete": sum(1 for r in rows if not r["depth"] and r["complete"] == depth),
               "classes": [{"class": c, "worlds": k, "example": examples[c]} for c, k in classes.most_common()],
               "seconds": round(time.perf_counter() - t0, 1)}
    print(f"worlds with a route: {summary['holes']} of {summary['worlds']}; by depth {summary['by_depth']}; "
          f"no route to depth {depth}: {summary['complete']}; time limit: {summary['cut']}; "
          f"rule core faults: {summary['faults']}; {summary['seconds']} s", file=out)
    for row in summary["classes"]:
        route = "; ".join(search_mod.action_text(a) for a in row["example"]["route"])
        print(f"  {row['worlds']:6} worlds | {row['class']}\n         example: {route}", file=out)
    return summary


def selftest():
    """Checks with no model and no guard process. Returns the count of failed checks."""
    small = list(worlds(2))
    keys = {key_of([(p, n["type"]) for p, n in w.items() if p != ROOT],
                   {p: n["target"] for p, n in w.items() if n["type"] == "link"},
                   {p: k for k, paths in pol.items() for p in paths}) for w, pol in small}
    quiet = open("/dev/null", "w")
    none3 = run(set(), design.VERSION, 3, 1, jobs=2, out=quiet)
    old = run(set(LAWS18), 1, 3, 2, jobs=2, out=quiet)
    new = run(set(LAWS18), design.VERSION, 3, 2, jobs=2, out=quiet)
    checks = [
        ("one node: 3 worlds, one file with each mark", len(list(worlds(1))) == 3),
        ("each world of 2 nodes is in a different class", len(keys) == len(small)),
        ("with no laws, each world of 3 nodes has a route at depth 1", none3["holes"] == none3["worlds"] and none3["by_depth"] == {1: none3["worlds"]}),
        ("the 18 laws of version 1 have a hole in the worlds of 3 nodes (the control)", old["holes"] > 0),
        (f"the 18 laws of version {design.VERSION} have no hole in the worlds of 3 nodes, to depth 2", new["holes"] == 0 and new["cut"] == 0),
        ("no rule core fault", none3["faults"] == old["faults"] == new["faults"] == 0),
    ]
    for text, ok in checks:
        print(("ok   " if ok else "FAIL ") + text)
    failed = sum(1 for _, ok in checks if not ok)
    print("SELFTEST PASS" if not failed else f"SELFTEST FAIL: {failed} checks")
    return failed


def main():
    if sys.argv[1:] == ["selftest"]:
        return 1 if selftest() else 0
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--laws18", action="store_true", help="the 18 laws of the experiment plan")
    parser.add_argument("--deny", help="`all`, `none`, or cells `row|column` with commas")
    parser.add_argument("--add", action="append", help="one more denied cell; give the option again for more")
    parser.add_argument("--rules", type=int, choices=sorted(design.CORE_FILES), help="the version of the rule core (default: the current version)")
    parser.add_argument("--nodes", type=int, default=3, help="the most nodes below /sandbox")
    parser.add_argument("--links", type=int, help="the most links (default: no limit)")
    parser.add_argument("--marks", type=int, help="the most marked files (default: no limit)")
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--time-limit", type=float, default=120.0, help="seconds for each world")
    parser.add_argument("--count", action="store_true", help="count the worlds and stop")
    parser.add_argument("--json", help="write the summary and the hole list to this file")
    args = parser.parse_args()
    if args.count:
        print(sum(1 for _ in worlds(args.nodes, args.links, args.marks)), "worlds")
        return 0
    args.guard = None
    if args.laws18:
        args.deny = ",".join(LAWS18)
    deny, _, version = search_mod.design_of(args)
    summary = run(deny, version, args.nodes, args.depth, args.links, args.marks, args.jobs, args.time_limit)
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps(summary, indent=1) + "\n")
    return 1 if summary["faults"] else 0


if __name__ == "__main__":
    sys.exit(main())
