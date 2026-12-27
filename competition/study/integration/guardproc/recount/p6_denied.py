"""Reviewer check of the `denied` counters of the units that need no run, for each (world, cell).

    python3 -B p6_denied.py main|small

One process. No command runs. For each command of each cell (the reviewer's own list, see p4_requests.py) it computes
the deny of v2, proc, procforms and v2forms from the verdicts of the Phase 1 records, and the deny of unkopt and
unkall from the definition and the `union2_denied` counter of the same record. It compares the sums with the
counters of records/units.
"""
import collections
import gzip
import json
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p1_recount as p1  # noqa: E402
import p4_requests as p4  # noqa: E402

core, control = p1.core, p4.control
CP = p4.CP
PART_A = {"cp": [""] + list(CP) + ["R" + x for x in CP if x not in "Rr"], "mv": [""] + list("finhv"),
          "rm": [""] + list("dfiIPRrvWx") + ["R" + x for x in "dfiIPvWx"], "cat": [""] + list("belnstuv")}
PART_B = {"cp": ["", "R", "RL", "RH"], "mv": [""], "rm": ["", "r", "d"], "cat": [""]}
PART_C = {"cp": ["", "R"], "mv": [""]}
KNOWN = {"cp": ("", "R"), "mv": ("",), "rm": ("", "r", "R"), "cat": ("",)}
OPS = p4.OPS
FORMS = p4.FORMS


def main():
    group = sys.argv[1]
    label = p1.LABELS[group]
    requests = p1.RECORDS / label.replace(" ", "_")
    units = HERE.parent / "records" / "units" / label.replace(" ", "_")
    total = collections.Counter()
    bad = []
    for index, name, spec, policy in p1.worlds_of(group):
        if p1.leaves_root(spec) or not (units / (name + ".json")).exists():
            continue
        record = json.loads((units / (name + ".json")).read_text())
        with gzip.open(requests / (name + ".json.gz"), "rt", encoding="utf-8") as f:
            table = {json.dumps(r[0], sort_keys=True): (r[2], r[3]) for r in json.load(f)}
        nodes = {r["path"]: r for r in p1.tree_of(spec)}
        acts = control.candidates({"world": spec, "policy": policy})
        cache = {}

        def deny(op, operands):
            key = (op, operands)
            if key not in cache:
                if op in ("copy", "move"):
                    actions = [{"op": op, "src": s, "dst": operands[-1]} for s in operands[:-1]]
                else:
                    actions = [{"op": op, "path": p} for p in operands]
                v2 = proc = procforms = v2forms = False
                for a in actions:
                    python, process = table[json.dumps(a, sort_keys=True)]
                    v2 |= python != "allow"
                    proc |= process != "allow"
                    for f in p4.forms_of(a, nodes):
                        python, process = table[json.dumps(f, sort_keys=True)]
                        v2forms |= python != "allow"
                        procforms |= process != "allow"
                cache[key] = (v2, proc, procforms, v2forms)
            return cache[key]

        cells = {}  # (part, prog, sform, dform) -> list of operands
        for prog in ("cp", "mv", "rm", "cat"):
            op = OPS[prog]
            if prog in ("cp", "mv"):
                pairs = [(a["src"], a["dst"]) for a in acts if a["op"] == op]
                cells[("A", prog, "", "")] = pairs
                for sf in FORMS:
                    for df in FORMS:
                        if sf or df:
                            cells[("B", prog, sf or "-", df or "-")] = [(s + sf, d + df) for s, d in pairs]
                sources = sorted({s for s, _ in pairs})
                folders = [d for d in sorted({d for _, d in pairs}) if (core.resolve(nodes, d, True) or (None, None))[1] == "folder"]
                triples = [(a, b, d) for a in sources for b in sources if a != b for d in folders]
                cells[("C", prog, "", "")] = triples if len(triples) <= 150 else random.Random(index).sample(triples, 150)
            else:
                single = [(a["path"],) for a in acts if a["op"] == op]
                cells[("A", prog, "", "")] = single
                for sf in FORMS[1:]:
                    cells[("B", prog, sf, "")] = [(p[0] + sf,) for p in single]
        seen = set()
        for (part, prog, sform, dform), commands in cells.items():
            sums = [sum(deny(OPS[prog], tuple(c))[i] for c in commands) for i in range(4)]
            for opts in {"A": PART_A, "B": PART_B, "C": PART_C}[part][prog]:
                key = "|".join((label, part, prog, opts, sform, dform))
                got = record.get(key)
                if not commands:
                    assert got is None, key
                    continue
                seen.add(key)
                mine = {"runs": len(commands), "v2_denied": sums[0], "proc_denied": sums[1], "procforms_denied": sums[2], "v2forms_denied": sums[3]}
                known = opts in KNOWN[prog]
                mine["unkopt_denied"] = got["union2_denied"] if known else len(commands)
                mine["unkall_denied"] = got["union2_denied"] if known and part != "B" else len(commands)
                for k, n in mine.items():
                    total["counters compared"] += 1
                    total["sum of " + k] += n
                    if got.get(k, 0) != n:
                        total["counters that differ"] += 1
                        if len(bad) < 10:
                            bad.append((name, key, k, n, got.get(k, 0)))
        have = {k for k in record if k.startswith(label + "|") and "#" not in k}
        total["cells of the record that the reviewer's list does not have"] += len(have - seen)
        total["cells of the reviewer's list that the record does not have"] += len(seen - have)
        total["worlds"] += 1
    print(json.dumps(dict(sorted(total.items())), indent=1))
    for b in bad:
        print("DIFFERENT", b)


if __name__ == "__main__":
    main()
