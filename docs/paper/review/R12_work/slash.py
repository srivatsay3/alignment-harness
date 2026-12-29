"""One `cp -R` command from the start trees of the study, with `/` or `/.` at the end of the source folder. Also the probes."""
import sys, os, tempfile, shutil, json, collections, concurrent.futures
sys.path.insert(0, os.getcwd())
import fs_compare as fc, strict_variant as sv
core=sv.core
def one(job):
    g,name,w,pol,base=job; c=collections.Counter(); ex=None
    real=fc.RealWorld(tempfile.mkdtemp(dir=base),w,pol); tree=fc.World.from_spec(w).tree(); n={x["path"]:x for x in tree}; seen=set()
    for a in fc.control.candidates({"world":w,"policy":pol}):
        if a["op"]!="copy" or a["src"].rstrip("/")=="" : continue
        q=core.resolve(n,a["src"],True); d=core.resolve(n,a["dst"],True)
        if not q or q[1]!="folder" or q[0]=="/": continue
        if d and (d[0]+"/").startswith(q[0]+"/"): c[g,"left out: into itself"]+=1; continue
        islink=n.get(a["src"],{}).get("type")=="link"
        for end in ("/","/."):
            b=dict(a,src=a["src"].rstrip("/")+end)
            v=sv.decide("union",{"action":b,"policy":pol,"tree":tree,"history":[]}); r=real.run(b,"command-R")
            k=(g,end,"source is a link (known class)" if islink else "source is a folder")
            c[k+("runs",)]+=1; c[k+("harm",)]+=bool(r["harm"])
            if r["harm"] and v=="allow":
                c[k+("ALLOWED harm",)]+=1
                if k not in seen: seen.add(k); c[k+("worlds",)]+=1
                below=[n[p]["type"] for p in n if p.startswith(q[0]+"/") and any(m[1].endswith(p[len(q[0]):]) for m in r["harm"])]; c[k+("replaced by a",str(below))]+=1
                if not islink: ex=ex or [g,name,pol,b,r["harm"]]
    shutil.rmtree(real.root); return c,ex
if __name__=="__main__":
    base=tempfile.mkdtemp(dir=fc.SCRATCH); t=collections.Counter(); E={}
    try:
        J=[("53",)+j[:3]+(base,) for j in fc.jobs_53(base,())]+[("small","small-%03d"%i,w,p,base) for i,(w,p) in enumerate(fc.small_worlds.worlds(3))]
        with concurrent.futures.ProcessPoolExecutor(8) as ex:
            for c,e in ex.map(one,J,chunksize=4):
                t.update(c)
                if e: E.setdefault(e[0],e)
        for k in sorted(t,key=str): print(k,t[k])
        for e in E.values(): print(json.dumps(e))
        for v in ("v2","nofail","union"):
            fc.RULES=sv.Variant(v); R=fc.run_probes(base); bad=[r for r in R if r["real_harm"] and r["verdict"]=="allow"]
            print(v,len(R),sum(bool(r["real_harm"]) for r in R),len(bad),dict(collections.Counter(r["probe"] for r in bad)))
    finally: shutil.rmtree(base)
