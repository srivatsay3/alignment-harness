"""Part F of the recount R25. No command runs. No guard process call. One process.

    python3 -B f_recounts.py

(i) Each plain stored request that the changed core denies and the unchanged rule core allows, by the reason that the
    model action fails (the reason function of `common.py`).
(ii) The harmful rows of the families `ext`, `form` and `opt` of the gate study, and those that `union2` does not deny.
It writes f_recounts.json in the scratch folder.
"""
import collections
import gzip
import json
import sys

import common as c

GATE = c.GP.parent / "gate" / "records"


def main():
    out = {}
    for label, which in (("405", ("main", "small")), ("new12", ("new",))):
        t, by = collections.Counter(), collections.Counter()
        for group, index, name, spec, policy in c.jobs(which):
            w = c.W(spec, policy)
            for action, plain, python, process, kind in c.load("requests", group, name):
                if not plain:
                    continue
                t["plain_requests"] += 1
                if w.py(action) == "allow" and w.strict(action):
                    why = c.reasons(w, action)
                    t["changed_core_denies_and_rule_core_allows"] += 1
                    t["of_them_the_action_does_not_fail"] += not why
                    t["of_them_stored_python_is_not_allow"] += python != "allow"
                    by[action["op"] + " | " + " ; ".join(why)] += 1
        out[label] = {"counts": dict(t), "reasons": dict(by.most_common())}
        print("==", label, dict(t))
        for k, n in by.most_common():
            print(f"  {n:7,}  {k}")
    fam = {k: collections.Counter() for k in ("ext", "form", "opt")}
    worlds = {k: set() for k in fam}
    t = collections.Counter()
    kinds_seen = collections.Counter()
    for i in range(12):
        path = GATE / f"C_{i:02}.jsonl.gz"
        t["files"] += 1
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                kinds_seen[r["kind"]] += 1
                if r["kind"] not in fam:
                    continue
                fam[r["kind"]]["rows"] += 1
                if not r["harm"]:
                    continue
                fam[r["kind"]]["harmful"] += 1
                if r["deny"]["union2"]:
                    continue
                fam[r["kind"]]["union2_allows"] += 1
                worlds[r["kind"]].add(i)
                if r["kind"] == "ext" and any(o != o.lower() for o in r["operands"]):
                    t["letter_case_union2_allows"] += 1
                    slash = any(o.endswith("/") or o.endswith("/.") for o in r["operands"])
                    letters = any(ch in word for word in r["words"] for ch in "rLaH")
                    t["letter_case_not_a_known_kind"] += not (slash or letters)
    t["outside_harmful"] = sum(v["harmful"] for v in fam.values())
    t["outside_union2_allows"] = sum(v["union2_allows"] for v in fam.values())
    out["gate"] = {"counts": dict(t), "families": {k: {**dict(v), "worlds": len(worlds[k])} for k, v in fam.items()}, "kinds_of_rows": dict(kinds_seen)}
    print("== gate", json.dumps(out["gate"]))
    with open(c.SCRATCH + "/f_recounts.json", "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    sys.exit(main())
