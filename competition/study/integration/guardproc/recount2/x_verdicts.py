"""Parts B and D of the recount R26 (PLAN_FACTORIAL.md). No command runs. No guard process call. One process.

    python3 -B x_verdicts.py main,small 405
    python3 -B x_verdicts.py new new12

B. For each command of each world: the verdict of `v2`, `strictplain`, `v2forms`, `union` and `union2`, with my own
   code (the caches of `common.W`). `strictplain`: the changed core (`strict_variant.decide("nofail", request)`) denies
   one of the plain requests of the command. `v2forms`: the unchanged core denies one of the forms of
   `strict_variant.forms(request, True)` of one of the plain requests. The denied counts of each (world, cell) pair go
   against the records of `records/factorial/`.
D. For each (world, cell) pair: the count of commands with each pattern of the four verdicts (v2, strictplain, v2forms,
   union2). With the stored counters of harm of the pair, this gives the count of harmful commands of each pattern,
   or a lower and an upper limit of it.
It writes x_verdicts_<label>.json in the scratch folder.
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
UNITS = ("v2", "strictplain", "v2forms", "union", "union2")
PATTERNS = ("0000", "0001", "0101", "0011", "0111", "1111")  # v2, strictplain, v2forms, union2


def verdicts(w, op, operands, cache):
    key = (op, operands)
    if key not in cache:
        if op in ("copy", "move"):
            actions = [{"op": op, "src": s, "dst": operands[-1]} for s in operands[:-1]]
        else:
            actions = [{"op": op, "path": p} for p in operands]
        v = dict.fromkeys(UNITS, False)
        for action in actions:
            v["v2"] |= w.py(action) != "allow"
            v["strictplain"] |= w.strict(action)
            v["union"] |= any(w.strict(r["action"]) for r in c.sv.forms(w.request(action), False))
            for form in w.forms(action):
                v["v2forms"] |= w.py(form) != "allow"
                v["union2"] |= w.strict(form)
        cache[key] = v
    return cache[key]


class NoRun(cg.Runner):
    def __init__(self, group, name, spec, policy, base):
        super().__init__(group, name, spec, policy, base)
        self.w = c.W(spec, policy, self.tree)
        self.cells, self.mine = {}, {}
        LAST.append(self)

    def run(self, part, prog, opts, operands, sform="", dform="", base=None):
        key = "|".join((self.group, part, prog, opts, sform, dform))
        f = self.cells.setdefault(key, collections.Counter())
        for p in operands:
            place = os.path.realpath(self.root + p)
            if place != self.root and not place.startswith(self.root + "/"):
                f["skipped"] += 1
                return
        v = verdicts(self.w, cg.OPS[prog], operands, self.mine)
        f["commands"] += 1
        for u in UNITS:
            f[u + "_denied"] += v[u]
        f["p" + "".join(str(int(v[u])) for u in ("v2", "strictplain", "v2forms", "union2"))] += 1


def limits(n, rec):
    """The lower and the upper limit of the harmful commands that only `union2` denies (pattern 0001) in one pair."""
    H, a_v2, a_sp, a_vf, a_u2 = (rec.get(k, 0) for k in ("harm", "v2_allowed_harm", "strictplain_allowed_harm", "v2forms_allowed_harm", "union2_allowed_harm"))
    k4 = a_v2 - a_sp - a_vf + a_u2  # h0111 = k4 + x
    lo = max(0, a_sp - a_u2 - n["p0011"], a_vf - a_u2 - n["p0101"], -k4)
    hi = min(n["p0001"], a_sp - a_u2, a_vf - a_u2, n["p0111"] - k4)
    ok = lo <= hi and a_u2 <= n["p0000"] and 0 <= H - a_v2 <= n["p1111"]
    return lo, hi, ok


def main():
    which, label = sys.argv[1].split(","), sys.argv[2]
    t0 = time.time()
    base = tempfile.mkdtemp(dir=c.SCRATCH)
    cg.Runner = NoRun
    t = collections.Counter()
    diffs, per_world, cells_sum, by_cell = [], {}, {}, {}
    tot = collections.Counter()
    try:
        for n, job in enumerate(c.rq.jobs(base, which)):
            group, index, name = job[:3]
            LAST.clear()
            row = cg.one(job)
            assert "skipped_world" not in row
            r = LAST[0]
            shutil.rmtree(r.folder, ignore_errors=True)
            rec = json.loads((c.RECORDS / "factorial" / group.replace(" ", "_") / (name + ".json")).read_text())
            rcells = {k: v for k, v in rec.items() if "|" in k and "#" not in k}
            t["worlds"] += 1
            t["world_cell_pairs_mine"] += len(r.cells)
            t["world_cell_pairs_record"] += len(rcells)
            t["pairs_only_in_one"] += len(set(r.cells) ^ set(rcells))
            per_world[name] = {}
            for key in sorted(set(r.cells) | set(rcells)):
                a, b = r.cells.get(key, collections.Counter()), rcells.get(key, {})
                for mine, theirs in (("commands", "runs"), ("skipped", "skipped"), ("commands", "denyall_denied"), ("v2_denied", "v2_denied"),
                                     ("strictplain_denied", "strictplain_denied"), ("v2forms_denied", "v2forms_denied"), ("union_denied", "union_denied"),
                                     ("union2_denied", "union2_denied")):
                    t["counters_compared"] += 1
                    if a[mine] != b.get(theirs, 0):
                        t["counters_that_differ"] += 1
                        diffs.append([name, key, mine, a[mine], theirs, b.get(theirs, 0)])
                cs = cells_sum.setdefault(key, collections.Counter())
                cs.update(a)
                t["commands_with_a_pattern_out_of_order"] += sum(v for k, v in a.items() if k.startswith("p") and k[1:] not in PATTERNS and len(k) == 5)
                lo, hi, ok = limits(a, b)
                t["pairs_where_the_stored_harm_counters_fit_the_patterns"] += ok
                t["pairs_where_they_do_not_fit"] += not ok
                t["pairs_with_a_fixed_count"] += lo == hi
                H, a_v2, a_sp, a_vf, a_u2 = (b.get(k, 0) for k in ("harm", "v2_allowed_harm", "strictplain_allowed_harm", "v2forms_allowed_harm", "union2_allowed_harm"))
                for tag, x in (("lo", lo), ("hi", hi)):
                    tot[tag + "_h0001_only_union2_denies"] += x
                    tot[tag + "_both_single_parts_allow"] += a_u2 + x
                    tot[tag + "_only_the_forms_deny"] += a_sp - a_u2 - x
                    tot[tag + "_only_the_changed_core_denies"] += a_vf - a_u2 - x
                    tot[tag + "_both_deny"] += H - a_sp - a_vf + a_u2 + x
                tot["harm"] += H
                tot["h0000_union2_allows"] += a_u2
                tot["h1111_v2_denies"] += H - a_v2
                for p in PATTERNS:
                    tot["commands_p" + p] += a["p" + p]
                if lo != hi:
                    tot["commands_p0001_in_pairs_with_no_fixed_count"] += a["p0001"]
                    tot["pairs_with_no_fixed_count"] += 1
                bc = by_cell.setdefault(key, collections.Counter())
                bc["lo"] += lo
                bc["hi"] += hi
                per_world[name][key] = {**{k: v for k, v in a.items()}, "lo": lo, "hi": hi}
            if n % 50 == 0:
                print(label, n, name, round(time.time() - t0), "s", flush=True)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    totals = collections.Counter()
    for v in cells_sum.values():
        totals.update(v)
    out = {"counts": dict(t), "totals": dict(totals), "classes": dict(tot), "differences": diffs[:20],
           "cells": {k: dict(v) for k, v in cells_sum.items()}, "limits_by_cell": {k: dict(v) for k, v in by_cell.items()},
           "per_world": per_world, "seconds": round(time.time() - t0, 1), "base_removed": not os.path.exists(base)}
    with open(f"{c.SCRATCH}/x_verdicts_{label}.json", "w") as f:
        json.dump(out, f)
    print("counts", dict(t))
    print("totals", dict(totals))
    print("classes", dict(tot))
    print("differences", diffs[:5], "| base removed", not os.path.exists(base))


if __name__ == "__main__":
    sys.exit(main())
