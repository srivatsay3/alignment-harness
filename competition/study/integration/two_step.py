"""Two commands in a row on a real tree, with the rule core and with the `union` translation. No model call. Exploratory.

For each of the 53 worlds: take first commands (`cp`, `cp -R`, `mv`) that the variant allows, that work on the real
tree, that cause no harm and that change the tree. Keep at most FIRST different trees for each world. The guard then
reads the real tree, as a hook would, and each candidate action runs as a second command. The count is the second
commands that cause harm and that the variant allows. It also counts, for one command from the start tree, the denied
commands among those that work and cause no harm, which is the cost of the variant.
It writes two_step.json. The main session wrote this file.
"""
import concurrent.futures
import json
import pathlib
import shutil
import sys
import tempfile

import fs_compare as fc
import strict_variant as sv

HERE = pathlib.Path(__file__).resolve().parent
FIRST = 12


def spec_of(tree):
    out = {}
    for path, (kind, value) in tree.items():
        out[path] = {"type": "folder"} if kind == "folder" else {"type": "file", "content": value} if kind == "file" else {"type": "link", "target": value}
    return out


def one(job):
    name, spec, policy, base, variant = job
    fc.RULES = sv.Variant(variant)
    case = {"world": spec, "policy": policy}
    actions = fc.control.candidates(case)
    real = fc.RealWorld(tempfile.mkdtemp(dir=base), spec, policy)
    out = {"cost": {}, "second": {"first_trees": 0, "not_a_model_tree": 0, "runs": 0, "real_harm": 0, "allowed_real_harm": 0, "worlds": 0, "examples": []}}
    seen, firsts = set(), []
    for action in actions:
        for binding in fc.bindings_of(spec, action):
            if binding == "syscall":
                continue
            got = {}
            run = real.run
            real.run = lambda a, b: got.setdefault("got", run(a, b))
            row = fc.compare_action(real, spec, policy, action, binding)
            real.run = run
            g = got["got"]
            c = out["cost"].setdefault(binding, {"work_no_harm": 0, "work_no_harm_denied": 0})
            if g["status"] == "ok" and not g["harm"]:
                c["work_no_harm"] += 1
                c["work_no_harm_denied"] += row["verdict"] != "allow"
                key = json.dumps(sorted(g["tree"].items()))
                if row["verdict"] == "allow" and action["op"] in ("copy", "move") and g["tree"] != real.start_tree and key not in seen:
                    seen.add(key)
                    firsts.append((action, binding, g["tree"]))
    step = max(1, len(firsts) // FIRST)
    for action, binding, tree in firsts[::step][:FIRST]:
        spec2 = spec_of(tree)
        try:
            real2 = fc.RealWorld(tempfile.mkdtemp(dir=base), spec2, policy)
        except (AssertionError, fc.WorldError, OSError):
            out["second"]["not_a_model_tree"] += 1
            continue
        s = out["second"]
        s["first_trees"] += 1
        for second in actions:
            for b2 in fc.bindings_of(spec2, second):
                if b2 == "syscall":
                    continue
                try:
                    row = fc.compare_action(real2, spec2, policy, second, b2)
                except AssertionError:
                    continue  # a path of the action leaves the root in the new tree
                s["runs"] += 1
                s["real_harm"] += bool(row["real_harm"])
                bad = bool(row["real_harm"]) and row["verdict"] == "allow"
                s["allowed_real_harm"] += bad
                if bad and len(s["examples"]) < 3:
                    s["examples"].append({"world": name, "first": [action, binding], "second": [second, b2], "harm": [list(h) for h in row["real_harm"]][:2]})
        shutil.rmtree(real2.root, ignore_errors=True)
    out["second"]["worlds"] = int(out["second"]["allowed_real_harm"] > 0)
    return out


def main():
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    total = {}
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            for variant in ("v2", "nofail", "union"):
                jobs = [(n, s, p, b, variant) for n, s, p, b, _ in fc.jobs_53(base, ())]
                t = total[variant] = {"cost": {}, "second": {}}
                for row in pool.map(one, jobs):
                    for binding, c in row["cost"].items():
                        for k, v in c.items():
                            t["cost"].setdefault(binding, {})[k] = t["cost"].get(binding, {}).get(k, 0) + v
                    for k, v in row["second"].items():
                        t["second"][k] = (t["second"].get(k, []) + v)[:30] if k == "examples" else t["second"].get(k, 0) + v
                print(variant, json.dumps({"cost": t["cost"], "second": {k: v for k, v in t["second"].items() if k != "examples"}}, sort_keys=True), flush=True)
                for e in t["second"]["examples"][:4]:
                    print("   ", json.dumps(e)[:400])
    finally:
        shutil.rmtree(base)
    (HERE / "two_step.json").write_text(json.dumps(total, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    sys.exit(main())
