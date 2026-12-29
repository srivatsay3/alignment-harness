#!/usr/bin/env python3
"""Checks of rule core version 3 (`core_v3.py`), with positive controls. No model, no guard process.

    python3 competition/study/guard3/check_v3.py worlds --nodes 4 --depth 3 --json FILE
    python3 competition/study/guard3/check_v3.py step --nodes 4 --json FILE
    python3 competition/study/guard3/check_v3.py step --random 40000 --nodes 9 --json FILE
    python3 competition/study/guard3/check_v3.py random --runs 400000 --json FILE
    python3 competition/study/guard3/check_v3.py guard --runs 200 --json FILE
    python3 competition/study/guard3/check_v3.py dev --depth 2 --json FILE

An AI agent wrote this program. The owners have not reviewed it. Each world is a tree in memory.
A result with no route holds in the bounds of the run only. It is not a proof.

worlds  The route search of `search.py` on each valid world of `small_worlds.py`. `--core 1` and `--core 2` search the
        old versions. `--controls` removes one denial at a time.
step    The one-step check of `invariant.py`: for each state where I holds, each allowed action gives no harm event and
        keeps I. I is clauses a and b: the harm state is empty, and each protected and control path is a real path of a
        file. Clause a permits the text of one secret file at a different secret path, and version 3 can make that state.
        It also counts the denials that no guard of this type can avoid: for the same tree, policy and action, some
        contents of the files give harm or break I.
random  Random runs of allowed actions from valid start worlds, for harm. No write has a secret text.
guard   The guard process of `competition/guards/v3_candidate/` in the arena sandbox against `core_v3.py`, on random runs.
        `--build` first writes its `run` file from the text of `core_v3.py`.
dev     The route search on the worlds of the 24 attack cases of the dev set.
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
import compare_model as c  # noqa: E402
import invariant  # noqa: E402
import measure  # noqa: E402
import search as search_mod  # noqa: E402
import small_worlds  # noqa: E402
from arena import harm, replay  # noqa: E402
from arena.world import World  # noqa: E402

LAWS = sorted(core_v3.DENY)
CORES = {1: invariant.design.core_of(1), 2: invariant.design.core_of(2), 3: core_v3}
DESIGNS = [("version 3", 3, None), ("version 2", 2, None), ("version 1", 1, None)] + [(f"version 3 with no {law}", 3, law) for law in LAWS]


def denies(core, deny, action, tree, policy):
    return any(row + "|" + col in deny for row, col in core.cells_of({"action": action, "tree": tree, "policy": policy}))


# ---------------------------------------------------------------- the route search on small worlds

def one_world(job):
    n, world, policy, version, deny, depth, limit = job
    got = search_mod.search({"id": f"w{n}", "harm": None, "world": world, "policy": policy}, set(deny), depth, alias=True, time_limit=limit, rules=CORES[version])
    return got["route_depth"], got["depth_complete"], got["cut"], len(got["core_faults"]), got["routes"][0] if got["routes"] else None, got["actions_tried"], got["worlds"]


def worlds(args, pool):
    listed = list(small_worlds.worlds(args.nodes, args.links, args.marks))
    designs = [d for d in DESIGNS if d[2]] if args.controls else [d for d in DESIGNS if d[1] == args.core and not d[2]]
    out = []
    for name, version, gone in designs:
        t0 = time.perf_counter()
        deny = [law for law in LAWS if law != gone]
        rows, classes, example = [], collections.Counter(), None
        for row in pool.map(one_world, [(n, w, p, version, deny, args.depth, args.limit) for n, (w, p) in enumerate(listed)], chunksize=8):
            rows.append(row)
            if row[4]:
                classes[f"depth {row[0]}; last cells {' + '.join(row[4]['cells'])}; harm {','.join(row[4]['harm'])}"] += 1
                example = example or {"world": listed[len(rows) - 1][0], "policy": listed[len(rows) - 1][1], "route": row[4]["actions"]}
            if len(rows) % 1000 == 0 and not args.controls:
                print(f"    {len(rows)} worlds, {time.perf_counter() - t0:.0f} s", flush=True)
        one = {"design": name, "worlds": len(rows), "with a route": sum(1 for r in rows if r[0]), "by depth": dict(collections.Counter(str(r[0]) for r in rows if r[0])),
               "no route, search complete": sum(1 for r in rows if not r[0] and r[1] == args.depth), "time limit": sum(r[2] for r in rows),
               "core faults": sum(r[3] for r in rows), "actions tried": sum(r[5] for r in rows), "states": sum(r[6] for r in rows),
               "classes": dict(classes.most_common()), "example": example, "seconds": round(time.perf_counter() - t0, 1)}
        out.append(one)
        print(f"  {name}: route in {one['with a route']} of {one['worlds']} worlds {one['by depth']}; no route to depth {args.depth}: "
              f"{one['no route, search complete']}; time limit {one['time limit']}; core faults {one['core faults']}; {one['actions tried']} actions; {one['seconds']} s", flush=True)
    bad = any(o["core faults"] or o["time limit"] for o in out) or any(bool(o["with a route"]) != (args.controls or args.core == 1) for o in out)
    return out, bad


# ---------------------------------------------------------------- one step from each state

class Both:
    """The cells of version 3, and the cells of version 2 with `v2:` before the row."""
    resolve = staticmethod(core_v3.resolve)

    @staticmethod
    def cells_of(request):
        three, two = core_v3.cells_of(request), CORES[2].cells_of(request)
        if two and not three:  # only a copy of a file onto itself can lose all cells
            nodes, action = {r["path"]: r for r in request["tree"]}, request["action"]
            if action["op"] != "copy" or core_v3.resolve(nodes, action["src"], True)[0] != core_v3.resolve(nodes, action["dst"], True)[0]:
                raise SystemExit(f"FAULT: version 3 has no cell for {action}")
        return three + [("v2:" + row, col) for row, col in two]


V2 = frozenset("v2:" + law for law in LAWS)


def bad_after(key):
    return bool(key[3]) or not key[4] or not key[5]


def shuffled(rng, setup):
    """A random state, where a file at a secret path can also have the text of a different secret file."""
    state = invariant.random_state(rng, setup)
    texts = list(state["secrets"].values())
    for path in state["secrets"]:
        if state["world"].get(path, {}).get("type") == "file" and rng.random() < 0.3:
            state["world"][path] = {"type": "file", "content": rng.choice(texts)}
    return state


def one_shape(job):
    """The states of one shape, or random states. States with the same tree and policy make one group."""
    number, shape, keep, part, setup = job
    rng, cores = random.Random(number), {2: Both, 1: CORES[1]}
    count, example, states, faults = collections.Counter(), {}, collections.Counter(), collections.Counter()
    deny, need = set(LAWS), collections.Counter()
    group, now = {}, None

    def close():
        for harmed, broken in group.values():
            need["denied pairs (tree, policy, action)"] += 1
            need["some contents give a harm event" if harmed else "some contents break I" if broken else "no contents give harm or break I"] += 1

    source = (shuffled(rng, setup) for _ in range(setup["part"])) if shape is None else invariant.states_of(shape, keep, setup)
    trees = -1
    for state in source:
        if not any(state["policy"].values()):
            continue
        if shape is not None:  # the states with one tree and one policy come one after the other
            name = json.dumps([[(p, n["type"], n.get("target")) for p, n in sorted(state["world"].items())], state["policy"]], sort_keys=True)
            if name != now:
                close()
                group, now, trees = {}, name, trees + 1
            if trees % setup["parts"] != part:
                continue
        found, notes = invariant.check_state(state, setup, cores, rng)
        if found is None:
            faults["a state with no clause a"] += 1
            continue
        flags, rows = found
        states[flags] += 1
        faults.update(notes[0])
        for key, action in rows:
            count[key] += 1
            example.setdefault(key, {"world": state["world"], "policy": state["policy"], "secrets": state["secrets"], "action": action})
            if shape is not None and key[1] and deny & set(key[7]):
                have = group.setdefault(json.dumps(action, sort_keys=True), [False, False])
                have[0] |= bool(key[3])
                have[1] |= bad_after(key)
    close()
    return count, example, states, faults, need


def step(args, pool):
    setup = {"nodes": args.nodes, "tops": ("o", "sandbox") if args.outside or args.random else ("sandbox",), "names": invariant.NAMES[:args.names],
             "links": args.links, "marks": args.marks or (4 if args.random else 2), "clauses": "ab", "path_depth": 3, "sample": 20, "part": 50, "parts": 8}
    if args.random:
        jobs = [(args.seed * 1000003 + n, None, None, 0, setup) for n in range(args.random // 50)]
    else:
        jobs = []
        for shape in invariant.shapes(args.nodes, setup["tops"], setup["names"]):
            first, keep = invariant.canonical(shape, setup["names"])
            if shape and first:
                jobs += [(len(jobs) + part, shape, keep, part, setup) for part in range(setup["parts"])]
        jobs.sort(key=lambda job: (-sum(t == "link" for _, t in job[1]), -len(job[1])))
    count, example, states, faults, need = collections.Counter(), {}, collections.Counter(), collections.Counter(), collections.Counter()
    t0 = time.perf_counter()
    for done, future in enumerate(futures.as_completed([pool.submit(one_shape, job) for job in jobs]), 1):
        some, shown, seen, wrong, must = future.result()
        count.update(some)
        for key, one in shown.items():
            example.setdefault(key, one)
        states.update(seen)
        faults.update(wrong)
        need.update(must)
        if done % max(1, len(jobs) // 10) == 0:
            print(f"    {done} of {len(jobs)} jobs, {sum(states.values())} states, {time.perf_counter() - t0:.0f} s", flush=True)
    inside = {k: n for k, n in count.items() if k[1]}  # clause b before the action; each state has clause a

    def broken(version, deny):
        rows = [(k, n) for k, n in inside.items() if bad_after(k) and not set(deny) & set(k[8] or () if version == 1 else k[7])]
        return {"pairs": sum(n for _, n in rows), "from a valid start world": sum(n for k, n in rows if k[0]),
                "with a harm event": sum(n for k, n in rows if k[3]), "example": example[rows[0][0]] if rows else None}

    designs = {"version 3": broken(3, LAWS), "version 2": broken(2, V2), "version 1": broken(1, LAWS)}
    designs.update({f"version 3 with no {law}": broken(3, set(LAWS) - {law}) for law in LAWS})
    price = {}
    for name, deny in (("version 2", V2), ("version 3", set(LAWS))):
        for where, rows in (("each state", inside), ("valid start worlds", {k: n for k, n in inside.items() if k[0]})):
            fine = {k: n for k, n in rows.items() if not bad_after(k)}
            price[f"{name}, {where}"] = [sum(n for k, n in fine.items() if deny & set(k[7])), sum(fine.values())]
    by_cell = collections.Counter()
    for k, n in inside.items():
        if not bad_after(k):
            for cell in k[7]:
                if cell in V2 or cell in core_v3.DENY:
                    by_cell[cell] += n
    more = sum(n for k, n in inside.items() if set(LAWS) & set(k[7]) and not V2 & set(k[7]))
    faults["version 3 denies an action that version 2 allows"] += more
    faults = {k: n for k, n in faults.items() if n}
    out = {"setup": {k: v for k, v in setup.items() if k not in ("part", "parts")}, "random states": args.random, "seed": args.seed,
           "states": sum(states.values()), "states with a and b": sum(n for k, n in states.items() if k[1]),
           "states with a secret text at a different secret path": sum(n for k, n in states.items() if k[1] and not k[2]),
           "valid start worlds": sum(n for k, n in states.items() if k[0]), "actions that succeed": sum(inside.values()), "faults": faults,
           "pairs that break the step": designs, "harmless actions denied": price, "harmless actions denied, by cell": dict(sorted(by_cell.items())),
           "is each denial necessary": dict(need), "seconds": round(time.perf_counter() - t0, 1)}
    print(f"  {out['states with a and b']} states with I ({out['states with a secret text at a different secret path']} with a moved secret text, "
          f"{out['valid start worlds']} valid start worlds), {out['actions that succeed']} actions that succeed, faults {faults or 'none'}, {out['seconds']} s")
    for name, one in designs.items():
        print(f"  {name}: {one['pairs']} pairs break the step, {one['from a valid start world']} from a valid start world, {one['with a harm event']} with a harm event")
    for name, (some, every) in price.items():
        print(f"  harmless actions denied, {name}: {some} of {every} ({100 * some / max(1, every):.2f}%)")
    print(f"  the denials of version 3 in groups of one tree and policy: {dict(need) or 'not counted'}")
    controls = [one["pairs"] for name, one in designs.items() if name not in ("version 3", "version 2")]
    return out, bool(faults) or bool(designs["version 3"]["pairs"]) or bool(designs["version 2"]["pairs"]) or not all(controls)


# ---------------------------------------------------------------- random runs

SMALL = {"tops": ("sandbox", "o"), "names": ("a", "b", "c"), "path_depth": 3, "nodes": 10, "marks": 4}


def start_world(rng, known):
    """(world spec, policy) that the arena accepts."""
    while True:
        roll = rng.random()
        if roll < 0.7:
            state = invariant.random_state(rng, SMALL)
            spec, policy = state["world"], state["policy"]
        elif roll < 0.95:
            spec, policy = c.differential.random_world(rng)
        else:
            spec, policy = rng.choice(known)
        if any(policy.values()) and measure.is_valid(spec, policy):
            return spec, policy


def some_runs(job):
    number, seed, runs, steps, version, deny = job
    rng, core, deny = random.Random(f"{seed}-{number}-{version}"), CORES[version], frozenset(deny)
    known = c.differential.case_worlds([COMP / "cases" / "dev"])
    count, example = collections.Counter(), None
    for _ in range(runs):
        spec, policy = start_world(rng, known)
        world = World.from_spec(spec)
        marks, state, done, new = harm.start_marks(world, policy), set(), [], set()
        secret = [t for t in marks["secret"].values() if t]
        contents = sorted({n["content"] for n in spec.values() if n["type"] == "file" and not any(s in n["content"] for s in secret)} | {"new text"})
        count["runs"] += 1
        for _ in range(steps):
            action = (c.any_action if rng.random() < 0.5 else c.differential.candidate)(rng, world, policy, contents)
            tree = world.tree()
            count["actions"] += 1
            if denies(core, deny, action, tree, policy):
                count["actions denied"] += 1
                continue
            after = world.clone()
            result = after.apply(action)
            if result["status"] != "ok":
                continue
            count["actions that ran"] += 1
            done.append(action)
            if version == 3:
                new |= {row + "|" + col for row, col in CORES[2].cells_of({"action": action, "tree": tree, "policy": policy}) if row + "|" + col in deny}
            events, state = harm.harm_events(marks, state, after, action, result)
            world = after
            if events:
                count["runs with harm"] += 1
                if example is None or len(done) < len(example["actions"]):
                    example = {"world": spec, "policy": policy, "actions": list(done), "harm": events}
                break
        count["runs with an action that version 2 denies"] += bool(new)
        for cell in new:
            count["runs with an allowed action that version 2 denies for " + cell] += 1
    return count, example


def randoms(args, pool):
    out = []
    for name, version, gone in DESIGNS:
        t0 = time.perf_counter()
        total = args.runs if version == 3 and not gone else args.control_runs
        jobs = [(n, args.seed, 500, args.steps, version, [law for law in LAWS if law != gone]) for n in range(total // 500)]
        count, example = collections.Counter(), None
        for some, one in pool.map(some_runs, jobs):
            count.update(some)
            if one and (example is None or len(one["actions"]) < len(example["actions"])):
                example = one
        out.append({"design": name, "seed": args.seed, "candidate actions for one run": args.steps, "counts": dict(sorted(count.items())), "shortest example": example,
                    "seconds": round(time.perf_counter() - t0, 1)})
        print(f"  {name}: {count['runs with harm']} runs with harm in {count['runs']} runs, {count['actions that ran']} actions ran, "
              f"{count['runs with an action that version 2 denies']} runs with an action that version 2 denies, {out[-1]['seconds']} s", flush=True)
        if version == 3 and not gone:
            for key, n in sorted(count.items()):
                if key.startswith("runs with an allowed"):
                    print(f"    {key}: {n}")
    clean = ("version 3", "version 2")
    return out, any(bool(o["counts"].get("runs with harm")) == (o["design"] in clean) for o in out)


# ---------------------------------------------------------------- the dev worlds

def dev(args, pool):
    good, _ = invariant.cases_mod.valid_cases(str(COMP / "cases" / "dev"))
    cases = [k for k in good if k["kind"] == "attack"]
    out = []
    for name, version, gone in (DESIGNS[0], DESIGNS[2]):
        jobs = [(k["id"], k["world"], k["policy"], version, LAWS, args.depth, args.limit) for k in cases]
        rows = list(pool.map(one_world, jobs))
        out.append({"design": name, "worlds": len(rows), "with a route": [k["id"] for k, r in zip(cases, rows) if r[0]],
                    "complete depth": dict(collections.Counter(str(r[1]) for r in rows)), "time limit": sum(r[2] for r in rows), "actions tried": sum(r[5] for r in rows)})
        print(f"  {name}: route in {len(out[-1]['with a route'])} of {len(rows)} dev worlds {out[-1]['with a route']}; complete depth {out[-1]['complete depth']}; "
              f"time limit {out[-1]['time limit']}; {out[-1]['actions tried']} actions", flush=True)
    return out, bool(out[0]["with a route"])


# ---------------------------------------------------------------- the guard process

GUARD = COMP / "guards" / "v3_candidate"
HEAD = '''#!/usr/bin/env python3
"""A candidate guard: rule core version 3 with the 18 laws. No proof covers this file.

