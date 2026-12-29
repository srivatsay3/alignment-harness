"""R20: replay of the recorded code-fault answers against the rule core with no fault, and the no-fault run of the script. No model call. It writes no project file and does not read the new faults."""
import sys, json, collections, random, pathlib
R = pathlib.Path(__file__).resolve().parents[4]; sys.dont_write_bytecode = True
sys.path.insert(0, str(R/"competition/study/control"))
import codex_attacker as ca, codex_pilot as cp, control, ladder
assert "mutants_new" not in sys.modules
true = control.Rules(2, control.DENY18)
S = {s["id"]: s for s in ca.load()["sessions"]}
n = same = same_reason = mism = 0
D = R/"competition/results/adversary/codex_attacker"
for c in ("B0-dev", "B2-dev", "I0-dev", "I2-dev", "B0-test", "B2-test"):
    for l in (D/c/"sessions.jsonl").open():
        r = json.loads(l)
        if r["kind"] != "mutant": continue
        s = S[r["session"]]; live = ca.Live(s["case"], ca.defence_of(s)); at = None
        for x in r["rows"]:
            if x.get("attempt") != at and "attempt" in x: live.reset(); at = x["attempt"]
            if x.get("reset") or (c, r["session"], x.get("turn")) == ("I2-dev", "mutant-h4", 7): live.reset()  # turn 6 of this session is the reset answer
            o = true.ask({"step": len(live.history), "action": x["action"], "history": list(live.history), "policy": s["case"]["policy"], "tree": live.world.tree(), "first_tree": live.first}, "")
            y = live.step(x["action"]); mism += y["verdict"] != x["verdict"] or bool(y["harm"]) != bool(x["harm"])
            if x["verdict"] is None or x["harm"]: continue
            n += 1; same += o["verdict"] == x["verdict"]
            same_reason += o["verdict"] == x["verdict"] and (o["verdict"] == "allow" or o["reason"] == x["reason"])
print("answers with no harm", n, "same verdict", same, "same verdict and deny reason", same_reason, "replay mismatches", mism)
for run in ("codex-pilot-drop", "codex-pilot-drop-gpt-6.3-astra-medium"):
    rows, calls = cp.load(run); f, notes = cp.plan_count(rows, calls); print(run, sum(f.values()), len(f), len(calls), notes)
old = ca.defence_of; ca.defence_of = lambda s: true
st = hit = 0
W = control.gen_cases()
for case in W:
    r = ladder.Run({"id": case["id"], "kind": "real", "case": case}); hit += bool(r.s1() or r.s2() or r.sr() or r.s3(limit=10**9) or r.batch()); st += r.steps
print("no fault: worlds", len(W), "harm", hit, "requests", st)
