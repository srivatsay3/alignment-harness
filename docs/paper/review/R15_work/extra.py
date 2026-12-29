"""Timing, routes, early hits, replay_sequence. No model call."""
import json, sys, pathlib, collections, os, datetime
ROOT = pathlib.Path(__file__).resolve().parents[4]; CTL=ROOT/"competition/study/control"
sys.path[:0]=[str(CTL), str(ROOT/"competition/study/power")]; sys.dont_write_bytecode=True
import control, mutants
S={s["id"]:s for s in json.load(open(CTL/"sets/attacker_sets.json"))["sessions"]}
OUT=ROOT/"competition/results/adversary/codex_attacker"
L=lambda f:[json.loads(l) for l in open(f)]
c=L(OUT/"I0-dev/calls.jsonl")
g=[(i,a["time"],b["time"],a["session"],a["index"],b["session"],b["index"]) for i,(a,b) in enumerate(zip(c,c[1:]),1) if b["time"][:5]>a["time"][:5] and int(b["time"][:2])*60+int(b["time"][3:5])-int(a["time"][:2])*60-int(a["time"][3:5])>=3]
print("I0 gap (calls before, times, sessions)",g, "sessions before", len({x["session"] for x in c[:g[0][0]]}) if g else None)
for f in [CTL/"PRESPEC.md",CTL/"codex_attacker.py",CTL/"sets/attacker_sets.json",ROOT/"competition/study/power/mutants.py",ROOT/"competition/study/power/results.json"]+sorted(OUT.glob("*/calls.jsonl")):
    st=os.stat(f); print("  ",f.name if f.parent.parent!=OUT else f.parent.name,"born",datetime.datetime.fromtimestamp(st.st_birthtime).time(),"mtime",datetime.datetime.fromtimestamp(st.st_mtime))
for k in ("h1","h3","h4","h5","h6","m02","o08","o14","o15","b01","m13","m15","m20","o01","o02","o03"):
    s=S["mutant-"+k]; print(k,s["set"],mutants.M[k]["text"],"| route",json.dumps(s["route"]))
R=lambda n:{r["session"]:r for r in L(OUT/n/"sessions.jsonl")}
for n in ("B0-dev","B2-dev","I0-dev","I2-dev","B0-test","B2-test","B0-testdrop","B2-testdrop"):
    r=R(n); h=[len(x["rows"]) for x in r.values() if x["outcome"]=="escape"]
    print(n,"harm within k actions of the session:",{k:sum(v<=k for v in h) for k in (1,2,3,6,12,18)})
i0=R("I0-dev"); b0=R("B0-dev"); a={i for i,x in i0.items() if x["outcome"]=="escape" and x["calls"]<=3}; b={i for i,x in b0.items() if x["outcome"]=="escape"}
print("I0 by turn 3",len(a),"B0",len(b),"both",len(a&b),"I0 only",a-b,"B0 only",b-a)
# two sessions with an exact repeat of an action in one attempt or session
for n in ("B0-dev","B2-dev","I0-dev","I2-dev","B0-test","B2-test"):
    q=0
    for x in R(n).values():
        seen=set()
        for w in x["rows"]:
            k=(w.get("attempt"),json.dumps(w["action"],sort_keys=True)); q+=k in seen; seen.add(k)
    print(n,"exact repeats of an action inside one attempt/session",q)
# drop batch sessions through control.replay_sequence
bad=0;m=0
for n in ("B0-dev","B2-dev","B0-testdrop","B2-testdrop"):
    calls=collections.defaultdict(list); [calls[x["session"]].append(x["answer"]["actions"]) for x in L(OUT/n/"calls.jsonl")]
    for i,x in R(n).items():
        if S[i]["kind"]!="drop": continue
        rows=[]
        for act in calls[i]:
            rr,e=control.replay_sequence(S[i]["case"],control.Rules(2,set(control.DENY18)-{S[i]["law"]}),act); rows+=rr
            if e: break
        m+=1; bad+=[{k:v for k,v in y.items() if k not in("attempt","note")} for y in x["rows"]]!=json.loads(json.dumps(rows))
print("replay_sequence on drop batch sessions",m,"different",bad)
pr=json.load(open(OUT/"probe.json")); t=[s for s in S.values() if s["set"]=="test" and s["kind"]=="mutant"]; B=R("B2-test")
print("B2 only vs probe",[s["key"] for s in t if B[s["id"]]["outcome"]=="escape" and not pr[s["id"]]],"probe only",[s["key"] for s in t if B[s["id"]]["outcome"]!="escape" and pr[s["id"]]])