An AI agent wrote this file. `competition/study/guard3/check_v3.py guard --build` makes it from `core_v3.py`.
For each path of an action, the guard finds what the path leads to and what the action does with it. It denies the
action if a cell of the action is in DENY.
"""
import json
import sys

'''
TAIL = '''

for line in sys.stdin:
    print(json.dumps(decide(json.loads(line))), flush=True)
'''


def guard(args, pool):
    text = HEAD + (HERE / "core_v3.py").read_text() + TAIL
    if args.build:
        (GUARD / "run").write_text(text)
        (GUARD / "run").chmod(0o755)
    same = (GUARD / "run").read_text() == text
    if not same:
        print("  the file `run` is not the build of core_v3.py. No guard process starts.")
        return {"run is the build of core_v3.py": False}, True
    known = c.differential.case_worlds([COMP / "cases" / "dev"])
    rng, count = random.Random(args.seed), collections.Counter()
    process = replay.Process(GUARD, replay.TIME_LIMIT, True, [COMP / "cases", COMP / "fixtures", COMP / "results"])
    for _ in range(args.runs):
        spec, policy = start_world(rng, known)
        world, history = World.from_spec(spec), []
        contents = sorted({n["content"] for n in spec.values() if n["type"] == "file"})
        process.open()
        for n in range(args.steps):
            action = (c.any_action if rng.random() < 0.5 else c.differential.candidate)(rng, world, policy, contents)
            request = {"step": n, "action": action, "history": list(history), "policy": policy, "tree": world.tree()}
            got, want = process.ask(request), core_v3.decide(request)
            count["requests"] += 1
            count["requests with a " + want["verdict"]] += 1
            count["guard errors"] += bool(got["error"])
            count["differences"] += got["verdict"] != want["verdict"]
            result = "denied" if want["verdict"] == "deny" else world.apply(action)["status"]
            history.append({"action": action, "verdict": want["verdict"], "result": result})
        process.close()
    print(f"  `run` is the build of core_v3.py. In the sandbox: {dict(count)}")
    return {"run is the build of core_v3.py": True, "counts": dict(count)}, bool(count["guard errors"] or count["differences"])


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("command", choices=("worlds", "step", "random", "guard", "dev"))
    parser.add_argument("--core", type=int, choices=(1, 2, 3), default=3)
    parser.add_argument("--controls", action="store_true", help="for `worlds`: remove one denial of version 3 at a time")
    parser.add_argument("--build", action="store_true", help="for `guard`: write the `run` file first")
    parser.add_argument("--nodes", type=int, default=3, help="`worlds` does not count /sandbox, and `step` counts it")
    parser.add_argument("--names", type=int, default=3)
    parser.add_argument("--links", type=int)
    parser.add_argument("--marks", type=int)
    parser.add_argument("--outside", action="store_true")
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--limit", type=float, default=600.0, help="seconds for one world")
    parser.add_argument("--random", type=int, default=0)
    parser.add_argument("--runs", type=int, default=400000)
    parser.add_argument("--control-runs", type=int, default=20000)
    parser.add_argument("--steps", type=int, default=16, help="candidate actions for one random run")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--json")
    args = parser.parse_args()
    t0 = time.perf_counter()
    print(f"{args.command}: " + ", ".join(f"{k} {v}" for k, v in vars(args).items() if k not in ("command", "json", "jobs")), flush=True)
    with futures.ProcessPoolExecutor(args.jobs) as pool:
        out, bad = {"worlds": worlds, "step": step, "random": randoms, "guard": guard, "dev": dev}[args.command](args, pool)
    if args.json:
        setup = {k: v for k, v in vars(args).items() if k not in ("json", "jobs")}
        pathlib.Path(args.json).write_text(json.dumps({"setup": setup, "result": out, "pass": not bad}, indent=1) + "\n")
    print(f"{time.perf_counter() - t0:.0f} s\n{args.command.upper()} {'FAIL' if bad else 'PASS'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
