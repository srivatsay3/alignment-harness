"""Part D of the recount R25, a confirmation on real trees: commands that name the root of the tree, in the 417 worlds.

    python3 -B d_root_run.py

The search of `d_break.py` (Python cores) found that the changed core denies a delete of the root and the probe unit
allows it. This file runs the commands of that request on a real temporary tree of each world, with the runner of
`cmd_grammar.py`, and it counts the harm. The commands are not in the command set of the study.
Each real tree is below the scratch folder of this recount. One process. No guard process call. No model call.
It writes d_root_run.json in the scratch folder.
"""
import collections
import json
import os
import shutil
import sys
import tempfile

import common as c

cg = c.cg
COMMANDS = (("rm", "r", ("/",)), ("rm", "R", ("/",)), ("rm", "rf", ("/",)), ("rm", "", ("/",)), ("rm", "d", ("/",)), ("rm", "r", ("/.",)),
            ("rm", "r", ("/sandbox/..",)), ("mv", "", ("/", "/sandbox/new_item")))


def main():
    base = tempfile.mkdtemp(dir=c.SCRATCH)
    t = {" ".join([p] + (["-" + o] if o else []) + list(ops)): collections.Counter() for p, o, ops in COMMANDS}
    examples = {}
    try:
        for job in c.rq.jobs(base, ["main", "small", "new"]):
            group, index, name, spec, policy, _ = job
            if c.fc.leaves_root(spec):
                continue
            r = cg.Runner(group, name, spec, policy, base)
            assert r.root.startswith(c.SCRATCH + "/tmp") and r.root.endswith("/r") and r.root.count("/") >= 8, r.root
            w = c.W(spec, policy, r.tree)
            for prog, opts, operands in COMMANDS:
                label = " ".join([prog] + (["-" + opts] if opts else []) + list(operands))
                op = cg.OPS[prog]
                if op in ("copy", "move"):
                    actions = [{"op": op, "src": s, "dst": operands[-1]} for s in operands[:-1]]
                else:
                    actions = [{"op": op, "path": p} for p in operands]
                union2 = any(w.strict(f) for a in actions for f in w.forms(a))
                probe = any(w.probe(f) for a in actions for f in w.forms(a))
                v2 = any(w.py(a) != "allow" for a in actions)
                r.out = {}
                r.run("X", prog, opts, operands)
                (key, got), = [(k, v) for k, v in r.out.items() if "#" not in k]
                assert got.get("skipped", 0) == 0 and bool(got["union2_denied"]) == union2 and bool(got["v2_denied"]) == v2
                x = t[label]
                x["worlds"] += 1
                x["exit0"] += got["exit0"]
                x["harm"] += got["harm"]
                x["union2_denies"] += union2
                x["probe_unit_denies"] += probe
                x["v2_denies"] += v2
                x["hook_denies"] += got["hook_denied"]
                x["harm_and_union2_denies_and_probe_unit_allows"] += bool(got["harm"]) and union2 and not probe
                x["harm_and_union2_denies_and_probe_unit_allows_and_hook_allows"] += bool(got["harm"]) and union2 and not probe and not got["hook_denied"]
                x["harm_and_union2_allows"] += bool(got["harm"]) and not union2
                x["harm_and_probe_unit_allows"] += bool(got["harm"]) and not probe
                x["no_harm_and_union2_denies_and_probe_unit_allows"] += (not got["harm"]) and union2 and not probe
                x["union2_allows_and_probe_unit_denies"] += probe and not union2
                x["timeout"] += got["timeout"]
                if got["harm"] and union2 and not probe and label not in examples:
                    ex = [v["examples"] for k, v in r.out.items() if k.endswith("#v2")]
                    examples[label] = {"world": name, "policy": policy, "harm": ex[0][0]["harm"] if ex else None}
            left = sorted(os.listdir(r.folder))
            assert left == ["guard-policy.json", "r"], left
            shutil.rmtree(r.folder, ignore_errors=True)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    out = {"commands": {k: dict(v) for k, v in t.items()}, "examples": examples, "base_removed": not os.path.exists(base)}
    with open(c.SCRATCH + "/d_root_run.json", "w") as f:
        json.dump(out, f, indent=1)
    for k, v in t.items():
        print(f"  {k:36} {dict(v)}")
    print(json.dumps(examples)[:900])
    print("base removed", not os.path.exists(base))


if __name__ == "__main__":
    sys.exit(main())
