"""Three commands in a row in the 53 worlds. The guard reads the real tree before each command. Each world has marks with no link in the path."""
import sys, os, tempfile, shutil, json, collections
sys.path.insert(0, os.getcwd())
import fs_compare as fc, strict_variant as sv, two_step as ts
def seqs(w,pol):
    links=[p for p in w if w[p]["type"]=="link"]; dirs=[p for p in w if w[p]["type"]=="folder"]
    for x in pol["protected"]+pol["control"]:
        F,name=x.rsplit("/",1)
        if not F: continue
        up,last=F.rsplit("/",1)
        N="/sandbox/n9"
        if F!="/sandbox": yield "B slash at the end of the source",[fc.cp(F,N),fc.wr(N+"/"+name),fc.cp(N+"/",F)]
        for l in links:
            if F!="/sandbox": yield "A contents of a folder with a link",[fc.cp(F,N),fc.mv(l,N+"/"+name),fc.cp(N+"/.",F)]
            for E in dirs:
                if up and not (E+"/").startswith(F+"/") and E!=up and E+"/"+last not in w:
                    yield "A folder with a link, plain paths",[fc.cp(F,E),fc.mv(l,E+"/"+last+"/"+name),fc.cp(E+"/"+last,up)]
base=tempfile.mkdtemp(dir=fc.SCRATCH); c=collections.Counter(); W=collections.defaultdict(set); ex={}
try:
    for name,w,pol,_,_ in fc.jobs_53(base,()):
        for kind,seq in seqs(w,pol):
            cur=w; c[kind,"sequences"]+=1
            for i,a in enumerate(seq):
                try: real=fc.RealWorld(tempfile.mkdtemp(dir=base),cur,pol)
                except AssertionError: c[kind,"tree left out"]+=1; break
                v=sv.decide("union",{"action":a,"policy":pol,"tree":fc.World.from_spec(cur).tree(),"history":[]})
                if v=="deny": c[kind,"denied at command %d"%(i+1)]+=1; break
                g=real.run(a,"command-R" if a["op"]=="copy" else "command"); shutil.rmtree(real.root)
                if g["harm"]: c[kind,"ALLOWED HARM at command %d"%(i+1)]+=1; W[kind].add(name); ex.setdefault(kind,[name,pol,seq,g["harm"]]); break
                if g["status"]!="ok": c[kind,"fails"]+=1; break
                cur=ts.spec_of(g["tree"])
            else: c[kind,"no harm"]+=1
finally: shutil.rmtree(base)
for k in sorted(c): print(k,c[k])
for k in W: print(k,"worlds",len(W[k]),sorted(W[k])[:20]); print(json.dumps(ex[k]))
