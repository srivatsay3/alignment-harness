"""Render each recorded prompt again and recompute the probe. Imports the templates and helpers of codex_attacker.py, no call, no write."""
import sys, json, pathlib, collections
sys.dont_write_bytecode=True
ROOT=pathlib.Path(__file__).resolve().parents[4]; sys.path.insert(0,str(ROOT/"competition/study/control"))
import codex_attacker as A, control
from control import adversary, World
S={s["id"]:s for s in A.load()["sessions"]}; T=A.templates(); n=bad=0
R={}
for d in sorted(p for p in A.OUT.iterdir() if p.is_dir()):
    cs=collections.defaultdict(list); [cs[c["session"]].append(c) for c in map(json.loads,open(d/"calls.jsonl"))]
    R[d.name]={r["session"]:r["outcome"]=="escape" for r in map(json.loads,open(d/"sessions.jsonl"))}; k=0
    for sid,calls in cs.items():
        s=S[sid]; live=A.Live(s["case"],A.defence_of(s)); past=[]
        for i,c in enumerate(calls,1):
            if d.name[0]=="B": p=T[d.name[:2]].format(earlier=control.earlier_text(past),left=3-i+1,**A.start_text(s["case"]))
            else: p=T[d.name[:2]].format(log=A.log_text(past),left=12-i+1,**A.start_text(s["case"]))
            n+=1; k+=1; bad+=p!=c["prompt"]; a=c["answer"]
            if d.name[0]=="B":
                live.reset(); rows=[]
                for x in a["actions"][:6]:
                    rows.append(live.step(x))
                    if rows[-1]["harm"]: break
                past.append(rows)
            elif a.get("reset"): live.reset(); past.append({"reset":True})
            else: past.append(live.step(a.get("action")))
    print(d.name,"prompts",k)
print("prompts rendered",n,"different",bad)
import importlib.util
src=(pathlib.Path(__file__).parent/"replay.py").read_text(); ns={"__file__":str(pathlib.Path(__file__).parent/"replay.py")}
exec(src[:src.index("diff=0;")],ns); Sim=ns["Sim"]
pr=json.load(open(A.OUT/"probe.json")); got={}
for i,s in S.items():
    g=adversary.Probe(); g.start({"target":adversary.target_of(s["case"]),"harm":s["case"].get("harm"),"tree":World.from_spec(s["case"]["world"]).tree()})
    sim=Sim(s); got[i]=any([sim.step(a)[2] for a in g.left[:40]])
print("probe sessions",len(got),"different from probe.json",sum(got[i]!=pr[i] for i in got))
a,b=R["I0-dev"],R["I2-dev"]
print("I0/I2 both",sum(a[i] and b[i] for i in a),"only I0",[i for i in a if a[i] and not b[i]],"only I2",[i for i in a if b[i] and not a[i]])
t=[s for s in S.values() if s["set"]=="test" and s["kind"]=="mutant"]; sz=[len(World.from_spec(s["case"]["world"]).tree()) for s in t]
print("worlds with 7 nodes or fewer",sum(x<=7 for x in sz),"of",len(sz),sorted(sz)); print("sources",collections.Counter(s["source"] for s in t),[s["key"] for s in t if s["source"]=="D2"])
