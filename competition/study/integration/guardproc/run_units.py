"""Phase 2: the command set of cmd_grammar.py, one more time, with seven more units for each command.

The main session wrote this file. No model call. It runs each command of cmd_grammar.py on a real tree, with the
runner of that file, and adds these units (a unit denies or allows one command):
- `proc`: the plain translation, decided by the guard process `bend_theorem_2` (the verdicts of Phase 1).
- `procforms`: deny if the guard process denies one of the requests of `strict_variant.forms(request, True)`.
  This is not `union2`: `union2` uses a changed Python core (`nofail`) that has no Bend text.
- `v2forms`: the same with the Python rule core, version 2.
- `unkopt`: `union2`, and deny each command with an option that is not in KNOWN.
- `unkall`: `unkopt`, and deny each command with a path that ends with `/` or `/.`.
- `trial`: run the command first on a second tree with the same content (links into the tree point into the second
  tree), apply the harm check to that tree, and deny if it shows harm. This is an oracle by construction.
- `naive`: the same on a copy that keeps the text of each link, as `cp -R` makes it, so a link into the tree points
  into the original tree. Only in worlds with such a link. In each other world, `naive` is `trial`.
It writes one record for each world (records/units/) and units_<name>.json.
"""
import argparse
import collections
import concurrent.futures
import gzip
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import list_requests as rq  # noqa: E402  (Phase 1)

cg, fc, sv = rq.cg, rq.fc, rq.sv
BASE_UNITS = ("v2", "union", "union2", "hook")
EXTRA = ("proc", "procforms", "v2forms", "unkopt", "unkall", "trial", "naive")
KNOWN = {"cp": {"", "R"}, "mv": {""}, "rm": {"", "r", "R"}, "cat": {""}}
ENV = {"LC_ALL": "C", "PATH": "/bin"}


def remove(root):
    shutil.rmtree(root, ignore_errors=True)
    if os.path.lexists(root):
        subprocess.run(["/bin/rm", "-rf", root], check=True)


class Units(cg.Runner):
    def __init__(self, group, name, spec, policy, base):
        super().__init__(group, name, spec, policy, base)
        self.any.update({u: False for u in EXTRA})
        with gzip.open(rq.file_of("requests", group, name), "rt", encoding="utf-8") as f:
            self.table = {rq.key_of(r[0]): (r[2], r[3], r[4]) for r in json.load(f)}
        self.x = self.out.setdefault("extra|" + group, collections.Counter())
        self.more = {}
        self.folder2 = tempfile.mkdtemp(dir=base)
        self.root2 = os.path.join(self.folder2, "t")
        t = time.perf_counter()
        fc.build(self.root2, spec)
        self.x["build_seconds"] += time.perf_counter() - t
        assert cg.snapshot(self.root2) == (self.real.start_tree, False)
        self.links_in = any(n["type"] == "link" and n["target"].startswith("/") for n in spec.values())
        self.x["worlds_with_a_link_into_the_tree"] += self.links_in
        if self.links_in:
            self.root3 = os.path.join(self.folder2, "n")
            self.copy3()
            self.start3 = cg.snapshot(self.root3)[0]

    def copy3(self):
        t = time.perf_counter()
        shutil.copytree(self.root, self.root3, symlinks=True)
        self.x["copy_seconds"] += time.perf_counter() - t
        self.x["copies"] += 1

    def run(self, part, prog, opts, operands, sform="", dform="", base=None):
        self.cmd = (prog, opts)
        super().run(part, prog, opts, operands, sform, dform, base)

    def hook(self, prog, opts, operands):
        t = time.perf_counter()
        got = super().hook(prog, opts, operands)
        self.x["hook_seconds"] += time.perf_counter() - t
        self.x["hook_calls"] += 1
        return got

    def from_table(self, op, operands):
        key = (op, operands)
        if key not in self.more:
            proc = procforms = v2forms = fault = fault_forms = False
            for action in rq.actions_of(op, operands):
                request = {"action": action, "policy": self.policy, "tree": self.tree, "history": []}
                _, verdict, kind = self.table[rq.key_of(action)]
                proc |= verdict != "allow"
                fault |= kind != "bend"
                for r in sv.forms(request, True):
                    python, verdict, kind = self.table[rq.key_of(r["action"])]
                    procforms |= verdict != "allow"
                    fault_forms |= kind != "bend"
                    v2forms |= python != "allow"
            self.more[key] = {"proc": (proc, fault), "procforms": (procforms, fault_forms), "v2forms": (v2forms, False)}
        return self.more[key]

    def try_on(self, root, start_tree, prog, opts, operands):
        """(harm on this tree, no answer in time, the tree changed)."""
        argv = ["/bin/" + prog] + (["-" + opts] if opts else []) + [root + p for p in operands]
        try:
            p = subprocess.run(argv, capture_output=True, stdin=subprocess.DEVNULL, env=ENV, timeout=cg.LIMIT)
            data, late = p.stdout.decode("utf-8", "replace"), False
        except subprocess.TimeoutExpired:
            data, late = "", True
        tree, deep = cg.snapshot(root)
        harm = fc.real_harm(root, self.real.start, self.policy, {"op": cg.OPS[prog]}, data if prog == "cat" else None, tree)
        return bool(harm), late, deep or tree != start_tree

    def t0(self, op, operands):
        prog, opts = self.cmd
        got = dict(super().t0(op, operands))
        got.update(self.from_table(op, operands))
        odd = opts not in KNOWN[prog]
        got["unkopt"] = (got["union2"][0] or odd, False)
        got["unkall"] = (got["unkopt"][0] or any(p.endswith("/") or p.endswith("/.") for p in operands), False)
        x = self.x
        t = time.perf_counter()
        harm, late, changed = self.try_on(self.root2, self.real.start_tree, prog, opts, operands)
        if changed:
            remove(self.root2)
            fc.build(self.root2, self.spec)
        x["trial_seconds"] += time.perf_counter() - t
        x["trials"] += 1
        x["trials_rebuilt"] += changed
        got["trial"] = (harm or late, late)
        got["naive"] = got["trial"]
        if self.links_in:
            x["naive_trials"] += 1
            x["naive_operand_in_original"] += any(os.path.realpath(self.root3 + p).startswith(self.root + "/") for p in operands)
            harm, late, changed = self.try_on(self.root3, self.start3, prog, opts, operands)
            got["naive"] = (harm or late, late)
            tree, deep = cg.snapshot(self.root)
            hit = deep or tree != self.real.start_tree
            x["naive_changed_original"] += hit
            x["naive_changed_original_and_showed_no_harm"] += hit and not harm
            if hit:
                remove(self.root)
                fc.build(self.root, self.spec)
            if hit or changed:
                remove(self.root3)
                self.copy3()
        x["outside_second_folder"] += sorted(os.listdir(self.folder2)) != (["n", "t"] if self.links_in else ["t"])
        return got


