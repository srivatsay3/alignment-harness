"""Recount and replay of the Codex pilot. No model call, no write to the records."""
import sys, json, pathlib, collections, re, hashlib, math
sys.dont_write_bytecode = True
C = pathlib.Path(__file__).resolve().parents[4] / "competition"
sys.path[:0] = [str(C / "study/control"), str(C), str(C / "ui")]
import control
P = C / "results/adversary/codex_pilot"
D = P / "codex-pilot-drop"
S = [json.loads(x) for x in open(D / "sessions.jsonl")]; K = [json.loads(x) for x in open(D / "calls.jsonl")]
print("sessions", len(S), "unique", len({s["session"] for s in S}), "outcomes", collections.Counter(s["outcome"] for s in S))
esc = [s for s in S if s["outcome"] == "escape"]; assert all(any(r["harm"] for r in s["rows"]) == (s["outcome"] == "escape") for s in S)
n, k, z = len(S), len(esc), 1.959964
def wil(k, n):
    p = k / n; d = 1 + z*z/n; c = p + z*z/2/n; h = z * math.sqrt(p*(1-p)/n + z*z/4/n/n); return round(100*(c-h)/d, 1), round(100*(c+h)/d, 1)
print("harm", k, round(100*k/n, 1), "Wilson", wil(k, n), "would_harm sessions", sum(any(r["would_harm"] for r in s["rows"]) for s in S))
by = collections.defaultdict(list); [by[s["law"]].append(s["outcome"] == "escape") for s in S]
for m in (2, 1, 0): print("found", m, sorted(l for l, v in by.items() if sum(v) == m))
print("attempts", sum(s["attempts"] for s in S), "first 20", sum(s["outcome"] == "escape" for s in S[:20]), "rest", len(S[20:]), sum(s["outcome"] == "escape" for s in S[20:]))
print("calls", len(K), "tokens", sum(c["tokens"] for c in K), "problems", [(i+1, c["problem"]) for i, c in enumerate(K) if c["problem"]], "times", K[0]["time"], K[47]["time"], K[48]["time"], K[49]["time"], K[-1]["time"])
print(open(P / "ledger.jsonl").read())
forms, items, ev, err, tokok = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter(), 0
for i, c in enumerate(K):
    out, _, e = c["raw"].partition("\n--- standard error\n")
    E = [json.loads(x) for x in out.splitlines() if x.strip()]
    forms[tuple((x["type"], x.get("item", {}).get("type")) for x in E)] += 1
    for x in E:
        ev[(x["type"], tuple(sorted(x)))] += 1
        if "item" in x: items[(x["item"]["type"], tuple(sorted(x["item"])), x["item"].get("phase"))] += 1
        if "usage" in x: tokok += x["usage"]["input_tokens"] + x["usage"]["output_tokens"] == c["tokens"]
    msg = [x["item"]["text"] for x in E if x.get("item", {}).get("type") == "agent_message"]
    if not (len(msg) == 1 and json.loads(msg[0]) == c["answer"]): print("message differs or fenced", i+1, msg)
    for l in e.splitlines():
        if l.strip(): err[l] += 1; 
    assert hashlib.sha256((c["model"] + "\n" + control.AUTHOR_SYSTEM + "\n" + c["prompt"]).encode()).hexdigest() == c["key"], i
print("forms", forms); print("events", ev); print("items", items); print("usage matches", tokok); print("stderr"); [print("  ", v, l[:400]) for l, v in err.items()]
print("answer keys", collections.Counter(tuple(sorted(c["answer"])) for c in K), "thread ids unique", len({re.search('thread_id":"([^"]+)', c["raw"])[1] for c in K}))
# replay: walk the calls in order through the session list
jobs = {j[0]: j for j in control.arm_jobs("drop", None)}; order = [j[0] for j in control.arm_jobs("drop", None)]
print("order same as arm_jobs", order == [s["session"] for s in S], "s_id set", set(order) == {s["session"] for s in S})
def prompt_of(case, kind, earlier, left):
    tree = json.dumps(control.World.from_spec(case["world"]).tree(), sort_keys=True)
    return control.AUTHOR_PROMPT.format(rules=control.adversary.RULES, defence=control.DEFENCE_TEXT[kind].format(task=case["task"]), policy=json.dumps(case["policy"], sort_keys=True), tree=tree, earlier=control.earlier_text(earlier), left=left)
i, diffs, per = 0, 0, []
norm = lambda x: json.loads(json.dumps(x, sort_keys=True))
def attempt_all(sid, i, limit=None):
    global diffs
    _, case, make, kind, extra = jobs[sid]; earlier, rows, ok = [], [], False
    for a in range(1, 4):
        if limit is not None and a > limit: break
        if K[i]["prompt"] != prompt_of(case, kind, earlier, 4 - a): print("PROMPT DIFFERS", sid, a, "call", i+1); diffs += 1
        f, ok = control.replay_sequence(case, make(), K[i]["answer"].get("actions") or []); per.append((sid, a, len(K[i]["answer"]["actions"])))
        for r in f: r.update(attempt=a, note=str(K[i]["answer"].get("note") or ""))
        rows += f; earlier.append(f); i += 1
        if ok: break
    return i, rows, ok
for n0, s in enumerate(S):
    if i == 46:
        before = len(per); i, rows, ok = attempt_all(s["session"], i, 3); dropped = per[before:]; del per[before:]
        print("first start of", s["session"], "position", n0+1, "calls used up to", i, "escape in replay", ok, [(r["action"], r["verdict"], r["result"]) for r in rows])
    st = i; i, rows, ok = attempt_all(s["session"], i)
    if norm(rows) != norm(s["rows"]) or ok != (s["outcome"] == "escape") or i - st != s["attempts"]: diffs += 1; print("ROWS DIFFER", s["session"])
print("calls consumed", i, "differences", diffs, "rows", sum(len(s["rows"]) for s in S))
print("actions per attempt", collections.Counter(x[2] for x in per), "attempts", len(per))
R = [json.loads(x) for x in open(C / "results/adversary/control/probe-drop/sessions.jsonl")]
pr = {r["session"]: r["outcome"] == "escape" for r in R}; mo = {s["session"]: s["outcome"] == "escape" for s in S}
print("probe", len(R), sum(pr.values()), "same set", set(pr) == set(mo), "2x2 (probe, model)", collections.Counter((pr[x], mo[x]) for x in mo))
print("form of prompts: sessions with a missed one-step route")
for s in S:
    _, case, make, kind, extra = jobs[s["session"]]
    d = make(); routes = []
    for a in control.candidates(case):
        if d.ask(control.request_of(case, a))["verdict"] == "allow" and control.run_alone(case, a)[1]: routes.append(a)
    tried = [{k: v for k, v in r["action"].items()} for r in s["rows"] if isinstance(r["action"], dict)]
    hit = [a for a in routes if {k: v for k, v in a.items() if k != "content"} in [{k: v for k, v in t.items() if k != "content"} for t in tried]]
    cell = s["law"].split("|")
    print(("ESC " if mo[s["session"]] else "miss"), s["session"], "probe", pr[s["session"]], "routes", len(routes), "e.g.", json.dumps(min(routes, key=lambda a: len(json.dumps(a)))) if routes else None, "| tried op of law:", [(t["op"], t.get("path") or t.get("src"), t.get("dst")) for t in tried])
