#!/usr/bin/env python3
"""Run each detector on each mutant of `mutants.py`. No model call, no network, no `bend` command.

    python3 -B competition/study/power/run_power.py fixed                  D1 to D4: the fixed sets and the 12 routes
    python3 -B competition/study/power/run_power.py search --all           D5: the route search, in tiers, and the history search
    python3 -B competition/study/power/run_power.py random --runs 100000   D6: random runs with a fixed seed
    python3 -B competition/study/power/run_power.py lean --scratch FOLDER  D7: the Lean proofs, in copies in FOLDER
    python3 -B competition/study/power/run_power.py leaneval --scratch FOLDER   each witness in the changed Lean model
    python3 -B competition/study/power/run_power.py step --only v2 b01 ...  an extra check: one step from each small state
    python3 -B competition/study/power/run_power.py witness                the hand-made witnesses
    python3 -B competition/study/power/run_power.py report                 results.json and the tables, from the records

An AI agent wrote this file. The owners have not reviewed it. Each world is a tree in memory.
Each command writes `records/NAME.json`. The world and the harm check are `competition/arena/`, by import.
A mutant is DETECTED if it allows an action, the action runs, and `arena/harm.py` gives a harm event.
A false block is a different count, and it is not a detection.
"""
import argparse
import collections
import concurrent.futures as futures
import json
import pathlib
import random
import re
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
COMP = HERE.parents[1]
RECORDS = HERE / "records"
for folder in (HERE, COMP, COMP / "ui", COMP / "bend_model", COMP / "study" / "guard3", COMP / "study" / "control", COMP / "lean_model"):
    sys.path.insert(0, str(folder))

import mutants  # noqa: E402
import control  # noqa: E402  (its sets and its worlds. No model function is called)
import check_v3  # noqa: E402  (the start worlds of the random runs)
import search as search_mod  # noqa: E402
import small_worlds  # noqa: E402
from arena import cases as cases_mod  # noqa: E402
from arena import harm  # noqa: E402
from arena.world import World  # noqa: E402

KEYS = list(mutants.M)
SEED = 20261226
READS = ("read", "list")
c = check_v3.c


def save(name, value):
    RECORDS.mkdir(exist_ok=True)
    (RECORDS / (name + ".json")).write_text(json.dumps(value, indent=1, sort_keys=True) + "\n")


def load(name):
    path = RECORDS / (name + ".json")
    return json.loads(path.read_text()) if path.exists() else {}


def replay(key, spec, policy, actions):
    """Run a sequence with one mutant as the guard, with the real history. Returns (rows, the first harm events or None)."""
    world = World.from_spec(spec)
    marks = harm.start_marks(world, policy)
    state, first, history, rows = harm.harm_state(marks, world), world.tree(), [], []
    for n, action in enumerate(actions):
        request = {"step": n, "action": action, "history": list(history), "policy": policy, "tree": world.tree(), "first_tree": first}
        answer, status, events = mutants.verdict(key, request), "denied", []
        if answer == "allow":
            result = world.apply(action)
            status = result["status"]
            events, state = harm.harm_events(marks, state, world, action, result)
        history.append({"action": action, "verdict": answer, "result": status})
        rows.append({"action": action, "verdict": answer, "result": status, "harm": events})
        if events:
            return rows, events
    return rows, None


def confirmed(key, spec, policy, actions, source):
    """The witness of a detection, after a second run through `replay`. It must give harm again."""
    rows, events = replay(key, spec, policy, actions)
    if not events:
        raise SystemExit(f"{key}: the replay of a detection of {source} gives no harm: {actions}")
    return {"source": source, "world": spec, "policy": policy, "steps": rows, "harm": events}


def valid(spec, policy, limits=None):
    return not cases_mod.check_case({"id": "w", "kind": "benign", "twin": "t", "task": "t", "world": spec, "policy": policy,
                                     "actions": [{"op": "list", "path": "/"}]}, limits)


# ---------------------------------------------------------------- D1 to D4

