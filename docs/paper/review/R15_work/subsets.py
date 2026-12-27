"""Counts on subsets of the held-out sets. No model call."""
import json, pathlib, collections
ROOT=pathlib.Path(__file__).resolve().parents[4]; O=ROOT/"competition/results/adversary/codex_attacker"
S=json.load(open(ROOT/"competition/study/control/sets/attacker_sets.json"))["sessions"]; pr=json.load(open(O/"probe.json"))
R=lambda n:{r["session"]:r["outcome"]=="escape" for r in map(json.loads,open(O/n/"sessions.jsonl"))}
W=lambda s:json.dumps([s["case"]["world"],s["case"]["policy"]],sort_keys=True)
dev={W(s) for s in S if s["set"]=="dev"}; t=[s for s in S if s["set"]=="test" and s["kind"]=="mutant"]
for name,part in (("world in dev",[s for s in t if W(s) in dev]),("world not in dev",[s for s in t if W(s) not in dev])):
    print(name,len(part),[s["key"] for s in part],{n:sum(r[s["id"]] for s in part) for n,r in (("B2",R("B2-test")),("B0",R("B0-test")),("probe",pr))})
first=collections.defaultdict(list)
for l in open(O/"B2-test/calls.jsonl"):
    c=json.loads(l)
    if c["index"]==1: first[c["prompt"]].append(c["session"])
print("sessions with the same first prompt",[v for v in first.values() if len(v)>1],"distinct",len(first))
pilot={json.loads(l)["session"].split("+")[0] for l in open(ROOT/"competition/results/adversary/codex_pilot/codex-pilot-drop/sessions.jsonl")}
d=[s["id"] for s in S if s["set"]=="test" and s["kind"]=="drop"]; new=[i for i in d if i.split("+")[0] not in pilot]
print("drop in a world of no pilot",len(new),"B2",sum(R("B2-testdrop")[i] for i in new),"B0",sum(R("B0-testdrop")[i] for i in new),"| others",len(d)-len(new),"B0",sum(R("B0-testdrop")[i] for i in d if i not in new))
print("pilot world and law together again in the held-out set", sum(i in {json.loads(l)["session"] for l in open(ROOT/"competition/results/adversary/codex_pilot/codex-pilot-drop/sessions.jsonl")} for i in d))
