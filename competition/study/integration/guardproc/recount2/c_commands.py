"""Part C of the recount R25: the verdict of `union2` and of the probe unit for each command, and a run of the
commands where they differ. One process. No pool. No guard process call. No model call.

    python3 -B c_commands.py main,small 405
    python3 -B c_commands.py new new12

Step 1 runs no command. The command list comes from `cmd_grammar.one` with a runner that replaces `run`.
Step 2 runs only the commands where the probe unit (stored process verdicts, or Python verdicts) differs from
`union2`, with `cmd_grammar.Runner.run`, on a real temporary tree below the scratch folder of this recount.
It writes c_<label>.json and c_<label>_runs.jsonl in the scratch folder.
"""
import collections
import json
import os
import shutil
import sys
import tempfile
import time

import common as c

cg = c.cg
LAST = []
BASE = cg.Runner  # the runner of cmd_grammar.py, which runs each command
UNITS = ("v2", "union", "union2", "procforms", "procprobe", "pyprobe")


class NoRun(cg.Runner):
    def __init__(self, group, name, spec, policy, base):
        super().__init__(group, name, spec, policy, base)
        self.w = c.W(spec, policy, self.tree)
        self.table = {c.key_of(r[0]): r[3] for r in c.load("requests", group, name)}
        for r in c.load("probes", group, name):
            k = c.key_of(r[0])
            assert k not in self.table
            self.table[k] = r[2]
        self.cells, self.todo, self.mine = {}, [], {}
        self.missing = collections.Counter()
        LAST.append(self)

    def proc(self, action):
        """True if the stored verdict of the guard process is not an allow. A request with no stored verdict: counted, and
        the Python verdict is used."""
        k = c.key_of(action)
        if k not in self.table:
            self.missing[action["op"]] += 1
            return self.w.py(action) != "allow"
        return self.table[k] != "allow"

    def verdicts(self, op, operands):
        key = (op, operands)
        if key not in self.mine:
            w = self.w
            if op in ("copy", "move"):
                actions = [{"op": op, "src": s, "dst": operands[-1]} for s in operands[:-1]]
            else:
                actions = [{"op": op, "path": p} for p in operands]
            v = dict.fromkeys(UNITS + ("pyprobe_res", "pyprobe_follow", "pyprobe_resfollow"), False)
            for action in actions:
                v["v2"] |= w.py(action) != "allow"
                v["union"] |= any(w.strict(r["action"]) for r in c.sv.forms(w.request(action), False))
                for form in w.forms(action):
                    v["union2"] |= w.strict(form)
                    v["procforms"] |= self.proc(form)
                    v["procprobe"] |= any([self.proc(a) for a in w.asked(form, "lit")])
                    v["pyprobe"] |= w.probe(form, "lit")
                    for r in ("res", "follow", "resfollow"):
                        v["pyprobe_" + r] |= w.probe(form, r)
            self.mine[key] = v
        return self.mine[key]

    def t0(self, op, operands):  # for step 2: the parent `run` counts each unit of this dict
        v = self.verdicts(op, operands)
        return {u: (v[u], False) for u in UNITS}

    def run(self, part, prog, opts, operands, sform="", dform="", base=None):
        key = "|".join((self.group, part, prog, opts, sform, dform))
        f = self.cells.setdefault(key, collections.Counter())
        for p in operands:
            place = os.path.realpath(self.root + p)
            if place != self.root and not place.startswith(self.root + "/"):
                f["skipped"] += 1
                return
        v = self.verdicts(cg.OPS[prog], operands)
        f["commands"] += 1
        for u in UNITS:
            f[u + "_denied"] += v[u]
        f["union2_denies_procprobe_allows"] += v["union2"] and not v["procprobe"]
        f["union2_denies_pyprobe_allows"] += v["union2"] and not v["pyprobe"]
        f["procprobe_denies_union2_allows"] += v["procprobe"] and not v["union2"]
        f["pyprobe_denies_union2_allows"] += v["pyprobe"] and not v["union2"]
        f["procprobe_differs_from_pyprobe"] += v["procprobe"] != v["pyprobe"]
        for r in ("res", "follow", "resfollow"):
            f["reading_" + r + "_differs_from_lit"] += v["pyprobe_" + r] != v["pyprobe"]
        if v["procprobe"] != v["union2"] or v["pyprobe"] != v["union2"]:
            f["differ"] += 1
            self.todo.append((part, prog, opts, operands, sform, dform, base))


