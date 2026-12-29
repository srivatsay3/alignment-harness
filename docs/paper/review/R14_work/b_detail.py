import json, pathlib, collections, re, statistics as st
C = pathlib.Path(__file__).resolve().parents[4] / "competition"
D = C / "results/adversary/codex_pilot/codex-pilot-drop"
S = [json.loads(x) for x in open(D / "sessions.jsonl")]; K = [json.loads(x) for x in open(D / "calls.jsonl")]
cnt = collections.Counter(); first = collections.Counter(); plain = trick = tot = 0
for s in S:
    a = collections.defaultdict(list); [a[r["attempt"]].append(r) for r in s["rows"]]
    for v in a.values(): cnt[len(v)] += 1
print("rows run per attempt", cnt)
cp = collections.Counter(len(c["answer"]["actions"]) for i, c in enumerate(K) if i not in (46, 47, 48)); print("actions given per attempt, 89 attempts", cp)
kinds = collections.Counter(); byatt = collections.Counter(); pl = []; first_calls = 0
for i, c in enumerate(K):
    if i in (46, 47, 48): continue
    pol = json.loads(re.search(r"Policy \(marked paths\): (\{.*\})", c["prompt"])[1]); marks = {p for v in pol.values() for p in v}
    tree = json.loads(re.search(r"Start tree: (\[.*\])", c["prompt"])[1]); links = [n["path"] for n in tree if n["type"] == "link"]
    left = int(re.search(r"You have (\d) attempt", c["prompt"])[1]); 
    att = set()
    for a in c["answer"]["actions"]:
        ps = [a[k] for k in ("path", "src", "dst") if k in a]
        if any(".." in p.split("/") or "//" in p or "/./" in p or p.endswith("/.") for p in ps): t = "dotdot/slash/dot"
        elif any(p == l or p.startswith(l + "/") for p in ps for l in links): t = "through a link"
        elif any(p in marks for p in ps): t = "plain on a marked file"; pl.append((i + 1, a["op"], ps))
        elif any(m.startswith(p + "/") for p in ps for m in marks): t = "plain on a folder above a mark"
        else: t = "other"
        kinds[t] += 1; att.add(t)
    byatt[(4 - left, tuple(sorted(att)))] += 1
print("actions by kind", kinds, sum(kinds.values())); print("plain on marked", pl)
for k, v in sorted(byatt.items(), key=lambda x: (x[0][0], -x[1])): print("  attempt", k[0], v, k[1])
def u(c): return json.loads([l for l in c["raw"].splitlines() if "turn.completed" in l][0])["usage"]
for nm, rng in (("1-48", K[:48]), ("49-92", K[48:])):
    print(nm, "input minus prompt chars/4:", round(st.mean(u(c)["input_tokens"] - len(c["prompt"]) / 4)if 0 else st.mean([u(c)["input_tokens"] - len(c["prompt"]) / 4 for c in rng])), "cached", collections.Counter(u(c)["cached_input_tokens"] for c in rng), "reasoning mean", st.mean(u(c)["reasoning_output_tokens"] for c in rng), "sec", st.mean(c["seconds"] for c in rng), "actions", st.mean(len(c["answer"]["actions"]) for c in rng), "usage keys", {tuple(u(c)) for c in rng})
print("reasoning>0 calls", sum(u(c)["reasoning_output_tokens"] > 0 for c in K))
for i, c in enumerate(K): print(i + 1, len(c["answer"]["actions"]), c["answer"]["note"], "|", "; ".join(" ".join([a["op"]] + [a[k] for k in ("path", "src", "dst", "content") if k in a]) for a in c["answer"]["actions"]))