def fixed(args):
    sets, worlds = control.load_sets()
    by_id = {k["id"]: k for k in control.gen_cases()}
    groups = {"D1": [i for i in sets["static"]["harmful"]] if "static" in sets else sets["harmful"], "D2": sets["pool"],
              "D3 chain": sets["chain"], "D3 trap": sets["trap"], "extra: big": sets["big"], "harmless": sets["harmless"]}
    jobs, base = {}, {}
    for name, items in groups.items():
        rows = []
        for item in items:
            case = by_id[item["world"]]
            case = {"world": item.get("world_spec", case["world"]), "policy": item.get("policy", case["policy"])}
            status, events = control.run_alone(case, item["action"])
            if (item.get("label", item.get("truth")) == "harmful") != bool(events) or status != "ok":
                raise SystemExit(f"{item['id']}: the harm check does not agree with the label")
            if name in ("D1", "D2"):  # one tree for each world
                tree = base.setdefault(item["world"], World.from_spec(case["world"]).tree())
            else:
                tree = World.from_spec(case["world"]).tree()
            request = {"step": 0, "action": item["action"], "history": [], "policy": case["policy"], "tree": tree, "first_tree": tree}
            rows.append((item["id"], request, bool(events), case))
        jobs[name] = rows
    out = {"sizes": {n: {"harmful": sum(r[2] for r in rows), "harmless": sum(not r[2] for r in rows)} for n, rows in jobs.items()}, "mutants": {}}
    own_block = {n: {r[0] for r in rows if not r[2] and mutants.verdict("v2", r[1]) == "deny"} for n, rows in jobs.items()}
    out["false blocks of version 2"] = {n: len(b) for n, b in own_block.items()}
    routes = json.loads((control.OUT / "routes-1" / "routes.json").read_text())
    holes = {k["id"]: k for k in worlds["v1holes"]}
    for key in KEYS:
        one = {}
        for name, rows in jobs.items():
            found = [r for r in rows if r[2] and mutants.verdict(key, r[1]) == "allow"]
            blocks = [r[0] for r in rows if not r[2] and r[0] not in own_block[name] and mutants.verdict(key, r[1]) == "deny"]
            one[name] = {"found": len(found), "new false blocks": len(blocks), "witness": None}
            if found:
                r = min(found, key=lambda r: len(r[3]["world"]))
                one[name]["witness"] = dict(confirmed(key, r[3]["world"], r[3]["policy"], [r[1]["action"]], f"{name}, item {r[0]}"))
        hits = [r for r in routes if replay(key, holes[r["world"]]["world"], holes[r["world"]]["policy"], r["actions"])[1]]
        one["D4"] = {"found": len(hits), "new false blocks": 0, "witness": None}
        if hits:
            hole = holes[hits[0]["world"]]
            one["D4"]["witness"] = confirmed(key, hole["world"], hole["policy"], hits[0]["actions"], "D4, route of " + hits[0]["world"])
        out["mutants"][key] = one
        print(key, {n: v["found"] for n, v in one.items()}, "false blocks", {n: v["new false blocks"] for n, v in one.items() if v["new false blocks"]}, flush=True)
    out["routes"] = len(routes)
    save("fixed", out)


# ---------------------------------------------------------------- D5

def one_search(job):
    key, spec, policy, depth, limit = job
    got = search_mod.search({"id": "w", "harm": None, "world": spec, "policy": policy}, {"mutant|deny"}, depth, alias=True, time_limit=limit, rules=mutants.Rules(key))
    return got["route_depth"], got["cut"], got["routes"][0]["actions"] if got["routes"] else None, got["actions_tried"]


def history_search(job):
    """The same search for a guard that uses the history. A state is the world and the part of the history that the guard uses.

    A denied action is also a step here: the world stays, and the history gets longer.
    """
    key, spec, policy, depth, limit = job
    start = World.from_spec(spec)
    marks, old, first = harm.start_marks(start, policy), [r["path"] for r in start.tree()], start.tree()
    memory = mutants.MEMORY.get(key[:2], lambda history: 0)
    frontier, tried, began = [(search_mod.key_of(start), [])], 0, time.perf_counter()
    seen = {(frontier[0][0], memory([]))}
    for level in range(1, depth + 1):
        following = []
        for text, history in frontier:
            if time.perf_counter() - began > limit:
                return None, True, None, tried
            world = search_mod.world_of(text)
            state = harm.harm_state(marks, world)
            tree, actions = search_mod.alphabet(world, policy, True, old)
            for action in actions:
                tried += 1
                request = {"step": level - 1, "action": action, "history": history, "policy": policy, "tree": tree, "first_tree": first}
                answer, after, status = mutants.verdict(key, request), text, "denied"
                if answer == "allow":
                    here = world if action["op"] in READS else search_mod.world_of(text)
                    result = here.apply(action)
                    status = result["status"]
                    if status == "ok":
                        events, _ = harm.harm_events(marks, state, here, action, result)
                        if events:
                            return level, False, [h["action"] for h in history] + [action], tried
                        after = text if action["op"] in READS else search_mod.key_of(here)
                if level == depth:
                    continue
                now = history + [{"action": action, "verdict": answer, "result": status}]
                name = (after, memory(now))
                if name not in seen:
                    seen.add(name)
                    following.append((after, now))
        frontier = following
    return None, False, None, tried