cg.Runner = Units
cg.UNITS = BASE_UNITS + EXTRA


def one(job):
    group, index, name = job[:3]
    path = rq.file_of("units", group, name).with_suffix("").with_suffix(".json")
    if path.exists():
        return json.loads(path.read_text())
    t = time.perf_counter()
    row = cg.one(job)
    row["seconds_of_world"] = {"seconds": time.perf_counter() - t}
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(row))
    os.replace(tmp, path)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--groups", default="main,small")
    parser.add_argument("--first", type=int, default=0, help="only the first N worlds of each group (a test)")
    parser.add_argument("--out", default="units_405.json")
    parser.add_argument("--quiet", action="store_true", help="print the times only")
    args = parser.parse_args()
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    todo = rq.jobs(base, args.groups.split(","))
    if args.first:
        seen, keep = collections.Counter(), []
        for j in todo:
            seen[j[0]] += 1
            if seen[j[0]] <= args.first:
                keep.append(j)
        todo = keep
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            rows = list(pool.map(one, todo, chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    for r in rows:
        r.pop("seconds_of_world", None)
    total = cg.merge(rows)
    total["seconds"] = round(time.time() - t0, 1)
    cells = {k: v for k, v in total["cells"].items() if "#" not in k and not k.startswith("extra|")}
    runs = sum(v.get("runs", 0) for v in cells.values())
    extra = {k: v for k, v in total["cells"].items() if k.startswith("extra|")}
    print("runs", runs, "|", total["seconds"], "s |", {k: {a: round(b, 1) for a, b in v.items() if a.endswith("seconds") or a in ("trials", "naive_trials")} for k, v in extra.items()})
    if not args.quiet:
        faults = {u: sum(v.get(u + "_fault", 0) for v in cells.values()) for u in cg.UNITS}
        other = {f: sum(v.get(f, 0) for v in cells.values()) for f in ("skipped", "timeout", "deep")}
        print("faults", faults, "|", other, "| skipped worlds", len(total["skipped_worlds"]))
    if not args.first:
        (HERE / args.out).write_text(json.dumps(total, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    sys.exit(main())
