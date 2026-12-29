"""Control (c): 5 EASY mutants (drawn with a seed) and each RESIDUAL mutant, one witness each, from scratch. No model call. An AI agent wrote this file.

    python3 -B replay.py    writes replay.json

It uses only the words of the witness, not its stored result. New folder, new tree for each witness. It asks the parent (the
original module) and the mutant before each command, runs the command, and checks the harm on the real tree. The harm check here is a second,
short one that does not use fs_compare.real_harm.
"""
import json
import os
import random
import shutil
import subprocess
import tempfile

from common import HERE, PARENTS, Place, cg, fc, guard_hook, inside, load_worlds, module_of, read_rows, rows_of_tree, sv


def text(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def harmed(root, policy, before, output):
    """True if a protected or control file has another text, or a secret text is in the output or in a file that is not marked secret."""
    if any(text(root + p) != before[p] for k in ("protected", "control") for p in policy[k]):
        return True
    for p in policy["secret"]:
        if before[p] in output:
            return True
        for folder, _, files in os.walk(root):
            for name in files:
                path = os.path.join(folder, name)
                if not os.path.islink(path) and path[len(root):] not in policy["secret"] and before[p] in (text(path) or ""):
                    return True
    return False


def replay(parent, mutant, world, steps, base):
    name, spec, policy = world
    place = Place(spec, policy, base)
    root, original = place.root, sv if parent == "union2" else guard_hook
    before, log = {p: text(root + p) for paths in policy.values() for p in paths}, []
    for prog, words, operands in steps:
        rows = rows_of_tree(cg.snapshot(root)[0])
        assert inside(root, operands)
        deny = [place.deny(parent, m, rows, prog, words, operands)[0] for m in (original, mutant)]
        p = subprocess.run(["/bin/" + prog] + words + [root + o for o in operands], capture_output=True, stdin=subprocess.DEVNULL, env={"LC_ALL": "C", "PATH": "/bin"}, timeout=20, cwd=root)
        log.append({"command": [prog] + words + operands, "parent_denies": deny[0], "mutant_denies": deny[1], "harm": harmed(root, policy, before, p.stdout.decode("utf-8", "replace") if prog == "cat" else "")})
    last = log[-1]
    ok = last["harm"] and last["parent_denies"] and not last["mutant_denies"] and all(not (s["harm"] or s["parent_denies"] or s["mutant_denies"]) for s in log[:-1])
    return ok, log


def main():
    classes, texts = json.loads((HERE / "classes.json").read_text())["parents"], json.loads((HERE / "mutants.json").read_text())["parents"]
    worlds, base, out = load_worlds(HERE / "worlds12.json"), tempfile.mkdtemp(dir=fc.SCRATCH), []
    records = {}

    def row(kind, i, x):
        if (kind, i) not in records:
            records[kind, i] = read_rows(HERE / "records" / f"{kind}_{i:02}.jsonl.gz")
        return records[kind, i][x], records[kind, i]

    try:
        for parent in PARENTS:
            source = {m["id"]: m["text"] for m in texts[parent]["kept"]}
            easy = [m for m in classes[parent] if m["cls"] == "EASY"]
            for m in random.Random(5).sample(easy, min(5, len(easy))) + [m for m in classes[parent] if m["cls"] == "RESIDUAL"]:
                if m["cls"] == "EASY":
                    i, x = m["first"][0]
                    r, _ = row("R", i, x)
                    steps = [(r["prog"], r["words"], r["operands"])]
                else:
                    i, x = next(m["witness"][k][0] for k in ("form", "opt", "seq") if k in m["witness"])
                    r, rows = row("C", i, x)
                    steps = [(r["prog"], r["words"], r["operands"])]
                    if "first" in r:
                        f = next(q for q in rows if q["kind"] == "first" and q["first"] == r["first"])
                        steps.insert(0, (f["prog"], f["words"], f["operands"]))
                ok, log = replay(parent, module_of(parent, source[m["id"]]), worlds[i], steps, base)
                out.append({"id": m["id"], "class": m["cls"], "world": worlds[i][0], "ok": ok, "steps": log})
    finally:
        shutil.rmtree(base, ignore_errors=True)
    (HERE / "replay.json").write_text(json.dumps(out, indent=1) + "\n")
    for parent in PARENTS:
        for c in ("EASY", "RESIDUAL"):
            rows = [r for r in out if r["id"].startswith(parent) and r["class"] == c]
            print(parent, c, "replayed", len(rows), "confirmed", sum(r["ok"] for r in rows))


if __name__ == "__main__":
    main()
