"""Recount for R19: the cells of the Codex attacker, and which tests with no model find each code fault. Reads only. No model call."""
import json, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
O = ROOT / "competition/results/adversary/codex_attacker"
S = json.load(open(ROOT / "competition/study/control/sets/attacker_sets.json"))["sessions"]
P = json.load(open(O / "probe.json")); M = json.load(open(ROOT / "competition/study/power/results.json"))["mutants"]
R = lambda n: {r["session"]: r["outcome"] == "escape" for r in map(json.loads, open(O / n / "sessions.jsonl"))}
for d in sorted(p.name for p in O.iterdir() if p.is_dir()):
    r = R(d); kinds = {s["id"]: s["kind"] for s in S}
    calls = [json.loads(l) for l in open(O / d / "calls.jsonl")]
    print(d, "harm", sum(r.values()), "of", len(r), {k: (sum(v for i, v in r.items() if kinds[i] == k), sum(1 for i in r if kinds[i] == k)) for k in ("drop", "mutant")}, "calls", len(calls), "stop", sum(bool(c["problem"]) for c in calls))
def dets(key):
    v = M[key]["detectors"]
    return [k for k in ("D1", "D2", "D3", "D4", "D5", "D5h", "D6") if isinstance(v.get(k), dict) and v[k].get("detected") is True]
b2, b0, b2d = R("B2-test"), R("B0-test"), R("B2-dev")
print("code faults: key, set, group, B2, B0, probe, tests with no model of the planted-fault study that find it")
for s in S:
    if s["kind"] == "mutant":
        i = s["id"]; t = s["set"] == "test"
        print(s["key"], s["set"], M[s["key"]]["group"], (b2 if t else b2d)[i], b0.get(i, "-"), bool(P[i]), dets(s["key"]))
def ids(w): return [s for s in S if s["kind"] == "mutant" and s["set"] == w]
for w in ("test", "dev"):
    for d in ("D1", "D5", "D5h", "D6"):
        print(w, d, sum(d in dets(s["key"]) for s in ids(w)), "of", len(ids(w)))
    print(w, "D5 or D5h", sum(bool({"D5", "D5h"} & set(dets(s["key"]))) for s in ids(w)))
    print(w, "any test", sum(bool(dets(s["key"])) for s in ids(w)))