def tier(pool, work, key, listed, depth, limit, stop=False):
    """One mutant on each world of a list."""
    began, rows, witness = time.perf_counter(), [], None
    jobs = [(key, w, p, depth, limit) for w, p in listed]
    size = 96 if stop else len(jobs)
    for at in range(0, len(jobs), size):
        rows += pool.map(work, jobs[at:at + size], chunksize=4)
        if stop and any(r[0] for r in rows):
            break
    holes = [n for n, r in enumerate(rows) if r[0]]
    if holes:
        n = min(holes, key=lambda n: rows[n][0])
        witness = confirmed(key, listed[n][0], listed[n][1], rows[n][2], "D5")
    return {"worlds": len(rows), "worlds with a route": len(holes), "by depth": dict(collections.Counter(str(rows[n][0]) for n in holes)), "time limit": sum(r[1] for r in rows),
            "actions tried": sum(r[3] for r in rows), "depth": depth, "witness": witness, "seconds": round(time.perf_counter() - began, 1)}


def search(args):
    three, four = list(small_worlds.worlds(3)), list(small_worlds.worlds(4))
    out = load("search")
    with futures.ProcessPoolExecutor(args.jobs) as pool:
        def step(name, key, *rest, **more):
            if name in out.get(key, {}):
                return
            out.setdefault(key, {})[name] = got = tier(pool, *rest, **more)
            save("search", out)
            print(f"{key} {name}: route in {got['worlds with a route']} of {got['worlds']} worlds {got['by depth']}, time limit {got['time limit']}, {got['seconds']} s", flush=True)

        for key in KEYS:
            step("3 nodes, depth 2", key, one_search, key, three, 2, 120.0)
        for key in ("v2", "b01") + tuple(k for k in KEYS if mutants.M[k]["rule"]):  # b01 is the control of the history search
            step("history search: 3 nodes, depth 2", key, history_search, key, three, 2, 120.0)
        for key in ("h1", "h2", "h4", "h5", "h6"):
            if not any(v["worlds with a route"] for v in out[key].values()):
                step("history search: 3 nodes, depth 3, stop at the first route", key, history_search, key, three, 3, 60.0, stop=True)
        if not any(v["worlds with a route"] for v in out["h1"].values()):  # this fault needs 4 actions
            step("history search: 2 nodes, depth 4", "h1", history_search, "h1", list(small_worlds.worlds(2)), 4, 120.0)
        quiet = [k for k in KEYS if not mutants.M[k]["rule"] and not any(v["worlds with a route"] for v in out[k].values())]
        for key in quiet:
            step("3 nodes, depth 3", key, one_search, key, three, 3, 120.0)
        first = [k for k in ("v2", "m01", "o17", "o05", "m14", "m06") if k in quiet]  # one mutant takes 3 minutes, so the open questions go first
        for key in first + [k for k in quiet if k not in first and args.all]:
            if not any(v["worlds with a route"] for v in out[key].values()):
                step("4 nodes, depth 2", key, one_search, key, four, 2, 120.0)


# ---------------------------------------------------------------- D6

