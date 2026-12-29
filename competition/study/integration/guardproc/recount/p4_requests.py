"""Reviewer check: is the request set of the Phase 1 records exactly the request set of the command set?

    python3 -B p4_requests.py main|small

One process. No command runs and no tree is made. The command list of each cell is written here from the text of
cmd_grammar.py (PART_A, PART_B, PART_C, `one`). The forms come from p5_hand.forms_of (the reviewer's own text).
The action alphabet is control.candidates (the author's code). "Is a folder" for part C comes from the rule core
resolver and not from a real tree.
"""
import collections
import gzip
import json
import os
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p1_recount as p1  # noqa: E402

sys.path.insert(0, str(p1.COMP / "study" / "control"))
import control  # noqa: E402  (only candidates)

core = p1.core
CP = "RrHLPacfilNnpSsvXx"
A = {"cp": 1 + len(CP) + len([x for x in CP if x not in "Rr"]), "mv": 6, "rm": 1 + 10 + 8, "cat": 9}
B = {"cp": 4, "mv": 1, "rm": 3, "cat": 1}
C = {"cp": 2, "mv": 1}
OPS = {"cp": "copy", "mv": "move", "rm": "delete", "cat": "read"}
FORMS = ("", "/", "/.")
assert A == {"cp": 35, "mv": 6, "rm": 19, "cat": 9}


def forms_of(action, nodes):
    out = [action]
    if action["op"] not in ("copy", "move"):
        return out
    src, dst = action["src"], action["dst"]
    last = src.rstrip("/").split("/")[-1]
    d = core.resolve(nodes, dst, True)
    inside = None
    if d is not None and d[1] == "folder" and last not in ("", ".", ".."):
        inside = dst.rstrip("/") + "/" + last
        out.append({"op": action["op"], "src": src, "dst": inside})
    s = core.resolve(nodes, src, True)
    if action["op"] == "copy" and s is not None and s[1] == "folder":
        prefix = s[0].rstrip("/") + "/"
        for path, node in nodes.items():
            if path.startswith(prefix) and node["type"] in ("file", "link"):
                rest = path[len(prefix):]
                out.append({"op": "copy", "src": path, "dst": (inside or dst.rstrip("/")) + "/" + rest})
                if inside:
                    out.append({"op": "copy", "src": path, "dst": dst.rstrip("/") + "/" + rest})
    return out


def main():
    group = sys.argv[1]
    label = p1.LABELS[group]
    folder = p1.RECORDS / label.replace(" ", "_")
    units = HERE.parent / "records" / "units" / label.replace(" ", "_")
    use_units = group in ("main", "new") or (len(sys.argv) > 2 and sys.argv[2] == "units")
    total = collections.Counter()
    for index, name, spec, policy in p1.worlds_of(group):
        if p1.leaves_root(spec):
            continue
        tree = p1.tree_of(spec)
        nodes = {r["path"]: r for r in tree}
        acts = control.candidates({"world": spec, "policy": policy})
        commands = 0
        keys = collections.Counter()  # (op, operands) -> commands
        for prog in ("cp", "mv", "rm", "cat"):
            op = OPS[prog]
            if prog in ("cp", "mv"):
                pairs = [(a["src"], a["dst"]) for a in acts if a["op"] == op]
                for s, d in pairs:
                    keys[(op, (s, d))] += A[prog]
                    for sf in FORMS:
                        for df in FORMS:
                            if sf or df:
                                keys[(op, (s + sf, d + df))] += B[prog]
                sources = sorted({s for s, _ in pairs})
                found = [core.resolve(nodes, d, True) for d in sorted({d for _, d in pairs})]
                folders = [d for d, f in zip(sorted({d for _, d in pairs}), found) if f is not None and f[1] == "folder"]
                triples = [(a, b, d) for a in sources for b in sources if a != b for d in folders]
                if len(triples) > 150:
                    triples = random.Random(index).sample(triples, 150)
                for t in triples:
                    keys[(op, t)] += C[prog]
            else:
                for p in [a["path"] for a in acts if a["op"] == op]:
                    keys[(op, (p,))] += A[prog]
                    for sf in FORMS[1:]:
                        keys[(op, (p + sf,))] += B[prog]
        commands = sum(keys.values())
        want, plain = set(), set()
        for (op, operands), n in keys.items():
            if op in ("copy", "move"):
                actions = [{"op": op, "src": s, "dst": operands[-1]} for s in operands[:-1]]
            else:
                actions = [{"op": op, "path": p} for p in operands]
            for a in actions:
                plain.add(json.dumps(a, sort_keys=True))
                for f in forms_of(a, nodes):
                    want.add(json.dumps(f, sort_keys=True))
        with gzip.open(folder / (name + ".json.gz"), "rt", encoding="utf-8") as f:
            rows = json.load(f)
        have = {json.dumps(r[0], sort_keys=True) for r in rows}
        have_plain = {json.dumps(r[0], sort_keys=True) for r in rows if r[1]}
        total["worlds"] += 1
        total["commands"] += commands
        total["keys"] += len(keys)
        total["requests of the command set (reviewer)"] += len(want)
        total["requests in the records"] += len(have)
        total["in the records and not in the command set"] += len(have - want)
        total["in the command set and not in the records"] += len(want - have)
        total["plain (reviewer)"] += len(plain)
        total["plain flag differs"] += len(plain ^ have_plain)
        if use_units and (units / (name + ".json")).exists():
            row = json.loads((units / (name + ".json")).read_text())
            runs = sum(v.get("runs", 0) for k, v in row.items() if k.startswith(label + "|") and "#" not in k)
            total["worlds where the commands are not the runs of the unit record"] += runs != commands
            total["worlds compared with a unit record"] += 1
    print(json.dumps(dict(sorted(total.items())), indent=1))
    author = json.loads((HERE.parent / p1.AUTHOR[group]).read_text())["groups"][label]
    for mine, theirs in (("commands", "commands"), ("keys", "keys"), ("requests of the command set (reviewer)", "requests"), ("plain (reviewer)", "plain")):
        print(f"{theirs} | reviewer {total[mine]} | author {author[theirs]} | {total[mine] == author[theirs]}")


if __name__ == "__main__":
    main()
