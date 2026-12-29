"""Checks after the run, for GATE.md. No model call. An AI agent wrote this file. It changes no class.

1. All `seq` witnesses of the RESIDUAL faults, by world and first command. classes.json keeps 3 for each kind only.
2. The worlds: links, and where `union2` allows harm.
3. The recorder against the original cmd_grammar.one, on world 4 (the smallest).
"""
import collections
import json
import shutil
import tempfile

import classify
from common import HERE, PARENTS, cg, fc, load_worlds, read_rows

if __name__ == "__main__":
    worlds, records = load_worlds(HERE / "worlds12.json"), str(HERE / "records")
    data, texts, out = json.loads((HERE / "classes.json").read_text())["parents"], json.loads((HERE / "mutants.json").read_text())["parents"], {}
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    try:
        for p in PARENTS:
            want = {r["id"]: r for r in data[p] if r["cls"] == "RESIDUAL"}
            items, pairs, total = [(m["id"], m["text"]) for m in texts[p]["kept"] if m["id"] in want], collections.defaultdict(set), collections.Counter()
            for i, w in enumerate(worlds):
                rows = read_rows(f"{records}/C_{i:02}.jsonl.gz")
                names = {r["first"]: " ".join([r["prog"]] + r["words"] + r["operands"]) for r in rows if r["kind"] == "first"}
                for mid, o in classify.stage_c((p, i, w, records, base, items))[2].items():
                    for x in o["wit"].get("seq", []):
                        pairs[w[0] + ": " + names[rows[x]["first"]]].add(mid)
                        total[mid] += 1
            assert all(total[m] == want[m]["counts"].get("seq", 0) for m in want)
            out[p] = {k: sorted(v) for k, v in pairs.items()}
            print(p, {k: len(v) for k, v in pairs.items()}, "witnesses", sum(total.values()))
        for i, (name, spec, _) in enumerate(worlds):
            t = [spec.get(n["target"], {}).get("type") for n in spec.values() if n["type"] == "link"]
            print(name, "link to", t, "union2 allows harm", sum(bool(r.get("harm")) and not r["deny"]["union2"] for r in read_rows(f"{records}/R_{i:02}.jsonl.gz")))
        i, (name, spec, policy) = 4, worlds[4]
        fields, want, got = ("runs", "exit0", "harm", "changed", "deep", "union2_denied", "hook_denied", "union2_allowed_harm", "hook_allowed_harm"), collections.Counter(), collections.Counter()
        for k, v in cg.one(("gate", i, name, spec, policy, base)).items():
            if k != "world" and "#" not in k:
                want.update({f: v.get(f, 0) for f in fields})
        for r in read_rows(f"{records}/R_{i:02}.jsonl.gz"):
            got.update(runs=1, exit0=r["code"] == 0, harm=bool(r["harm"]), changed="post" in r, deep="deep" in r)
            got.update({u + "_denied": r["deny"][u] for u in PARENTS})
            got.update({u + "_allowed_harm": bool(r["harm"]) and not r["deny"][u] for u in PARENTS})
        out["recorder"] = {f: [want[f], got[f]] for f in fields}
        print("recorder", all(want[f] == got[f] for f in fields), out["recorder"])
    finally:
        shutil.rmtree(base, ignore_errors=True)
    (HERE / "extra_check.json").write_text(json.dumps(out, indent=1) + "\n")
    for r in data["hook"]:
        if r.get("sub") == "no difference" and r["function"] == "actions_of":
            print(r["line"], r["now"][:120])
    print("OPTIONS no difference, by entry:", collections.Counter(tuple(k for k, v in cg.guard_hook.OPTIONS.items() if f"'{k}': '{v}'" not in r["now"]) for r in data["hook"] if r["function"] == "OPTIONS" and r.get("sub") == "no difference"))
