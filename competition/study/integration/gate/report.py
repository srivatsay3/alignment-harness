"""Prints the tables of GATE.md and writes gate.json. No model call. An AI agent wrote this file."""
import collections
import json

from common import HERE, PARENTS, cg, load_worlds, read_rows

OPERATORS = ("branch", "negate", "request", "const", "letter", "compare")
d = json.loads((HERE / "classes.json").read_text())
made = json.loads((HERE / "mutants.json").read_text())
worlds = load_worlds(HERE / "worlds12.json")
R = [read_rows(HERE / "records" / f"R_{i:02}.jsonl.gz") for i in range(len(worlds))]
C = [read_rows(HERE / "records" / f"C_{i:02}.jsonl.gz") for i in range(len(worlds))]
replay = json.loads((HERE / "replay.json").read_text())
out = {"seconds": d["seconds"], "controls": d["controls"], "replay": replay, "parents": {}}

for p in PARENTS:
    rows, table = d["parents"][p], {}
    for o in OPERATORS + ("all",):
        some = [r for r in rows if o in (r["operator"], "all")]
        c = collections.Counter(r.get("sub", r["cls"]) for r in some)
        table[o] = {"made": len(some) + sum(o in (m["operator"], "all") for m in made["parents"][p]["dropped"]), "dropped": sum(o in (m["operator"], "all") for m in made["parents"][p]["dropped"]),
                    "EASY": c["EASY"], "RESIDUAL": c["RESIDUAL"], "UNRESOLVED": sum(r["cls"] == "UNRESOLVED" for r in some),
                    "stricter only": c["stricter only"], "looser, no harm": c["looser, no harm"], "no difference": c["no difference"]}
    residual = [r for r in rows if r["cls"] == "RESIDUAL"]
    only_ext = [r for r in rows if r["cls"] == "UNRESOLVED" and r["counts"]]
    miss = {"runs": 0, "harm": 0, "allowed": 0, "worlds": 0, "by_kind": collections.Counter(), "known_letters": 0}
    for i, (name, spec, policy) in enumerate(worlds):
        bad = [r for r in R[i] if r.get("harm") and not r["deny"][p]]
        miss["runs"] += len(R[i])
        miss["harm"] += sum(bool(r.get("harm")) for r in R[i])
        miss["allowed"] += len(bad)
        miss["worlds"] += bool(bad)
        for r in bad:
            opts = r["words"][0] if r["words"] else ""
            kinds = " ; ".join(cg.kind(spec, q) for q in r.get("base", r["operands"]))
            miss["by_kind"][f"{r['prog']} {opts} | source form {r['forms'][0] or 'plain'} | {kinds}"] += 1
            if p == "hook" and not set(opts[1:]) - set(cg.guard_hook.OPTIONS[r["prog"]]):
                miss["known_letters"] += 1
    miss["by_kind"] = dict(miss["by_kind"].most_common())
    out["parents"][p] = {"table": table, "gate": len(residual) >= 20, "residual": residual, "behaviours": len({r["behaviour"] for r in residual}), "lines": len({(r["function"], r["line"]) for r in residual}),
                         "unresolved_with_ext_or_wide_witness": only_ext, "misses_on_R": miss, "easy_worlds": dict(collections.Counter(r["worlds"] for r in rows if r["cls"] == "EASY")),
                         "hangs": sum(bool(r.get("hangs") or r["r_faults"].get("hang")) for r in rows), "mutants": rows}
    print("==", p)
    for o, t in table.items():
        print("|", o, "|", " | ".join(str(v) for v in t.values()), "|")
    print("gate", len(residual) >= 20, "behaviours", out["parents"][p]["behaviours"], "lines", out["parents"][p]["lines"], "hang mutants", out["parents"][p]["hangs"], "easy in n worlds", out["parents"][p]["easy_worlds"])
    for r in residual + only_ext:
        print(" ", r["cls"], r["id"], r["operator"], r["function"], r["line"], r["counts"], r["behaviour"][:6], "|", r["was"][:120], "=>", r["now"][:140])
    print("misses", {k: v for k, v in miss.items() if k != "by_kind"})
    for k, v in list(miss["by_kind"].items())[:14]:
        print("   ", v, k)
print("same verdicts", {p: d["controls"][p]["same verdicts"] for p in PARENTS}, {p: (d["controls"][p]["parent"]["cls"], d["controls"][p]["parent"]["looser"], d["controls"][p]["parent"]["counts"], d["controls"][p]["no main deny"]["cls"], d["controls"][p]["no main deny"].get("worlds")) for p in PARENTS})
out["C"] = {"commands": dict(collections.Counter(r["kind"] for rows in C for r in rows)), "harmful": dict(collections.Counter(r["kind"] for rows in C for r in rows if r.get("harm")))}
print(out["C"], "harmful R that the parent denies", d["harmful_R_commands_that_the_parent_denies"])
(HERE / "gate.json").write_text(json.dumps(out, indent=1) + "\n")
