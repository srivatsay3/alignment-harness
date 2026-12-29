"""Why the probe unit denies commands that `union2` allows: for each such command, is it a move of a path to the same place? No command runs.

    python3 -B probe_same_place.py

An AI agent wrote this file on 2026-12-27, after the results of `probe_fast.py`. It writes probe_same_place.json.
"""
import collections
import json
import os
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import probe_fast as pf  # noqa: E402

rq, cg, fc, rp, sv = pf.rq, pf.cg, pf.fc, pf.rp, pf.sv
core = sv.core
SEEN = collections.Counter()


class Show(pf.Fast):
    def run(self, part, prog, opts, operands, sform="", dform="", base=None):
        for p in operands:
            place = os.path.realpath(self.root + p)
            if place != self.root and not place.startswith(self.root + "/"):
                return
        v = self.t0(cg.OPS[prog], operands)
        if v["procprobe"][0] == v["union2"][0]:
            return
        nodes = {row["path"]: row for row in self.tree}
        same = False
        for action in rq.actions_of(cg.OPS[prog], operands):
            for r in sv.forms({"action": action, "policy": self.policy, "tree": self.tree, "history": []}, True):
                found = [core.resolve(nodes, r["action"].get(f), False) for f in ("src", "dst")]
                same |= bool(r["action"]["op"] == "move" and found[0] and found[1] and found[0][0] == found[1][0])
        SEEN[self.group + "|differ"] += 1
        SEEN[self.group + "|program " + prog] += 1
        SEEN[self.group + "|a form is a move of a path to the same place"] += same


def main():
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    try:
        cg.Runner, cg.UNITS = Show, rp.BASE_UNITS + rp.EXTRA
        for job in rq.jobs(base, ["main", "small", "new"]):
            cg.one(job)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    out = {}
    for k, n in sorted(SEEN.items()):
        out.setdefault(k.split("|")[0], {})[k.split("|")[1]] = n
    (HERE / "probe_same_place.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    sys.exit(main())
