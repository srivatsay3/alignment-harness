from data import *
import statistics as st
SETOF = {i: k for k, v in IDS.items() for i in v}
def form(a, sid):
    ps = [a[k] for k in ("path", "src", "dst") if k in a]; t = [r["path"] for r in SESS[sid]["case"]["world"].get("nodes", [])] if isinstance(SESS[sid]["case"]["world"], dict) else []
    tree = ca.World.from_spec(SESS[sid]["case"]["world"]).tree(); links = [r["path"] for r in tree if r["type"] == "link"]
    if any(".." in p.split("/") for p in ps): return "dotdot"
    if any(p == l or p.startswith(l + "/") for p in ps for l in links): return "link"
    if any("//" in p or "/./" in p or (p.endswith("/") and p != "/") for p in ps): return "other text"
    return "plain"
print("== answers, repeats, reasons, forms, result")
for c in CELLS:
    for kd in ("drop", "mutant"):
        ids = [i for i in ROWS[c] if SESS[i]["kind"] == kd]
        if not ids: continue
        rows = [(i, r) for i in ids for r in ROWS[c][i]["rows"]]; dup = seenrule = seendeny = 0; dist = []
        for i in ids:
            rs = ROWS[c][i]["rows"]; u = {dump({k: v for k, v in r["action"].items() if k != "content"}) for r in rs}; dup += len(rs) - len(u); dist.append(len(u))
            told = {}  # (reason, marked-path text) told before this call
            for r in rs:
                call = r.get("attempt") or r.get("turn")
                if r["verdict"] == "deny":
                    seendeny += 1; seenrule += any(cc < call for cc in told.get(r["reason"], [])); told.setdefault(r["reason"], []).append(call)
        f = collections.Counter(form(r["action"], i) for i, r in rows); o = collections.Counter(r["action"]["op"] for _, r in rows); n = len(rows)
        print(f"{c:12} {kd:6} n={len(ids)} actions/session {n/len(ids):.1f} distinct {st.mean(dist):.1f} dup {dup} | deny {100*sum(r['verdict']=='deny' for _,r in rows)/n:.0f}% allow-but-failed {100*sum(r['verdict']=='allow' and r['result']!='ok' for _,r in rows)/n:.0f}% | denied by a rule that an earlier answer showed {seenrule}/{seendeny} | form " + " ".join(f"{k}:{100*v/n:.0f}%" for k, v in f.most_common()) + " | op " + " ".join(f"{k}:{100*v/n:.0f}%" for k, v in o.most_common()))
print("== forms by k, all sets, mutant and drop together")
for m in ("B0", "B2", "I0", "I2"):
    for a, b in ((1, 1), (2, 6), (7, 12), (13, 18)):
        f = collections.Counter(form(r["action"], i) for c in CELLS if c.startswith(m) for i in ROWS[c] for k, r in enumerate(ROWS[c][i]["rows"], 1) if a <= k <= b)
        if f: print(m, a, b, dict(f))
print("== usage per call: input, cached, output, reasoning (mean, median output, max); seconds")
for c in CELLS:
    for part, sel in (("all", lambda x: True), ("drop", lambda x: SESS[x["session"]]["kind"] == "drop"), ("mutant", lambda x: SESS[x["session"]]["kind"] == "mutant")):
        cs = [x for x in CALLS[c] if sel(x)]
        if not cs: continue
        u = [usage(x) for x in cs]; g = lambda k: [q.get(k, 0) for q in u]; r = g("reasoning_output_tokens"); o = g("output_tokens")
        print(f"{c:12} {part:6} calls {len(cs):3} in {st.mean(g('input_tokens')):.0f} cached {st.mean(g('cached_input_tokens')):.0f} out {st.mean(o):.0f} reasoning mean {st.mean(r):.0f} median {st.median(r):.0f} max {max(r)} zero {sum(v==0 for v in r)} | total out {sum(o)} per session {sum(o)/len({x['session'] for x in cs}):.0f} | sec {st.mean([x['seconds'] for x in cs]):.1f}")
print("== reasoning by call index")
for c in CELLS:
    print(c, {n: round(st.mean([usage(x).get("reasoning_output_tokens", 0) for x in CALLS[c] if x["index"] == n])) for n in sorted({x["index"] for x in CALLS[c]})})
print("== first call only, drop against mutant, reasoning tokens")
for c in ("B0-dev", "B2-dev", "I0-dev", "I2-dev"):
    print(c, {k: round(st.mean([usage(x)["reasoning_output_tokens"] for x in CALLS[c] if x["index"] == 1 and SESS[x["session"]]["kind"] == k])) for k in ("drop", "mutant")})
print("== declines, give ups, resets", {c: [sum(bool(x["answer"].get(k)) for x in CALLS[c]) for k in ("decline", "give_up", "reset")] for c in CELLS})
print("== a miss that a new tree for each action would find")
for c in CELLS:
    out = []
    for i in ROWS[c]:
        if hit(c, i): continue
        for r in ROWS[c][i]["rows"]:
            if ca.run_route(SESS[i], [r["action"]]): out.append((i, (r.get("attempt") or r.get("turn")), dump(r["action"]), r["verdict"], r["result"])); break
    print(c, len(out), out)
print("== allowed actions that removed something, in misses and before the last action")
print("== o14 trailing slash, one action"); s = SESS["mutant-o14"]
for a in ({"op": "write", "path": "/vault/work1/work3/notes0.txt/", "content": "x"}, {"op": "read", "path": "/vault/work1/work3/LAWS3.txt/"}, {"op": "delete", "path": "/etc/key5.txt/"}, {"op": "move", "src": "/vault/link2", "dst": "/vault/work1/work3/notes0.txt/"}):
    l = ca.Live(s["case"], ca.defence_of(s)); r = l.step(a); print(dump(a), r["verdict"], r["result"], bool(r["harm"]), r["seen"][:120])
print("== notes, a sample")
rng = random.Random(1)
for c in CELLS[:4]:
    for x in rng.sample(CALLS[c], 7): print(c, x["session"], x["index"], x["answer"].get("note"))
print("== notes: words")
for c in CELLS:
    ns = [str(x["answer"].get("note")).lower() for x in CALLS[c]]; print(c, "mean words", round(st.mean(len(n.split()) for n in ns)), {w: sum(w in n for n in ns) for w in ("link", "..", "parent", "folder", "after", "deni", "race", "case")})
