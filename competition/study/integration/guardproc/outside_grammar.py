"""Harmful commands outside the grammar that `union2` allows, from the stored rows of the gate study. No command runs.

The gate study (`../gate/`, 12 new worlds) stored one row for each command of its confirmer C. Three families of C have a
form that the command grammar does not have: `ext` (`//` or `/./` inside a path, `x/../x`, a changed letter case), `form`
(two changed path forms) and `opt` (option words in a different position). This script counts the harmful rows of each
family and those that `union2` does not deny. An AI reader found the counts (docs/paper/review/R24_next_steps.md), and
this file counts them again. An AI agent wrote it on 2026-12-27. It writes outside_grammar.json.
"""
import collections
import glob
import gzip
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
out = {"families": {}, "worlds": 0}
harm, allow, worlds = collections.Counter(), collections.Counter(), collections.defaultdict(set)
case = case_other = 0
example = None
for path in sorted(glob.glob(str(HERE.parent / "gate" / "records" / "C_*.jsonl.gz"))):
    out["worlds"] += 1
    with gzip.open(path, "rt", encoding="utf-8") as f:
        rows = [json.loads(line) for line in f]
    first = {r["first"]: r["deny"]["union2"] for r in rows if r["kind"] == "first"}
    for r in rows:
        kind = r["kind"]
        if kind == "first" or not r["harm"]:
            continue
        if kind == "seq":
            kind = "seq_first_denied" if first[r["first"]] else "seq_first_allowed"
        harm[kind] += 1
        if r["deny"]["union2"]:
            continue
        allow[kind] += 1
        worlds[kind].add(path)
        if kind == "ext" and any(o != o.lower() for o in r["operands"]):
            case += 1
            known = any(o.endswith("/") or o.endswith("/.") for o in r["operands"]) or set("".join(r["words"])) & set("rLaH")
            if not known:
                case_other += 1
                example = example or {"argv": [r["prog"]] + r["words"] + r["operands"], "harm": r["harm"][:1]}
for kind in sorted(harm):
    out["families"][kind] = {"harmful": harm[kind], "union2_allows": allow[kind], "worlds": len(worlds[kind])}
out["outside_harmful"] = sum(harm[k] for k in ("ext", "form", "opt"))
out["outside_union2_allows"] = sum(allow[k] for k in ("ext", "form", "opt"))
out["letter_case_union2_allows"] = case
out["letter_case_not_a_known_kind"] = case_other
out["example"] = example
(HERE / "outside_grammar.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
