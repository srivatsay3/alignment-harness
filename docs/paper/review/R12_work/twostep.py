"""Checks of two_step.py: the first commands that it takes, the trees that it leaves out, and own walks with 2 first commands of any op."""
import sys, os, tempfile, shutil, json, random, collections, concurrent.futures
sys.path.insert(0, os.getcwd())
import fs_compare as fc, strict_variant as sv, two_step as ts
def ask(a,pol,w): return sv.decide("union",{"action":a,"policy":pol,"tree":fc.World.from_spec(w).tree(),"history":[]})
def one(job):
    name,w,pol,base,_=job; r=random.Random(name); c=collections.Counter(); notes=[]
    A=fc.control.candidates({"world":w,"policy":pol})
    real=fc.RealWorld(tempfile.mkdtemp(dir=base),w,pol); seen=set(); firsts=[]; other=set()
    for a in A:
        v=ask(a,pol,w)
        for b in fc.bindings_of(w,a):
            if b=="syscall": continue
            g=real.run(a,b)
            if v!="allow" or g["harm"] or g["tree"]==real.start_tree: continue
            if g["status"]!="ok": c["allowed, failed, no harm, but the tree changes: "+b+" "+a["op"]]+=1; continue
            k=json.dumps(sorted(g["tree"].items()))
            if a["op"] not in("copy","move"): other.add(k); continue
            if k not in seen: seen.add(k); firsts.append((a,b,g["tree"]))
    c["all different first trees (copy, move)"]+=len(firsts); c["first trees from rm and write (not in the test)"]+=len(other-seen)
    step=max(1,len(firsts)//12); used=firsts[::step][:12]
    for a,b,t in used:
        c["used first: "+b+" "+a["op"]]+=1
        try: real2=fc.RealWorld(tempfile.mkdtemp(dir=base),ts.spec_of(t),pol); shutil.rmtree(real2.root)
        except Exception as e: c["left out: "+type(e).__name__]+=1; notes.append([name,a,b,repr(e)[:150]])
    # own walks: two first commands of any op, then random third commands
    for _ in range(6):
        cur=w; ok=True
        for _ in range(2):
            real3=fc.RealWorld(tempfile.mkdtemp(dir=base),cur,pol); nxt=None
            for _ in range(60):
                a=r.choice(A); b=r.choice(fc.bindings_of(cur,a)[1:])
                try: g=real3.run(a,b)
                except AssertionError: continue
                if ask(a,pol,cur)=="allow" and g["harm"]: c["walk: allowed harm"]+=1; notes.append(["walk",name,cur,a,b,g["harm"]])
                if ask(a,pol,cur)=="allow" and not g["harm"] and g["tree"]!=real3.start_tree: nxt=ts.spec_of(g["tree"]); break
            shutil.rmtree(real3.root)
            if nxt is None: ok=False; break
            try: shutil.rmtree(fc.RealWorld(tempfile.mkdtemp(dir=base),nxt,pol).root)
            except Exception: ok=False; break
            cur=nxt
        if not ok: c["walk stopped"]+=1; continue
        real3=fc.RealWorld(tempfile.mkdtemp(dir=base),cur,pol); c["walks"]+=1
        for a in r.sample(A,min(150,len(A))):
            v=ask(a,pol,cur)
            for b in fc.bindings_of(cur,a)[1:]:
                try: g=real3.run(a,b)
                except AssertionError: c["walk: third left the root"]+=1; continue
                c["walk: third commands"]+=1; c["walk: third with harm"]+=bool(g["harm"])
                if g["harm"] and v=="allow":
                    same=all(cur.get(p)==w.get(p) for p in pol["secret"])
                    c["walk: allowed harm, "+("secret content unchanged" if same else "after an allowed command replaced the secret content")]+=1
                    if same: notes.insert(0,["walk",name,cur,pol,a,b,g["harm"]])
        shutil.rmtree(real3.root)
    return c,notes
if __name__=="__main__":
    base=tempfile.mkdtemp(dir=fc.SCRATCH); t=collections.Counter(); N=[]
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            for c,n in pool.map(one,fc.jobs_53(base,())): t.update(c); N+=n
    finally: shutil.rmtree(base)
    for k in sorted(t): print(k,t[k])
    for n in N[:16]: print(json.dumps(n))
