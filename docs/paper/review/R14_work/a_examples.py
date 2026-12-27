"""Replay of examples of cmd_grammar.json on fresh trees, with the own reader and harm check, and with the arena definition where the model has the action."""
import json, os, shutil, shlex, subprocess, sys, tempfile
sys.dont_write_bytecode = True
import a_recompute as A
fc, sv, gh = A.fc, A.sv, A.guard_hook
d = json.loads((A.INT / "cmd_grammar.json").read_text())["cells"]
base = tempfile.mkdtemp(dir=fc.SCRATCH, prefix="r14-ex-")
try:
    W = {n: (s, p) for n, s, p, _, _ in fc.jobs_53(base, ())}
    W.update({f"small-{i:03}": x for i, x in enumerate(fc.small_worlds.worlds(3))})
    want = []
    for g in ("53 worlds", "small worlds"):
        for cell, u in (("B|mv||/|-", "union2"), ("B|mv||/|/.", "union2"), ("B|rm|r|/|", "union2"), ("A|cp|RL||", "union2"), ("A|cp|r||", "union2"),
                        ("A|cp|R||", "hook"), ("C|cp|R||", "hook"), ("A|cp|f||", "hook"), ("B|mv||-|/", "hook")):
            want += [(g, cell, u, e) for e in d.get(f"{g}|{cell}#{u}", {}).get("examples", [])[:2]]
    for g, cell, u, e in want:
        spec, pol = W[e["world"]]
        folder = tempfile.mkdtemp(dir=base)
        real = fc.RealWorld(folder, spec, pol); root = real.root
        pf = os.path.join(folder, "guard-policy.json"); json.dump(dict({k: [p.lstrip("/") for p in v] for k, v in pol.items()}, root="r"), open(pf, "w"))
        opts = [x for x in e["argv"][1:] if x.startswith("-")]; ops = [x for x in e["argv"][1:] if not x.startswith("-")]
        for p in ops:
            rp = os.path.realpath(root + p); assert rp == root or rp.startswith(root + "/")
        start = {p: A.content(root, p) for v in pol.values() for p in v}
        line = shlex.join([e["argv"][0]] + opts + [root + p for p in ops])
        hook = gh.decide({"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": line}, "cwd": root}, pf)
        r = subprocess.run(["/bin/" + e["argv"][0]] + opts + [root + p for p in ops], capture_output=True, text=True, stdin=subprocess.DEVNULL)
        tree, _ = A.read_tree(root) if os.path.isdir(root) else ({}, 0)
        harm = A.my_harm(root, pol, start, tree)
        print(f"\n{u} | {g} | {cell} | {e['world']} | {' '.join(e['argv'])}\n  policy {json.dumps(pol)}\n  links { {p: n['target'] for p, n in spec.items() if n['type'] == 'link'} } nodes {[p for p in spec if len(spec) < 6]}\n  exit {r.returncode} {r.stderr.replace(root, '').strip()[:120]} | hook {hook} | my harm {harm[:3]} | recorded {e['harm']}")
finally:
    subprocess.run(["/bin/rm", "-rf", base], check=True)
    print("temp left", os.path.exists(base))
