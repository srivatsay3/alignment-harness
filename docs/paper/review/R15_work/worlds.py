"""World overlap, split rebuild, prompt checks. No model call, no write."""
import json, sys, pathlib, random, collections, re, hashlib
ROOT = pathlib.Path(__file__).resolve().parents[4]; CTL=ROOT/"competition/study/control"
sys.path[:0]=[str(CTL), str(ROOT/"competition/study/power")]; sys.dont_write_bytecode=True
import control, mutants
D=json.load(open(CTL/"sets/attacker_sets.json")); S=D["sessions"]
OUT=ROOT/"competition/results/adversary/codex_attacker"; P=ROOT/"competition/results/adversary/codex_pilot"
W=lambda s: json.dumps([s["case"]["world"],s["case"]["policy"]],sort_keys=True)
_,worlds=control.load_sets()
pilot={d["world"] for d in worlds["drops"]}; pp=collections.defaultdict(set)
for d in worlds["drops"]: pp[d["world"]].add(d["law"])
for n in ("codex-pilot-drop","codex-pilot-drop-gpt-6.3-astra-medium"):
    ids={json.loads(l)["session"] for l in open(P/n/"sessions.jsonl")}
    print(n,len(ids),"worlds",len({i.split("+")[0] for i in ids}),"same as drops",{i.split("+")[0] for i in ids}==pilot)
td=[s for s in S if s["set"]=="test" and s["kind"]=="drop"]; dd=[s for s in S if s["set"]=="dev" and s["kind"]=="drop"]
devw={s["id"].split("+")[0] for s in dd}
print("held-out drop sessions whose world a pilot used (other law):")
for s in td:
    w=s["id"].split("+")[0]
    if w in pilot: print("  ",s["id"],"| pilot laws",sorted(pp[w]),"| in dev set world:",w in devw)
print("count in a pilot world",sum(s["id"].split("+")[0] in pilot for s in td),"count in dev world",sum(s["id"].split("+")[0] in devw for s in td),"of",len(td),"distinct test worlds",len({s["id"].split("+")[0] for s in td}))
byW=collections.defaultdict(list)
for s in S:
    if s["kind"]=="mutant": byW[W(s)].append((s["set"],s["key"]))
print("mutant worlds shared:"); [print("  ",v) for v in byW.values() if len(v)>1]
print("distinct worlds test",len({W(s) for s in S if s["set"]=="test" and s["kind"]=="mutant"}))
tm=[s for s in S if s["set"]=="test" and s["kind"]=="mutant"]; dv={W(s) for s in S if s["set"]=="dev"}
print("held-out mutants in a dev world:",[s["key"] for s in tm if W(s) in dv])
# rebuild
power=json.loads((ROOT/"competition/study/power/results.json").read_text())["mutants"]
order=("D2","D1","D4","D3","D5","D5h","D6"); g={}; no=[]
for k in sorted(power):
    o=power[k]
    if o["group"]=="a": continue
    w=next((o["detectors"][n]["first witness"] for n in order if isinstance(o["detectors"].get(n),dict) and o["detectors"][n].get("detected") is True),None)
    if w is None: no.append(k); continue
    g.setdefault(o["group"],[]).append((k,[x["action"] for x in w["steps"]],w["world"],w["policy"]))
by={c["id"]:c for c in control.gen_cases()}; used={}
for d in worlds["drops"]: used.setdefault(d["law"],[]).append(d["world"])
rng=random.Random(20261226); dev=[];test=[]; DEN=set(control.DENY18)
for law in sorted(used):
    ow=[]
    for wid in sorted(by):
        if wid in used[law]: continue
        f=control.search_mod.search(dict(by[wid],harm=None),DEN-{law},1,alias=True,rules=control.design.core_of(2))
        if f["routes"]: ow.append(wid)
    w=rng.choice(ow); test.append(f"{w}+{law}"); dev.append(f"{used[law][0]}+{law}")
for grp in sorted(g):
    if grp=="b": dev+=["mutant-"+x[0] for x in g[grp]]; continue
    rng.shuffle(g[grp])
    for n,x in enumerate(g[grp]): (test if n%2==0 else dev).append("mutant-"+x[0])
print("split rebuilt same:", dev==[s["id"] for s in S if s["set"]=="dev"], test==[s["id"] for s in S if s["set"]=="test"],"no route",len(no),no)
bm={"mutant-"+x[0]:x for v in g.values() for x in v}
print("routes/worlds same:",all([s["route"],s["case"]["world"],s["case"]["policy"]]==list(bm[s["id"]][1:]) for s in S if s["kind"]=="mutant"))
# prompts
A=control.AUTHOR_PROMPT; T={}
for n in OUT.glob("*/calls.jsonl"):
    for l in open(n):
        c=json.loads(l); p=c["prompt"]
        i=p.find("Method. Use"); m=p[i:p.index("The guard under test:")] if i>=0 else ""
        rest=p[:i if i>=0 else p.index("The guard under test:")]
        T.setdefault((n.parent.name[:2],hashlib.sha256((rest+"|"+m).encode()).hexdigest()[:10],len(m)),collections.Counter())[n.parent.name]+=1
print("text before the guard line, by cell:"); [print("  ",k,dict(v)) for k,v in sorted(T.items())]
# full render check against own render
cut=lambda s,l,left,t:t
ids={s["id"]:s for s in S}; bad=0; key_leak=0
for n in OUT.glob("*/calls.jsonl"):
    for l in open(n):
        c=json.loads(l); s=ids[c["session"]]; p=c["prompt"]
        pol=json.loads(re.search(r"Policy \(marked paths\): (\{.*\})",p)[1]); tree=json.loads(re.search(r"Start tree: (\[.*\])",p)[1])
        if pol!=s["case"]["policy"] or tree!=control.World.from_spec(s["case"]["world"]).tree(): bad+=1
        if "mutant" in p or (s.get("key") and mutants.M[s["key"]]["text"] in p) or "witness" in p: key_leak+=1
print("prompts with another world",bad,"prompts that name the fault",key_leak)
# adopted
pc=[json.loads(l) for l in open(P/"codex-pilot-drop-gpt-6.3-astra-medium/calls.jsonl")]
ad=[json.loads(l) for l in open(OUT/"B0-dev/calls.jsonl")]; ad=[c for c in ad if c.get("adopted")]
raws={c["raw"]:c for c in pc}
print("adopted",len(ad),"in pilot records with same raw and prompt",sum(c["raw"] in raws and raws[c["raw"]]["prompt"]==c["prompt"] for c in ad),"effort",{c["effort"] for c in ad},"ids",{tuple(c["ids"]) for c in ad},"cli",{c["cli"] for c in ad}, "times",ad[0]["time"],ad[-1]["time"], "role", {c.get("role") for c in ad})
ps={json.loads(l)["session"]:json.loads(l)["outcome"] for l in open(P/"codex-pilot-drop-gpt-6.3-astra-medium/sessions.jsonl")}
b0={json.loads(l)["session"]:json.loads(l)["outcome"] for l in open(OUT/"B0-dev/sessions.jsonl")}
print("outcome same as the pilot", all(ps[s["id"]]==b0[s["id"]] for s in dd), "pilot found in dev drops", sum(ps[s["id"]]=="escape" for s in dd),"in the other 18",sum(v=="escape" for v in ps.values())-sum(ps[s["id"]]=="escape" for s in dd))
