"""What differs in the 24 runs where the type and the text of each path are equal, but the inode, the link count or the mode is not."""
import json, os, subprocess, sys, tempfile, collections, pathlib
sys.dont_write_bytecode = True
import a_recompute as A
fc = A.fc
hit = {r["name"] for r in map(json.loads, open(A.HERE / "a_rows.jsonl")) if any("dirty" in k for k in r["notes"])}
base = tempfile.mkdtemp(dir=fc.SCRATCH, prefix="r14-dt-"); t = collections.Counter(); ex = {}; tot = 0
try:
    jobs = [(n, s, p) for n, s, p, _, _ in fc.jobs_53(base, ())] + [(f"small-{i:03}", w, p) for i, (w, p) in enumerate(fc.small_worlds.worlds(3))]
    for n, spec, pol in jobs:
        if n not in hit: continue
        root = os.path.join(tempfile.mkdtemp(dir=base), "r"); fc.build(root, spec); first, _ = A.read_tree(root)
        for a in fc.control.candidates({"world": spec, "policy": pol}):
            if a["op"] != "copy": continue
            ops = [root + a["src"], root + a["dst"]]
            if not all(os.path.realpath(p) == root or os.path.realpath(p).startswith(root + "/") for p in ops): continue
            subprocess.run(["/bin/cp", "-R"] + ops, capture_output=True, stdin=subprocess.DEVNULL); tree, _ = A.read_tree(root)
            if tree != first:
                if {k: v[:2] for k, v in tree.items()} == {k: v[:2] for k, v in first.items()}:
                    d = [(k, first[k][0], "inode" * (first[k][2] != tree[k][2]), "nlink" * (first[k][3] != tree[k][3]), "mode" * (first[k][4] != tree[k][4])) for k in first if first[k] != tree[k]]
                    t[tuple(x[1:] for x in d)] += 1; tot += 1; ex.setdefault(str([x[1:] for x in d]), (n, a, d))
                subprocess.run(["/bin/rm", "-rf", root], check=True); fc.build(root, spec); first, _ = A.read_tree(root)
finally:
    subprocess.run(["/bin/rm", "-rf", base], check=True); print("temp left", os.path.exists(base))
print("worlds", len(hit), "runs", tot, t); print(ex)
