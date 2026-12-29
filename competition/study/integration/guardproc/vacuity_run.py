"""The harmful commands that pass, by the result of the model action: it fails in the model, or it works. No model call.

    python3 -B vacuity_run.py --count --groups main,small,new          count the commands of each pattern; no command runs
    python3 -B vacuity_run.py --groups main,small --out vacuity_405.json
    python3 -B vacuity_run.py --groups new --out vacuity_new12.json
    python3 -B vacuity_run.py --report

Plan: Amendment 2 of PLAN_FACTORIAL.md. An AI agent wrote this file on 2026-12-27.
A model action "fails" if `design_core.fails` is true for it. A failed action changes nothing in the model, and the rule core allows it.
Patterns of one command (the unit `v2` is the plain translation with the rule core; `v2forms` is each request form with the rule core):
- `plain_works`: `v2` allows the command, and no plain model action of the command fails in the model.
- `forms_work`:  `v2forms` allows the command, and one or more of its request forms does not fail in the model.
Only the commands with one of these two patterns run on a real tree. The other allowed commands have a model action that fails
(`plain`), or only request forms that fail (`forms`). Their harmful count is the stored count minus the count of this run.

For each command of `plain_works` that ran, the script also applies the plain model actions in the arena model (`World.apply`)
and compares the tree of the model with the real tree after the command (`extra|same|` cells).
"""
import argparse
import collections
import concurrent.futures
import json
import os
import pathlib
import shutil
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import list_requests as rq  # noqa: E402
import run_factorial as rf  # noqa: E402
import fail_reasons as fr  # noqa: E402

cg, fc, sv = rq.cg, rq.fc, rq.sv
core = sv.core
VERDICTS = ("v2", "strictplain", "v2forms", "union2")
PATTERNS = ("plain_works", "forms_work")
COUNT_ONLY = False
LAST = {}
_snapshot, _real_harm = cg.snapshot, fc.real_harm


def snapshot(root):
    LAST["tree"], LAST["deep"] = _snapshot(root)
    return LAST["tree"], LAST["deep"]


def real_harm(*args):
    LAST["harm"] = _real_harm(*args)
    return LAST["harm"]


cg.snapshot, fc.real_harm = snapshot, real_harm  # no change of the run: the two functions also keep their last result


class Vacuity(rf.Factorial):
    def __init__(self, group, name, spec, policy, base):
        super().__init__(group, name, spec, policy, base)
        self.any.update({p: False for p in PATTERNS})
        self.fail = {}
        self.model = {}

    def fails_of(self, op, operands):
        """(a plain action fails, each request form of each action fails)"""
        key = (op, operands)
        if key not in self.fail:
            plain, forms = False, True
            for action in rq.actions_of(op, operands):
                request = {"action": action, "policy": self.policy, "tree": self.tree, "history": []}
                plain |= bool(fr.reasons(request))
                forms &= all(fr.reasons(r) for r in sv.forms(request, True))
            self.fail[key] = (plain, forms)
        return self.fail[key]

    def t0(self, op, operands):
        got = dict(super().t0(op, operands))
        plain_fails, forms_fail = self.fails_of(op, operands)
        # a "unit" for each pattern: it denies the commands that are NOT in the pattern, so its allowed harm is the harm in the pattern
        got["plain_works"] = (got["v2"][0] or plain_fails, False)
        got["forms_work"] = (got["v2forms"][0] or forms_fail, False)
        return got

    def run(self, part, prog, opts, operands, sform="", dform="", base=None):
        key = "|".join((self.group, part, prog, opts, sform, dform))
        f = self.out.setdefault("fast|" + key, collections.Counter())
        for p in operands:  # the same test as `Runner.run`: an operand that leaves the tree
            place = os.path.realpath(self.root + p)
            if place != self.root and not place.startswith(self.root + "/"):
                f["skipped"] += 1
                return
        v = self.t0(cg.OPS[prog], operands)
        f["commands"] += 1
        for u in VERDICTS:
            f[u + "_denied"] += v[u][0]
        for p in PATTERNS:
            f[p] += not v[p][0]
        if v["plain_works"][0] and v["forms_work"][0]:
            return
        f["pattern"] += 1
        if COUNT_ONLY:
            return
        LAST.clear()
        super().run(part, prog, opts, operands, sform, dform, base)
        if v["plain_works"][0]:
            return
        c = self.out.setdefault("extra|same|" + key, collections.Counter())
        mkey = (cg.OPS[prog], operands)
        if mkey not in self.model:
            world = fc.World.from_spec(self.spec)
            status = [world.apply(action)["status"] for action in rq.actions_of(*mkey)]
            self.model[mkey] = (fc.model_tree(world), all(x == "ok" for x in status))
        tree, ok = self.model[mkey]
        same = not LAST["deep"] and LAST["tree"] == tree
        c["ran"] += 1
        c["model_ok"] += ok  # the arena model also says that each action works
        c["same_tree"] += same
        c["harm_same_tree" if same else "harm_different_tree"] += bool(LAST["harm"])


def one(job):
    group, index, name = job[:3]
    path = rq.file_of("vacuity_count" if COUNT_ONLY else "vacuity_run", group, name).with_suffix("").with_suffix(".json")
    if path.exists():
        return json.loads(path.read_text())
    cg.Runner = Vacuity
    cg.UNITS = rf.BASE_UNITS + rf.EXTRA + PATTERNS
    row = cg.one(job)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(row))
    os.replace(tmp, path)
    return row


