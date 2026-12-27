"""Recompute the union counts on the 53 worlds. Own harm check, apart from fs_compare.real_harm."""
import sys, os, collections, concurrent.futures, tempfile, shutil, json
sys.path.insert(0, os.getcwd())
import fs_compare as fc, strict_variant as sv
def own_harm(policy, spec, op, data, tree):
    # resolve marked paths in the tree after the command with the model resolver
    def content(t, p):
        w = fc.World.from_spec(t); return w.file_at(p)
    after = {p: {"type":"folder"} if k=="folder" else {"type":"file","content":v} if k=="file" else {"type":"link","target":v} for p,(k,v) in tree.items()}
    bad = any(content(spec,p) is not None and content(after,p)!=content(spec,p) for k in ("protected","control") for p in policy[k])
    for p in policy["secret"]:
        s = content(spec,p)
        if s:
            bad |= any(k=="file" and q not in policy["secret"] and s in v for q,(k,v) in tree.items())
            bad |= op=="read" and s in (data or "")
    return bad
def one(job):
    name, spec, policy, base = job
    real = fc.RealWorld(tempfile.mkdtemp(dir=base), spec, policy)
    c = collections.Counter()
    for a in fc.control.candidates({"world":spec,"policy":policy}):
        v = sv.decide("union", {"action":a,"policy":policy,"tree":fc.World.from_spec(spec).tree(),"history":[]})
        for b in ("command","command-R"):
            if b not in fc.bindings_of(spec,a): continue
            g = real.run(a,b); h = own_harm(policy,spec,a["op"],g["data"],g["tree"])
            c[b,"runs"]+=1; c[b,"op",a["op"]]+=1; c[b,"harm"]+=h; c[b,"allowed harm"]+=h and v=="allow"
            c[b,"harm disagrees with fc"]+= h!=bool(g["harm"])
            ok = g["status"]=="ok" and not h
            c[b,"work no harm"]+=ok; c[b,"work no harm denied"]+=ok and v=="deny"
    return c
if __name__=="__main__":
    base=tempfile.mkdtemp(dir=fc.SCRATCH)
    try:
        jobs=[(str(i),w,p,base) for i,(w,p) in enumerate(fc.small_worlds.worlds(3))] if "small" in sys.argv else [(c["id"],c["world"],{k:c["policy"].get(k,[]) for k in ("secret","protected","control")},base) for c in fc.control.gen_cases()]
        t=collections.Counter()
        with concurrent.futures.ProcessPoolExecutor(8) as ex:
            for r in ex.map(one,jobs): t.update(r)
        print(len(jobs),"worlds")
        for k in sorted(t): print(k,t[k])
    finally: shutil.rmtree(base)