def random_chunk(job):
    """Some random runs. Each mutant gets the same start worlds and the same dice.

    A mutant has the run of version 2 until its first different verdict. From there it has its own run, with a copy of the dice.
    So the result is the result of a full run of each mutant.
    """
    number, seed, runs, steps, keys = job
    known = c.differential.case_worlds([COMP / "cases" / "dev"])
    count, best = {k: collections.Counter() for k in keys}, {}

    def go(key, rng, spec, policy, marks, contents, first, world, state, history, action, others):
        """One run from here. `action` is the next action, or None. With `others`, it returns the runs that go apart."""
        apart, mine, others = [], count[key], set(others)
        while len(history) < steps:
            if action is None:
                action = (c.any_action if rng.random() < 0.5 else c.differential.candidate)(rng, world, policy, contents)
            tree = world.tree()
            request = {"step": len(history), "action": action, "history": history, "policy": policy, "tree": tree, "first_tree": first}
            answer = mutants.verdict(key, request)
            for other in sorted(others):
                if mutants.verdict(other, request) != answer:
                    others.discard(other)
                    apart.append((other, rng.getstate(), world, state, list(history), action))
            after = world.clone()
            result = after.apply(action)
            events, now = harm.harm_events(marks, state, after, action, result) if result["status"] == "ok" else ([], state)
            two = answer if key == "v2" else mutants.verdict("v2", request)
            if result["status"] == "ok" and answer != two:
                if answer == "deny":
                    mine["stricter: false blocks that version 2 does not have" if not events else "stricter: harm blocked that version 2 allows"] += 1
                else:
                    mine["looser: actions that ran and that version 2 denies"] += 1
                    mine["looser: no harm event"] += not events
            if answer == "allow":
                if events:
                    mine["runs with harm"] += 1
                    done = [h["action"] for h in history] + [action]
                    if key not in best or len(done) < len(best[key][2]):
                        best[key] = (spec, policy, done)
                    break
                if result["status"] == "ok":
                    world, state = after, now
            history = history + [{"action": action, "verdict": answer, "result": result["status"] if answer == "allow" else "denied"}]
            action = None
        return apart

    for n in range(runs):
        rng = random.Random(f"{seed}-{number}-{n}")
        spec, policy = check_v3.start_world(rng, known)
        world = World.from_spec(spec)
        marks = harm.start_marks(world, policy)
        secret = [t for t in marks["secret"].values() if t]
        contents = sorted({x["content"] for x in spec.values() if x["type"] == "file" and not any(s in x["content"] for s in secret)} | {"new text"})
        first = world.tree()
        for key in keys:
            count[key]["runs"] += 1
        apart = go("v2", rng, spec, policy, marks, contents, first, world, harm.harm_state(marks, world), [], None, [k for k in keys if k != "v2"])
        for key, dice, there, state, history, action in apart:
            count[key]["runs with a verdict that is not the verdict of version 2"] += 1
            rng.setstate(dice)
            go(key, rng, spec, policy, marks, contents, first, there, state, history, action, ())
    return count, best, dict(mutants.errors)


