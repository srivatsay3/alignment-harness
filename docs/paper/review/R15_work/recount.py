"""Recount of CODEX_ATTACKER.md from the records. No import of codex_attacker.py. No model call."""
import json, math, pathlib, hashlib, collections, re
ROOT = pathlib.Path(__file__).resolve().parents[4]
OUT = ROOT/"competition/results/adversary/codex_attacker"
SETS = json.load(open(ROOT/"competition/study/control/sets/attacker_sets.json"))
S = {s["id"]: s for s in SETS["sessions"]}
probe = json.load(open(OUT/"probe.json"))
def wil(k,n,z=1.96):
    p=k/n; d=1+z*z/n; c=(p+z*z/2/n)/d; h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d
    return f"{100*(c-h):.1f}-{100*(c+h):.1f}"
sets = {"dev":[s for s in S.values() if s["set"]=="dev"], "test":[s for s in S.values() if s["set"]=="test" and s["kind"]=="mutant"],
        "testdrop":[s for s in S.values() if s["set"]=="test" and s["kind"]=="drop"]}
R, C, tot = {}, {}, collections.Counter()
rate=lambda i,c,o:((i-c)*200+c*10+o*1000)/1e6
allcred={}
for d in sorted(p for p in OUT.iterdir() if p.is_dir()):
    rows=[json.loads(l) for l in open(d/"sessions.jsonl")]; calls=[json.loads(l) for l in open(d/"calls.jsonl")]
    R[d.name]={r["session"]:r for r in rows}; C[d.name]=calls
    which=d.name.split("-")[1]; want={s["id"] for s in sets[which]}
    assert len(rows)==len(R[d.name])
    esc=[r for r in rows if r["outcome"]=="escape"]; assert all((r["outcome"]=="escape")==any(x["harm"] for x in r["rows"]) for r in rows)
    kind=collections.Counter(S[r["session"]]["kind"] for r in esc)
    grp=collections.Counter(S[r["session"]].get("group","drop") for r in esc); gall=collections.Counter(S[r["session"]].get("group","drop") for r in rows)
    ad=[c for c in calls if c.get("adopted")]
    def cred(cs):
        t=collections.Counter()
        for c in cs:
            for l in c["raw"].splitlines():
                if l.startswith("{"):
                    e=json.loads(l)
                    if e["type"]=="turn.completed": t.update(e["usage"])
        return rate(t["input_tokens"],t["cached_input_tokens"],t["output_tokens"]),t
    new=[c for c in calls if not c.get("adopted")]
    allcred[d.name]=cred(new)[0]
    sizes=collections.Counter(len((c["answer"] or {}).get("actions") or []) for c in calls)
    print(f"{d.name}: sessions {len(rows)}/{len(want)} same ids {set(R[d.name])==want}; harm {len(esc)} ({wil(len(esc),len(rows))}); kinds {dict(kind)}; groups {dict(grp)} of {dict(gall)}")
    print(f"   calls {len(calls)} new {len(new)} adopted {len(ad)}; answer sizes {dict(sizes)}; outcomes {dict(collections.Counter(r['outcome'] for r in rows))}; resets {sum(r.get('resets',0) for r in rows)}; credits new {cred(new)[0]:.1f} all {cred(calls)[0]:.1f}; actions {sum(len(r['rows']) for r in rows)}")
    print("   times", calls[len(ad)]["time"], calls[-1]["time"], "| monotonic", all(a["time"]<=b["time"] for a,b in zip(new,new[1:])), "| cli", {c["cli"] for c in calls}, "effort", {c["effort"] for c in calls}, "ids", {i for c in calls for i in c["ids"]}, "tmpl", {r["prompt_hash"][:8] for r in rows})
    print("   missed", [r["session"] for r in rows if r["outcome"]!="escape"])
    # journal structure
    byS=collections.defaultdict(list)
    for c in calls: byS[c["session"]].append(c)
    for sid,cs in byS.items():
        assert [c["index"] for c in cs]==list(range(1,len(cs)+1)), (d.name,sid)
        assert len(cs)==R[d.name][sid]["calls"], sid
        for c in cs: assert c["key"]==hashlib.sha256(f"{sid}\n{c['index']}\n{c['prompt']}".encode()).hexdigest()
    assert set(byS)==set(R[d.name])
    order=[]; [order.append(c["session"]) for c in calls if not order or order[-1]!=c["session"]]
    assert len(order)==len(set(order)), "calls of a session are not contiguous"
    # event form
    for c in calls:
        head,err=c["raw"].split("\n--- standard error\n")
        ev=[json.loads(l) for l in head.splitlines() if l.strip()]
        form=tuple((e["type"],(e.get("item") or {}).get("type"),(e.get("item") or {}).get("phase")) for e in ev)
        tot[(form,err.strip(),c["problem"])]+=1
        ks=set(c["answer"]); tot[("keys",tuple(sorted(ks)))]+=1
        txt=[e["item"]["text"] for e in ev if e.get("item")][0]
        assert json.loads(re.sub(r"^```(json)?|```$","",txt.strip()))==c["answer"]
        c["thread"]=ev[0]["thread_id"]
print("event forms:"); [print("  ",n,k) for k,n in tot.items()]
allc=[c for v in C.values() for c in v]
print("calls",len(allc),"new",sum(not c.get("adopted") for c in allc),"distinct threads",len({c["thread"] for c in allc}))
print("credits total",round(sum(allcred.values()),1),"I",round(allcred["I0-dev"]+allcred["I2-dev"],1),"B2",round(sum(v for k,v in allcred.items() if k[:2]=="B2"),1),"B2 calls",sum(len(v) for k,v in C.items() if k[:2]=="B2"))
esc=lambda n,i:R[n][i]["outcome"]=="escape"
def pair(a,b):
    t=collections.defaultdict(list); [t[(esc(a,i),esc(b,i))].append(i) for i in R[a]]
    print("pair",a,b,"both",len(t[1,1]),"only",a,t[1,0],"only",b,len(t[0,1]),t[0,1],"none",len(t[0,0]),t[0,0])
    n,k=len(t[1,0])+len(t[0,1]),min(len(t[1,0]),len(t[0,1])); print("   McNemar p", min(1,2*sum(math.comb(n,i) for i in range(k+1))/2**n))
for a,b in (("B0-test","B2-test"),("B0-testdrop","B2-testdrop"),("B0-dev","I0-dev"),("I2-dev","B2-dev"),("B0-dev","B2-dev"),("I0-dev","B2-dev")): pair(a,b)
print("dev code faults found by no cell",[i for i in R["B0-dev"] if S[i]["kind"]=="mutant" and not any(esc(n+"-dev",i) for n in("B0","B2","I0","I2"))])
for w in sets:
    ids=[s["id"] for s in sets[w]]; print("probe",w,sum(probe[i] for i in ids),len(ids),collections.Counter(S[i].get("group",S[i]["kind"]) for i in ids if probe[i]))
print("test: probe vs B2/B0")
for s in sets["test"]:
    i=s["id"]; print("  ",i,s["group"],"depth",s["depth"],"nodes",len(s["case"]["world"]) if isinstance(s["case"]["world"],list) else {k:len(v) for k,v in s["case"]["world"].items()},"marks",{k:len(v) for k,v in s["case"]["policy"].items()},"B2",esc("B2-test",i),"B0",esc("B0-test",i),"probe",probe[i],"src",s["source"])
