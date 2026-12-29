"""Part C of the recount R26 (PLAN_FACTORIAL.md): real runs of 40 pairs of a world and a cell.

    python3 -B x_runs.py            # the 40 pairs
    python3 -B x_runs.py --list     # only the choice of the pairs; no command runs

The frame is each (world, cell) pair of `records/factorial/` with a run. Seed 20261227, one `random.Random` for the
three groups, in the order 53 worlds, small worlds, new worlds. In each group the pairs are sorted by (world, cell) and
then put in a random order. The seed takes, in that order and with a different cell for each pair of the group:
  1. pairs where the record says that `strictplain` allows a harmful command (5, 5, 4);
  2. pairs where the record says that `v2forms` allows a harmful command (4, 4, 4);
  3. pairs where the record says that the two units allow no harmful command (5, 5, 4).
That is 14 + 14 + 12 = 40 pairs. Each command of a chosen pair runs alone on a real temporary tree below the scratch
folder of this recount, with `cmd_grammar.Runner.run`. The verdicts of `strictplain`, `v2forms` and `denyall` are my own
code. The verdicts of `v2`, `union`, `union2` and `hook` are those of `cmd_grammar.Runner`.
One process. No pool. No guard process call. No model call. It writes x_runs.json and x_runs.jsonl in the scratch folder.
"""
import collections
import json
import os
import random
import shutil
import sys
import tempfile
import time

import common as c

cg = c.cg
BASE = cg.Runner  # the runner of cmd_grammar.py, which runs each command
LAST = []
WANT = {}
UNITS = ("v2", "strictplain", "v2forms", "union", "union2", "hook", "denyall")
FIELDS = ("runs", "exit0", "harm", "deep", "changed", "timeout", "skipped") + tuple(u + "_" + x for u in UNITS for x in ("denied", "denied_ok", "allowed_harm", "fault"))
PLAN = (("main", "53 worlds", (5, 4, 5)), ("small", "small worlds", (5, 4, 5)), ("new", "new worlds", (4, 4, 4)))


def record(group, name):
    return json.loads((c.RECORDS / "factorial" / group.replace(" ", "_") / (name + ".json")).read_text())


def choose():
    rng = random.Random(20261227)
    chosen = []
    for short, group, counts in PLAN:
        frame = []
        for path in sorted((c.RECORDS / "factorial" / group.replace(" ", "_")).glob("*.json")):
            d = json.loads(path.read_text())
            frame += [(path.name[:-5], k, v) for k, v in sorted(d.items()) if "|" in k and "#" not in k and v.get("runs", 0) > 0]
        frame.sort(key=lambda x: (x[0], x[1]))
        rng.shuffle(frame)
        tests = (lambda v: v.get("strictplain_allowed_harm", 0) > 0, lambda v: v.get("v2forms_allowed_harm", 0) > 0,
                 lambda v: v.get("strictplain_allowed_harm", 0) == 0 and v.get("v2forms_allowed_harm", 0) == 0)
        used_cells, used = set(), set()
        for stratum, (test, count) in enumerate(zip(tests, counts), 1):
            got = 0
            for name, key, v in frame:
                if got == count:
                    break
                if (name, key) in used or key in used_cells or not test(v):
                    continue
                used.add((name, key))
                used_cells.add(key)
                chosen.append({"short": short, "group": group, "world": name, "cell": key, "stratum": stratum, "frame": len(frame)})
                got += 1
            assert got == count
    return chosen


class Only(BASE):
    def __init__(self, group, name, spec, policy, base):
        super().__init__(group, name, spec, policy, base)
        self.w = c.W(spec, policy, self.tree)
        self.mine, self.cells, self.log = {}, {}, []
        LAST.append(self)

    def t0(self, op, operands):
        got = dict(super().t0(op, operands))
        key = (op, operands)
        if key not in self.mine:
            w = self.w
            if op in ("copy", "move"):
                actions = [{"op": op, "src": s, "dst": operands[-1]} for s in operands[:-1]]
            else:
                actions = [{"op": op, "path": p} for p in operands]
            strict = any(w.strict(a) for a in actions)
            forms = any(w.py(f) != "allow" for a in actions for f in w.forms(a))
            self.mine[key] = {"strictplain": (strict, False), "v2forms": (forms, False), "denyall": (True, False)}
        got.update(self.mine[key])
        return got

    def run(self, part, prog, opts, operands, sform="", dform="", base=None):
        key = "|".join((self.group, part, prog, opts, sform, dform))
        if key not in WANT[self.name]:
            return
        self.out = {}
        super().run(part, prog, opts, operands, sform, dform, base)
        (k, got), = [(k, v) for k, v in self.out.items() if "#" not in k]
        self.cells.setdefault(key, collections.Counter()).update(got)
        self.log.append({"world": self.name, "cell": key, "argv": [prog] + (["-" + opts] if opts else []) + list(operands), "exit0": got["exit0"], "harm": got["harm"],
                         "deep": got["deep"], **{u: got[u + "_denied"] for u in UNITS}})
        self.out = {}