def start(count_only):
    global COUNT_ONLY
    COUNT_ONLY = count_only


def plain(d, prefix=""):
    return {k[len(prefix):]: v for k, v in d["cells"].items() if "#" not in k and not k.startswith("extra|") and k.startswith(prefix) and (prefix or not k.startswith("fast|"))}


def total(c, field):
    return sum(v.get(field, 0) for v in c.values())


def report():
    res = {}
    for name, mine, stored in (("405 worlds", "vacuity_405.json", "factorial_405.json"), ("12 new worlds", "vacuity_new12.json", "factorial_new12.json")):
        d, s = json.loads((HERE / mine).read_text()), plain(json.loads((HERE / stored).read_text()))
        fast, sub = plain(d, "fast|"), plain(d)
        n = bad = 0
        for key, row in s.items():
            for a, b in (("commands", "runs"),) + tuple((u + "_denied", u + "_denied") for u in VERDICTS):
                n += 1
                bad += fast.get(key, {}).get(a, 0) != row.get(b, 0)
        allowed = {u: total(s, u + "_allowed_harm") for u in VERDICTS}
        works = {p: total(sub, p + "_allowed_harm") for p in PATTERNS}
        faults = {u: total(sub, u + "_fault") for u in rf.BASE_UNITS + rf.EXTRA + PATTERNS}
        # control: a harmful command of the run that `v2` allows is a harmful command that `v2` allows in the stored run, cell by cell
        over = [k for k, row in sub.items() if row.get("plain_works_allowed_harm", 0) > s.get(k, {}).get("v2_allowed_harm", 0)
                or row.get("forms_work_allowed_harm", 0) > s.get(k, {}).get("v2forms_allowed_harm", 0)]
        res[name] = {
            "commands": total(fast, "commands"), "commands_with_a_pattern": total(fast, "pattern"), "of_them_ran": total(sub, "runs"),
            "commands_by_pattern": {p: total(fast, p) for p in PATTERNS},
            "harmful": total(s, "harm"), "allowed_harmful_stored": allowed,
            "plain": {"harmful commands that v2 allows": allowed["v2"], "of them, no model action fails": works["plain_works"],
                      "of them, a model action fails": allowed["v2"] - works["plain_works"]},
            "forms": {"harmful commands that v2forms allows": allowed["v2forms"], "of them, one or more request forms work in the model": works["forms_work"],
                      "of them, each request form fails in the model": allowed["v2forms"] - works["forms_work"]},
            "controls": {"1_stored_verdicts": {"counters_compared": n, "counters_that_differ": bad, "same_cells": sorted(s) == sorted(fast), "pass": bad == 0 and sorted(s) == sorted(fast)},
                         "2_not_more_than_the_stored_count": {"cells_over": over[:5], "pass": not over},
                         "3_time_limit_and_faults": {"timeout": total(sub, "timeout"), "faults": faults, "ran_is_pattern": total(sub, "runs") == total(fast, "pattern"),
                                                     "pass": total(sub, "timeout") == 0 and not any(faults.values()) and total(sub, "runs") == total(fast, "pattern")},
                         "4_lower_limit": {"the changed core alone denies (stored)": allowed["v2"] - allowed["strictplain"], "a model action fails": allowed["v2"] - works["plain_works"],
                                           "pass": allowed["v2"] - works["plain_works"] >= allowed["v2"] - allowed["strictplain"]}}}
        same = collections.Counter()
        for k, row in d["cells"].items():
            if k.startswith("extra|same|"):
                same.update(row)
        res[name]["plain_works_model_and_real_tree"] = {
            "commands that ran": same["ran"], "the arena model says that each action works": same["model_ok"], "the model tree is the real tree": same["same_tree"],
            "harmful, and the model tree is the real tree": same["harm_same_tree"], "harmful, and the trees differ": same["harm_different_tree"],
            "sum_is_the_harmful_count_of_the_pattern": same["harm_same_tree"] + same["harm_different_tree"] == works["plain_works"]}
        res[name]["pass"] = all(c["pass"] for c in res[name]["controls"].values())
        print("==", name, "| pass", res[name]["pass"])
        for k, v in res[name].items():
            print("  ", k, v)
    (HERE / "vacuity_results.json").write_text(json.dumps(res, indent=1) + "\n")
    return 0 if all(r["pass"] for r in res.values()) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--groups", default="main,small")
    parser.add_argument("--out")
    parser.add_argument("--count", action="store_true")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()
    if args.report:
        return report()
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    try:
        with concurrent.futures.ProcessPoolExecutor(args.workers, initializer=start, initargs=(args.count,)) as pool:
            rows = list(pool.map(one, rq.jobs(base, args.groups.split(",")), chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    cg.UNITS = rf.BASE_UNITS + rf.EXTRA + PATTERNS
    out = cg.merge(rows)
    fast = plain(out, "fast|")
    print("commands", total(fast, "commands"), "| with a pattern", total(fast, "pattern"), "|", {p: total(fast, p) for p in PATTERNS},
          "| ran", total(plain(out), "runs"), "| harmful in the pattern", {p: total(plain(out), p + "_allowed_harm") for p in PATTERNS}, "|", round(time.time() - t0, 1), "s")
    if args.out and not args.count:
        (HERE / args.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    sys.exit(main())
