"""Details for the report R26. It reads JSON files only. No command runs.

    python3 -B x_details.py

1. The 40 pairs of `x_runs.py`: how many pairs have a counter under test that is not 0.
2. The exact count of harmful commands of each verdict pattern in the 40 pairs (from x_runs.jsonl), against the limits
   that `x_verdicts.py` computed with no run. One example command of each class.
3. Each (world, cell) pair of the records: the limits of `denyall_denied_ok` that follow from `runs`, `exit0`, `harm`.
"""
import collections
import json
import pathlib

import common as c

S = pathlib.Path(c.SCRATCH)
runs = json.loads((S / "x_runs.json").read_text())
rows = [json.loads(line) for line in open(S / "x_runs.jsonl")]
print("pairs", len(runs["pairs"]), "commands", len(rows), "worlds", len({p["world"] for p in runs["pairs"]}), "cells", len({p["cell"].split("|", 1)[1] for p in runs["pairs"]}))
for f in ("harm", "exit0", "deep", "strictplain_allowed_harm", "v2forms_allowed_harm", "denyall_denied_ok", "strictplain_denied_ok", "v2forms_denied_ok"):
    print(f"  pairs with {f} > 0: {sum(p[f] > 0 for p in runs['pairs'])}   sum {sum(p[f] for p in runs['pairs'])}")
print("  by group:", dict(collections.Counter(p["group"] for p in runs["pairs"])), "| by stratum:", dict(collections.Counter(p["stratum"] for p in runs["pairs"])))
print("  commands by group:", {g: sum(p["runs"] for p in runs["pairs"] if p["group"] == g) for g in ("53 worlds", "small worlds", "new worlds")})
print("  pairs in a world of sleep_worlds.txt:", sum(p["world"] in "small-024 small-025 small-026 small-033 small-034 small-035 small-036 small-037".split() for p in runs["pairs"]))
print("  pairs with a tree outside:", sum(p["tree_outside"] for p in runs["pairs"]))
ver = {}
for label in ("405", "new12"):
    ver.update(json.loads((S / f"x_verdicts_{label}.json").read_text())["per_world"])
exact = collections.Counter()
by_pair = collections.defaultdict(collections.Counter)
examples = {}
NAMES = {"0000": "union2 allows", "0001": "only the two parts together deny", "0011": "only the forms deny", "0101": "only the changed core denies",
         "0111": "each single part denies (v2 allows)", "1111": "v2 denies"}
for r in rows:
    p = "".join(str(r[u]) for u in ("v2", "strictplain", "v2forms", "union2"))
    assert p in NAMES and r["denyall"] == 1
    by_pair[(r["world"], r["cell"])]["n" + p] += 1
    if r["harm"]:
        by_pair[(r["world"], r["cell"])]["h" + p] += 1
        exact[p] += 1
        examples.setdefault(p, (r["world"], " ".join(r["argv"]), "exit0" if r["exit0"] else "exit code not 0"))
inside = fixed = 0
lo_sum = hi_sum = 0
for (world, cell), cnt in by_pair.items():
    v = ver[world][cell]
    inside += v["lo"] <= cnt["h0001"] <= v["hi"]
    fixed += v["lo"] == v["hi"]
    lo_sum += v["lo"]
    hi_sum += v["hi"]
    for p in NAMES:
        assert cnt["n" + p] == v.get("p" + p, 0), (world, cell, p)
print("harmful commands of the 40 pairs by pattern:", {NAMES[p]: exact[p] for p in NAMES}, "sum", sum(exact.values()))
print("  the exact count of pattern 0001 is in the limits of the pair:", inside, "of", len(by_pair), "| pairs with a fixed count:", fixed, "| sum of the limits:", lo_sum, "to", hi_sum)
print("  four classes in the 40 pairs: both single parts allow", exact["0000"] + exact["0001"], "| only the forms deny", exact["0011"], "| only the changed core denies", exact["0101"],
      "| both deny", exact["0111"] + exact["1111"])
for p in NAMES:
    print("  example", NAMES[p], ":", examples.get(p))
t = collections.Counter()
for g in ("53_worlds", "small_worlds", "new_worlds"):
    for path in sorted((c.RECORDS / "factorial" / g).glob("*.json")):
        d = json.loads(path.read_text())
        for k, v in d.items():
            if "|" in k and "#" not in k:
                t["pairs"] += 1
                ok = max(0, v["exit0"] - v["harm"]) <= v.get("denyall_denied_ok", 0) <= min(v["exit0"], v["runs"] - v["harm"])
                t["denyall_denied_ok_in_its_limits"] += ok
                t["denyall_denied_ok_is_exit0"] += v.get("denyall_denied_ok", 0) == v["exit0"]
                t["exit0_with_harm"] += v["exit0"] - v.get("denyall_denied_ok", 0)
print(dict(t))
for label in ("405", "new12"):
    d = json.loads((S / f"x_verdicts_{label}.json").read_text())
    k = d["classes"]
    print(label, "| only together:", k["lo_h0001_only_union2_denies"], "to", k["hi_h0001_only_union2_denies"],
          "| both single parts allow:", k["lo_both_single_parts_allow"], "to", k["hi_both_single_parts_allow"],
          "| only the forms deny:", k["hi_only_the_forms_deny"], "to", k["lo_only_the_forms_deny"],
          "| only the changed core denies:", k["hi_only_the_changed_core_denies"], "to", k["lo_only_the_changed_core_denies"],
          "| both deny:", k["lo_both_deny"], "to", k["hi_both_deny"], "| pairs with no fixed count", k["pairs_with_no_fixed_count"], "of", d["counts"]["world_cell_pairs_mine"],
          "| commands of pattern 0001 in them", k["commands_p0001_in_pairs_with_no_fixed_count"], "| commands by pattern", {p: k["commands_p" + p] for p in NAMES})