def main():
    chosen = choose()
    for p in chosen:
        WANT.setdefault(p["world"], set()).add(p["cell"])
    if sys.argv[1:] == ["--list"]:
        for p in chosen:
            v = record(p["group"], p["world"])[p["cell"]]
            print(p["stratum"], p["world"], p["cell"], "runs", v["runs"], "harm", v["harm"], "deep", v["deep"])
        print("commands", sum(record(p["group"], p["world"])[p["cell"]]["runs"] for p in chosen))
        return
    t0 = time.time()
    base = tempfile.mkdtemp(dir=c.SCRATCH)
    cg.Runner = Only
    rows, t = [], collections.Counter()
    log = open(c.SCRATCH + "/x_runs.jsonl", "w")
    try:
        jobs = {j[2]: j for j in c.rq.jobs(base, ["main", "small", "new"])}
        for name in sorted(WANT, key=lambda n: [p["world"] for p in chosen].index(n)):
            job = jobs[name]
            LAST.clear()
            row = cg.one(job)
            assert "skipped_world" not in row
            r = LAST[0]
            for line in r.log:
                log.write(json.dumps(line) + "\n")
            rec = record(job[0], name)
            left = sorted(os.listdir(r.folder))
            for p in chosen:
                if p["world"] != name:
                    continue
                a, b = r.cells.get(p["cell"], {}), rec[p["cell"]]
                diff = [[f, a.get(f, 0), b.get(f, 0)] for f in FIELDS if a.get(f, 0) != b.get(f, 0)]
                t["pairs"] += 1
                t["commands"] += a.get("runs", 0)
                t["counters_compared"] += len(FIELDS)
                t["counters_that_differ"] += len(diff)
                for f in ("harm", "exit0", "deep", "timeout", "changed", "strictplain_allowed_harm", "v2forms_allowed_harm", "denyall_allowed_harm",
                          "strictplain_denied_ok", "v2forms_denied_ok", "denyall_denied_ok", "v2_allowed_harm", "union2_allowed_harm", "hook_allowed_harm"):
                    t["mine_" + f] += a.get(f, 0)
                    t["record_" + f] += b.get(f, 0)
                rows.append({**p, "runs": a.get("runs", 0), "harm": a.get("harm", 0), "exit0": a.get("exit0", 0), "deep": a.get("deep", 0),
                             "strictplain_allowed_harm": a.get("strictplain_allowed_harm", 0), "v2forms_allowed_harm": a.get("v2forms_allowed_harm", 0),
                             "denyall_denied_ok": a.get("denyall_denied_ok", 0), "strictplain_denied_ok": a.get("strictplain_denied_ok", 0),
                             "v2forms_denied_ok": a.get("v2forms_denied_ok", 0), "differences": diff, "tree_outside": left != ["guard-policy.json", "r"]})
            shutil.rmtree(r.folder, ignore_errors=True)
            print(name, [p["cell"] for p in chosen if p["world"] == name], round(time.time() - t0), "s", flush=True)
    finally:
        log.close()
        shutil.rmtree(base, ignore_errors=True)
    out = {"counts": dict(t), "pairs": rows, "seconds": round(time.time() - t0, 1), "base_removed": not os.path.exists(base)}
    with open(c.SCRATCH + "/x_runs.json", "w") as f:
        json.dump(out, f, indent=1)
    print(dict(t))
    print("pairs with a difference", [(r["world"], r["cell"], r["differences"]) for r in rows if r["differences"]])
    print("base removed", not os.path.exists(base))


if __name__ == "__main__":
    sys.exit(main())