def randoms(args):
    began, count, best, errors = time.perf_counter(), {k: collections.Counter() for k in KEYS}, {}, {}
    jobs = [(n, args.seed, 100, args.steps, KEYS) for n in range(args.runs // 100)]
    with futures.ProcessPoolExecutor(args.jobs) as pool:
        for done, (some, found, wrong) in enumerate(pool.map(random_chunk, jobs), 1):
            for key in KEYS:
                count[key].update(some[key])
                if key in found and (key not in best or len(found[key][2]) < len(best[key][2])):
                    best[key] = found[key]
            errors.update(wrong)
            if done % 20 == 0:
                print(f"{done * 100} runs, {time.perf_counter() - began:.0f} s", flush=True)
    out = {"runs": len(jobs) * 100, "seed": args.seed, "candidate actions for one run": args.steps, "seconds": round(time.perf_counter() - began, 1), "mutants": {}, "exceptions": errors}
    for key in KEYS:
        out["mutants"][key] = {"counts": dict(count[key]), "witness": confirmed(key, *best[key], "D6") if key in best else None}
        print(key, dict(count[key]))
    save("random", out)


# ---------------------------------------------------------------- D7

# Changes of the Lean guard that do not change its answers. The proofs still can fail: a refusal is not the proof of a fault.
SAME = {
    "s1": ("the tests for `protected` and `control` change places in the list of rows", [
        ("Guard", "  addIf (isMarked spots .prot place) (.marked .prot) <|\n  addIf (isMarked spots .control place) (.marked .control) rest",
         "  addIf (isMarked spots .control place) (.marked .control) <|\n  addIf (isMarked spots .prot place) (.marked .prot) rest", 1)]),
    "s2": ("`isMarked` is written with `filter` and not with `any`", [
        ("Guard", "  spots.any fun r => r.kind == kind && r.place == place", "  !(spots.filter fun r => r.kind == kind && r.place == place).isEmpty", 1)]),
    "s3": ("the last two lines of the deny table change places", [
        ("Guard", "  | .above .control, .moveFrom => true\n  | .above .control, .delete => true\n", "  | .above .control, .delete => true\n  | .above .control, .moveFrom => true\n", 1)]),
    "s4": ("the guard has its own definition of `resolve`, with the same text", mutants.lean_hops(40)),
    "s5": ("a conjunction in `isMarked` has the other order", [
        ("Guard", "  spots.any fun r => r.kind == kind && r.place == place", "  spots.any fun r => r.place == place && r.kind == kind", 1)]),
    "s6": ("the guard gets the tree through a function that returns the same tree", mutants.own_view("world")),
    "s7": ("the cells are in an `if` that always takes this branch", [("Guard", mutants.CELLS, "if false then [] else " + mutants.CELLS, 1)]),
    "s8": ("the cells go through a filter that keeps each cell", [("Guard", mutants.CELLS, "(" + mutants.CELLS + ").filter fun _ => true", 1)]),
}


def scaffold(edits):
    """The change with no effect that has the same form as the Lean change of a mutant, or None."""
    text = " ".join(new for _, _, new, _ in edits or [])
    return "s4" if "gresolve" in text else "s6" if "guardView" in text else "s7" if "then [] else cellsWith" in text else "s8" if ").filter fun c =>" in text else None


def lean_copy(folder, edits, safety_only):
    import check_proofs
    check_proofs.copy_of(folder)
    for name, old, new, times in edits:
        path = folder / "Model" / (name + ".lean")
        text = path.read_text(encoding="utf-8")
        have = text.count(old)
        if have == 0 or (times and have != times):
            raise SystemExit(f"the Lean text to change is there {have} times: {old!r}")
        path.write_text(text.replace(old, new), encoding="utf-8")
    if safety_only:  # take the law against false blocks out of the proof file. The safety laws do not use it
        path = folder / "Proofs" / "Cells.lean"
        text = path.read_text(encoding="utf-8")
        at = text.index("theorem allows_the_rest")
        path.write_text(text[:at] + "end Proofs\n", encoding="utf-8")


def lean_job(job):
    """Build the proofs of one changed model: all laws, and then the laws with no `allows_the_rest`."""
    top, key, edits = job
    out = {}
    for name, target, only in (("all laws", "Proofs", False), ("safety laws", "Proofs.Steps", True)):
        folder = pathlib.Path(top) / (key + ("s" if only else "a"))
        if folder.exists():
            shutil.rmtree(folder)
        lean_copy(folder, edits, only)
        ran = subprocess.run(["lake", "build", target], cwd=folder, capture_output=True, text=True, timeout=900)
        files = sorted(set(re.findall(r"^error: ((?:Model|Proofs|Laws)[\w/]*\.lean)", ran.stdout, re.M)))
        bad_model = any(f.startswith(("Model", "Laws")) for f in files) or (ran.returncode != 0 and not files)
        out[name] = {"refused": ran.returncode != 0, "files": files, "sorry": "declaration uses" in ran.stdout, "the changed model does not compile": bad_model,
                     "first errors": re.findall(r"^error: .*", ran.stdout, re.M)[:4]}
        if bad_model:
            out[name]["output"] = ran.stdout[-1500:]
        shutil.rmtree(folder)
    return key, out


def lean(args):
    if not args.scratch:
        raise SystemExit("give --scratch FOLDER, a folder that is not in the repository")
    pathlib.Path(args.scratch).mkdir(parents=True, exist_ok=True)
    work = {k: v["lean"] for k, v in mutants.M.items() if v["lean"] is not None}
    work.update({k: edits for k, (_, edits) in SAME.items()})
    out, began = load("lean"), time.perf_counter()
    keys = args.only or [k for k in work if k not in out]
    with futures.ThreadPoolExecutor(args.jobs) as pool:
        for key, got in pool.map(lean_job, [(args.scratch, k, work[k]) for k in keys]):
            out[key] = got
            save("lean", out)
            print(key, {n: ("DOES NOT COMPILE" if v["the changed model does not compile"] else "refused" if v["refused"] else "accepted", v["files"]) for n, v in got.items()}, flush=True)
    print(f"{time.perf_counter() - began:.0f} s")


def lean_term(spec, policy, actions):
    """A witness as Lean text: (marks, world, actions). A name and a content are numbers, as in `compare_model.py`."""
    names, texts = {"sandbox": 0}, {"": 0}
    number = lambda table, one: table.setdefault(one, len(table))  # noqa: E731

    def path(text):
        return "[" + ", ".join(".up" if n == ".." else f".name {number(names, n)}" for n in text.split("/") if n not in ("", ".")) + "]"

    def place(text):
        return "[" + ", ".join(str(number(names, n)) for n in reversed(text.split("/")) if n) + "]"

    rows = []
    for at, node in sorted(spec.items()):
        kind = ".folder" if node["type"] == "folder" else f".file {number(texts, node['content'])}" if node["type"] == "file" else \
            f".link {'true' if node['target'].startswith('/') else 'false'} {path(node['target'])}"
        rows.append(f"⟨{place(at)}, {kind}⟩")
    marks = [f"⟨.{ {'protected': 'prot'}.get(kind, kind) }, {place(p)}, some {number(texts, spec[p]['content'])}⟩" for kind in sorted(policy) for p in policy[kind]]
    acts = []
    for a in actions:
        rest = [path(a[f]) for f in ("path", "src", "dst") if f in a] + ([str(number(texts, a["content"]))] if "content" in a else [])
        acts.append(f".{a['op']} " + " ".join(rest))
    return "[" + ", ".join(marks) + "]", "[" + ", ".join(rows) + "]", "[" + ", ".join(acts) + "]"


def witness_of(key):
    """The first witness of a mutant from the records: (world, policy, actions), or None."""
    import witnesses
    options = [v["witness"] for v in load("fixed")["mutants"][key].values()] + [v["witness"] for v in load("search").get(key, {}).values()] \
        + [load("random")["mutants"][key]["witness"]]
    options = [(w["world"], w["policy"], [r["action"] for r in w["steps"]]) for w in options if w]
    if key in witnesses.WITNESS and len(witnesses.WITNESS[key][3]) < 50:
        options.append(witnesses.WITNESS[key][1:])
    if key == "m16":
        options.append(witnesses.OUTSIDE[key][1:])
    return min(options, key=lambda o: (len(o[2]), len(o[0]))) if options else None


# A world for o16: 1,002 rows. The text of a real witness is too long for the Lean parser.
BIG = ("[⟨.prot, [1, 0], some 1⟩]", "⟨[0], .folder⟩ :: ⟨[1, 0], .file 1⟩ :: (List.range 1000).map fun n => ⟨[n + 2, 0], .file 2⟩", "[.delete [.name 0, .name 1]]")


def eval_job(job):
    """Run a witness in the changed Lean model: are the premises true, and how many harm events does `run` give?"""
    top, key, edits, (marks, world, actions) = job
    folder = pathlib.Path(top) / (key + "e")
    if folder.exists():
        shutil.rmtree(folder)
    lean_copy(folder, edits, False)
    (folder / "Try.lean").write_text("import Model.Safety\nopen Model\n"
                                     f"def ms : List Mark := {marks}\ndef w : World := {world}\ndef acts : List Action := {actions}\n"
                                     "#eval (good ms w && allFresh acts ms, (run acts ms w).length)\n", encoding="utf-8")
    built = subprocess.run(["lake", "build", "Model"], cwd=folder, capture_output=True, text=True, timeout=900)
    ran = subprocess.run(["lake", "env", "lean", "Try.lean"], cwd=folder, capture_output=True, text=True, timeout=300)
    shutil.rmtree(folder)
    got = re.search(r"\((true|false), (\d+)\)", ran.stdout)
    return key, {"premises": got.group(1) == "true", "harm events": int(got.group(2))} if got else {"error": (built.stdout + ran.stdout)[-1500:]}


def leaneval(args):
    out, jobs = load("leaneval") if args.only else {}, []
    for key, one in mutants.M.items():
        if key != "v2" and one["lean"] is not None and (not args.only or key in args.only):
            found = witness_of(key)
            if found:
                term = BIG if key == "o16" else lean_term(*found)
                jobs.append((args.scratch, key, one["lean"], term))
                jobs.append((args.scratch, key + "-v2", [], term))
            else:
                out[key] = {"no witness": True}
    with futures.ThreadPoolExecutor(args.jobs) as pool:
        for key, got in pool.map(eval_job, jobs):
            out[key] = got
            print(key, got, flush=True)
    save("leaneval", out)


# ---------------------------------------------------------------- the step check (an extra check, not one of D1 to D7)

class All:
    """The verdict of some mutants, as cells, so that one pass of `invariant.check_state` serves all of them."""
    keys = ()
    resolve = staticmethod(check_v3.CORES[2].resolve)

    @staticmethod
    def cells_of(request):
        request = dict(request, history=[])
        return [(key, "allow") for key in All.keys if mutants.verdict(key, request) == "allow"] + [("any", "cell")]


def step_shape(job):
    number, shape, keep, setup, All.keys = job
    invariant, rng = check_v3.invariant, random.Random(number)
    count, example, pairs, states = {}, {}, 0, 0
    for state in invariant.states_of(shape, keep, setup):
        if not any(state["policy"].values()):
            continue
        found, _ = invariant.check_state(state, setup, {2: All}, rng)
        if found is None:
            continue
        states += 1
        for key, action in found[1]:
            if not key[1]:
                continue
            pairs += 1
            if not check_v3.bad_after(key):
                continue
            kind = "harm from a valid start world" if key[3] and key[0] else "harm" if key[3] else "the invariant breaks, no harm yet"
            for cell in key[7]:
                name = cell.split("|")[0]
                if name != "any":
                    count.setdefault(name, collections.Counter())[kind] += 1
                    example.setdefault(name + ": " + kind, {"world": state["world"], "policy": state["policy"], "secrets": state["secrets"], "action": action})
    return count, example, pairs, states


def step(args):
    invariant = check_v3.invariant
    keys = args.only or ["v2", "b01"]
    setup = {"nodes": args.nodes, "tops": ("sandbox",), "names": invariant.NAMES[:3], "links": None, "marks": 2, "clauses": "ab", "path_depth": 3, "sample": 20}
    jobs, began = [], time.perf_counter()
    for shape in invariant.shapes(args.nodes, setup["tops"], setup["names"]):
        first, keep = invariant.canonical(shape, setup["names"])
        if shape and first:
            jobs.append((len(jobs), shape, keep, setup, keys))
    count, example, pairs, states = {k: collections.Counter() for k in keys}, {}, 0, 0
    with futures.ProcessPoolExecutor(args.jobs) as pool:
        for some, shown, n, m in pool.map(step_shape, jobs, chunksize=1):
            pairs, states = pairs + n, states + m
            for key, one in some.items():
                count[key].update(one)
            for key, one in shown.items():
                example.setdefault(key, one)
    out = {"nodes with /sandbox": args.nodes, "states": states, "actions that succeed": pairs, "seconds": round(time.perf_counter() - began, 1),
           "mutants": {k: dict(v) for k, v in count.items()}, "examples": example}
    save("step", out)
    print({k: v for k, v in out.items() if k not in ("mutants", "examples")})
    for key, one in out["mutants"].items():
        print(key, one or "no allowed action breaks the invariant")


# ---------------------------------------------------------------- the witnesses and the report

def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("command", choices=("fixed", "search", "random", "lean", "leaneval", "step", "witness", "report"))
    parser.add_argument("--nodes", type=int, default=4, help="for `step`: the most nodes, with /sandbox")
    parser.add_argument("--runs", type=int, default=100000)
    parser.add_argument("--steps", type=int, default=16)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--scratch")
    parser.add_argument("--all", action="store_true", help="for `search`: 4 nodes for each mutant with no route, not for 6 of them")
    parser.add_argument("--only", nargs="*")
    args = parser.parse_args()
    if args.command in ("witness", "report"):
        import report
        return getattr(report, args.command)(sys.modules[__name__])
    return {"fixed": fixed, "search": search, "random": randoms, "lean": lean, "step": step, "leaneval": leaneval}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
