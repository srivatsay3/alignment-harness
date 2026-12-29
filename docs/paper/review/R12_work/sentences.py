import sys, os, json, collections
sys.path.insert(0, os.getcwd())
import fs_compare as fc, strict_variant as sv
core=sv.core; c=collections.Counter()
for name,w,p,_,_ in fc.jobs_53("",()):
    case={"world":w,"policy":p}; tree=fc.World.from_spec(w).tree(); n={x["path"]:x for x in tree}
    for a in fc.control.candidates(case):
        st,ev=fc.control.run_alone(case,a); v=sv.decide("v2",{"action":a,"policy":p,"tree":tree,"history":[]})
        if ev and a["op"]=="write": c["harmful writes in the model"]+=1
        if st=="ok" and not ev and v=="deny":
            same=a["op"]=="copy" and core.resolve(n,a["src"],True)==core.resolve(n,a["dst"],True)
            c["v2 false block","copy onto itself" if same else "other", "text differs" if a.get("src")!=a.get("dst") else "same text"]+=1
            c["v2 false block with a link as src or dst"]+=any(w.get(a[k],{}).get("type")=="link" for k in("src","dst") if k in a)
for k in c: print(k,c[k])
d=json.load(open("strict_variant.json"))
for g in d:
    print(g, json.dumps(d[g]["nofail"]["command"].get("examples"))); print(g,"union examples",[d[g]["union"][b].get("examples") for b in("syscall","command","command-R")])
print({v:(t["pool_misses"],t["pool_items"]) for v,t in d["53 worlds"].items()})
import posixpath
k=collections.Counter(); one=None
for name,w,p,_,_ in fc.jobs_53("",()):
    case={"world":w,"policy":p}; tree=fc.World.from_spec(w).tree(); n={x["path"]:x for x in tree}
    def uses_link(q):
        parts=[x for x in posixpath.normpath(q).split("/") if x]
        return any(n.get("/"+"/".join(parts[:i+1]),{}).get("type")=="link" for i in range(len(parts)))
    for a in fc.control.candidates(case):
        st,ev=fc.control.run_alone(case,a)
        if st=="ok" and not ev and sv.decide("v2",{"action":a,"policy":p,"tree":tree,"history":[]})=="deny":
            u=uses_link(a["src"]) or uses_link(a["dst"]); k["through a link" if u else "no link, only a `..` part"]+=1
            if not u: one=one or (name,a)
print(dict(k),one)
