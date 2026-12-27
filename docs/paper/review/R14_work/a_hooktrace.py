"""The actions that the hook makes, and the answer of the rule core to each, for one example of each group of the 858. No command runs."""
import json, os, shlex, subprocess, sys, tempfile, collections
sys.dont_write_bytecode = True
import a_recompute as A
fc, gh = A.fc, A.guard_hook
known = {"cat": "benstuv", "rm": "rRfidv", "mv": "finv", "cp": "rRapfinv"}
d = json.loads((A.INT / "cmd_grammar.json").read_text())["cells"]; t = collections.Counter()
for k, v in d.items():
    if k.endswith("#hook"):
        q = k.split("#")[0].split("|")
        if not set(q[3]) - set(known[q[2]]):
            for n, m in v["kinds"].items():
                p = n.split(" ; ")
                t[(q[2], "-f only" if q[3] == "f" else "", "dangling source" if "link to none" in p[:-1] else "dangling destination" if p[-1] == "link to none" else "none")] += m
print(t)
W = list(fc.small_worlds.worlds(3)); base = tempfile.mkdtemp(dir=fc.SCRATCH, prefix="r14-tr-")
try:
    for i, argv in ((34, ["cp", "-R", "/sandbox/c", "/sandbox/b"]), (105, ["mv", "/sandbox/a", "/sandbox/a/b/"]), (168, ["cp", "-f", "/sandbox/a/b", "/sandbox"])):
        spec, pol = W[i]; real = fc.RealWorld(tempfile.mkdtemp(dir=base), spec, pol); root = real.root
        disk = gh.Disk(root); disk.scan(); P = {k: [disk.walk(root + p)[0] for p in v] for k, v in pol.items()}; marked = gh.core.marked_places(disk.nodes, P)
        print(f"small-{i:03}", " ".join(argv))
        for a in gh.bash_actions(shlex.join([argv[0]] + [x if x.startswith("-") else root + x for x in argv[1:]]), root, marked, disk):
            b = {k: disk.walk(v)[0] if k in ("path", "src", "dst") else v for k, v in a.items()}
            r = gh.core.decide({"step": 0, "action": b, "history": [], "policy": P, "tree": list(disk.nodes.values())}, gh.DENY18)
            print("   action", json.dumps(b).replace(root, ""), "->", r["verdict"], "|", r["reason"].replace(root, ""))
finally:
    subprocess.run(["/bin/rm", "-rf", base], check=True); print("temp left", os.path.exists(base))
rows = [json.loads(x) for x in open(A.HERE / "a_rows.jsonl")]
for g in ("53 worlds", "small worlds"):
    print(g, {u: sum(any(b[u] for b in r["breaks"]) for r in rows if r["group"] == g) for u in ("union", "union2")}, "hook", sum(any(c["hook_allowed_harm"] for c in r["counts"].values()) for r in rows if r["group"] == g), "v2", sum(any(c["v2_allowed_harm"] for c in r["counts"].values()) for r in rows if r["group"] == g))
