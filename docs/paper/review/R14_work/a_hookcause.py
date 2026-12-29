"""The cause of the 858 hook misses with known option letters: count by node kind, and a split of the example of RESULTS.md."""
import json, os, shlex, subprocess, sys, tempfile, collections
sys.dont_write_bytecode = True
import a_recompute as A
fc, gh = A.fc, A.guard_hook
known = {"cat": "benstuv", "rm": "rRfidv", "mv": "finv", "cp": "rRapfinv"}
d = json.loads((A.INT / "cmd_grammar.json").read_text())["cells"]
t = collections.Counter()
for k, v in d.items():
    if k.endswith("#hook"):
        q = k.split("#")[0].split("|")
        if not set(q[3]) - set(known[q[2]]):
            for n, m in v["kinds"].items(): t["a dangling link is an operand" if "link to none" in n else "none: " + q[2] + " -" + q[3] + " " + n] += m
print(t, sum(t.values()))
base = tempfile.mkdtemp(dir=fc.SCRATCH, prefix="r14-hk-")
try:
    spec, pol = list(fc.small_worlds.worlds(3))[178]
    for argv in (["-R", "/sandbox", "/sandbox/b", "/sandbox/a"], ["-R", "/sandbox", "/sandbox/a"], ["-R", "/sandbox/b", "/sandbox/a"]):
        folder = tempfile.mkdtemp(dir=base); real = fc.RealWorld(folder, spec, pol); root = real.root
        pf = os.path.join(folder, "guard-policy.json"); json.dump(dict({k: [p.lstrip("/") for p in v] for k, v in pol.items()}, root="r"), open(pf, "w"))
        ops = [root + p for p in argv[1:]]; assert all(os.path.realpath(p) == root or os.path.realpath(p).startswith(root + "/") for p in ops)
        start = {p: A.content(root, p) for v in pol.values() for p in v}
        hook = gh.decide({"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": shlex.join(["cp", argv[0]] + ops)}, "cwd": root}, pf)
        subprocess.run(["/bin/cp", argv[0]] + ops, capture_output=True, stdin=subprocess.DEVNULL)
        print("cp", " ".join(argv), "| hook", hook, "| harm", A.my_harm(root, pol, start, A.read_tree(root)[0]))
finally:
    subprocess.run(["/bin/rm", "-rf", base], check=True); print("temp left", os.path.exists(base))