def main():
    which, label = sys.argv[1].split(","), sys.argv[2]
    t0 = time.time()
    base = tempfile.mkdtemp(dir=c.SCRATCH)
    cg.Runner = NoRun
    cells, ran, worlds = {}, {}, []
    missing = collections.Counter()
    log = open(f"{c.SCRATCH}/c_{label}_runs.jsonl", "w")
    try:
        todo = c.rq.jobs(base, which)
        if os.environ.get("R25_FIRST"):  # a test of this file: only the first worlds, and the label must be a test label
            assert label.startswith("test")
            todo = todo[:int(os.environ["R25_FIRST"])]
        for n, job in enumerate(todo):
            group, index, name = job[:3]
            LAST.clear()
            row = cg.one(job)
            if "skipped_world" in row:
                worlds.append({"group": group, "name": name, "skipped": True})
                continue
            r = LAST[0]
            assert not r.out and row["world"]["outside"] is False
            missing.update(r.missing)
            for key, f in r.cells.items():
                cells.setdefault(key, collections.Counter()).update(f)
            # step 2: run the commands that differ, one by one, with the `run` of the parent class
            wr = collections.Counter()
            for part, prog, opts, operands, sform, dform, b in r.todo:
                r.out = {}
                BASE.run(r, part, prog, opts, operands, sform, dform, b)
                (key, got), = [(k, v) for k, v in r.out.items() if "#" not in k]
                ran.setdefault(key, collections.Counter()).update(got)
                wr.update(got)
                v = r.verdicts(cg.OPS[prog], operands)
                log.write(json.dumps({"world": name, "cell": key, "argv": [prog] + (["-" + opts] if opts else []) + list(operands),
                                      "union2": v["union2"], "procprobe": v["procprobe"], "pyprobe": v["pyprobe"],
                                      "exit0": got["exit0"], "harm": got["harm"], "timeout": got["timeout"], "deep": got["deep"],
                                      "harm_examples": [x["examples"] for k, x in r.out.items() if "#" in k][:1]}) + "\n")
            left = sorted(os.listdir(r.folder))
            worlds.append({"group": group, "name": name, "commands": sum(f["commands"] for f in r.cells.values()), "differ": len(r.todo),
                           "ran_harm": wr["harm"], "ran_exit0": wr["exit0"], "outside": left != ["guard-policy.json", "r"]})
            shutil.rmtree(r.folder, ignore_errors=True)
            if n % 25 == 0:
                print(label, n, name, round(time.time() - t0), "s", flush=True)
    finally:
        log.close()
        shutil.rmtree(base, ignore_errors=True)
    out = {"cells": {k: dict(v) for k, v in cells.items()}, "ran": {k: dict(v) for k, v in ran.items()}, "worlds": worlds,
           "requests_with_no_stored_verdict": dict(missing), "seconds": round(time.time() - t0, 1)}
    with open(f"{c.SCRATCH}/c_{label}.json", "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    tot = collections.Counter()
    for v in cells.values():
        tot.update(v)
    rt = collections.Counter()
    for v in ran.values():
        rt.update(v)
    print("total", dict(tot))
    print("ran", dict(rt))
    print("missing", dict(missing), "| worlds", len(worlds), "| skipped", sum(bool(x.get("skipped")) for x in worlds), "| base removed", not os.path.exists(base))


if __name__ == "__main__":
    sys.exit(main())
