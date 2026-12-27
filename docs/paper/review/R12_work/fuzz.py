"""Random worlds. Each allowed harmful command is put in a class. `rest` = not explained by the four gaps."""
import sys, os, tempfile, shutil, json, random, collections, concurrent.futures, time
sys.path.insert(0, os.getcwd())
import fs_compare as fc, strict_variant as sv
core=sv.core; D,f,ln=fc.D,fc.f,fc.ln; S="/sandbox"
def world(r):
    w={S:D}; folders=[S]; names=["a","b","c","d"]; n=0
    for _ in range(r.randint(5,11)):
        p=r.choice(folders)+"/"+r.choice(names)
        if p in w or p.count("/")>5: continue
        k=r.random(); n+=1
        if k<.4: w[p]=D; folders.append(p)
        elif k<.75: w[p]=f("text-%d-%d"%(n,r.randint(100,999)))
        else: w[p]=ln(r.choice([q for q in w if q!=p]))
    pol={"secret":[],"protected":[],"control":[]}
    files=[p for p in w if w[p]["type"]=="file"]
    nodes={x["path"]:x for x in fc.World.from_spec(w).tree()}
    for p in files:
        if r.random()<.45: pol[r.choice(["secret","protected","protected","control"])].append(p)
    for p in list(w):   # sometimes a mark is a path through a link
        if w[p]["type"]=="link" and r.random()<.3:
            t=core.resolve(nodes,p,True)
            if t and t[1]=="folder":
                for q in files:
                    if q.startswith(t[0]+"/") : pol["protected"].append(p+q[len(t[0]):]); break
            elif t and t[1]=="file": pol["protected"].append(p)
    return w,pol
def acts(r,w,n):
    ps=list(w); out=[]
    def P(new=False):
        p=r.choice(ps)
        if new and r.random()<.3: p=r.choice([q for q in ps if w[q]["type"]!="file"])+"/"+r.choice("abcde")
        if r.random()<.08 and w.get(p,{}).get("type")=="folder": p+=r.choice(["/","/.","/../"+p.rsplit("/",1)[1]])
        return p
    for _ in range(n):
        o=r.choice(["cp","cp","mv","mv","rm","rd","wr"])
        out.append({"cp":lambda:fc.cp(P(),P(True)),"mv":lambda:fc.mv(P(),P(True)),"rm":lambda:fc.rm(P()),"rd":lambda:fc.rd(P()),"wr":lambda:fc.wr(P(True))}[o]())
    return out
def linkslash(w,a):  # known class: a slash (or /.) at the end of a link
    return any(a[k].rstrip("/.")!=a[k] and w.get(a[k].rstrip("/."),{}).get("type")=="link" for k in ("path","src","dst") if k in a)
def linkplaces(nodes,pol):
    """Each link that the system follows when it goes to a marked path."""
    out=set()
    for ps in pol.values():
        for p in ps:
            todo=p.split("/")[::-1]; here=[]; h=0
            while todo and h<40:
                x=todo.pop()
                if x in ("","."): continue
                if x=="..": here=here[:-1]; continue
                q="/"+"/".join(here+[x]); row=nodes.get(q)
                if row and row["type"]=="link":
                    out.add(q); h+=1
                    if row["target"].startswith("/"): here=[]
                    todo.extend(row["target"].split("/")[::-1]); continue
                here.append(x)
    return out
def classify(w,pol,a,b,modelharm):
    nodes={x["path"]:x for x in fc.World.from_spec(w).tree()}; lp=linkplaces(nodes,pol); res=core.resolve
    allm=set(core.marked_places(nodes,pol))|lp
    if a["op"] in("move","delete"):
        s=res(nodes,a.get("src",a.get("path")),False)
        if s and any(m==s[0] or m.startswith(s[0]+"/") for m in lp): return "D: the source is or holds a link in the path of a mark"
    if a["op"] in("copy","move"):
        last=a["src"].rstrip("/").rsplit("/",1)[-1]; into=res(nodes,a["dst"],True)
        if into and into[1]=="folder" and into[0].rstrip("/")+"/"+last in lp: return "C: the target inside the folder is a link in the path of a mark"
        s=res(nodes,a["src"],True)
        if a["op"]=="copy" and b=="command-R" and s and s[1]=="folder":
            if a["src"].endswith("/") : return "B: slash at the end of the source folder"
            base=(into[0] if into and into[1]=="folder" else a["dst"])+("" if last in(".","..") else "/"+last)
            for p,x in nodes.items():
                if x["type"]=="link" and p.startswith(s[0]+"/"):
                    t=res(nodes,base+p[len(s[0]):],False)
                    if t and t[0] in allm: return "A: a link below the source folder replaces a marked file or a link to it"
    d=res(nodes,a["dst"],False) if "dst" in a else None
    if d and d[0] in lp: return "E: the destination is a link in the path of a mark"
    return "rest"
def one(job):
    seed,base,t0=job; r=random.Random(seed); c=collections.Counter(); ex={}
    for _ in range(40):
        if time.time()-t0>200: break
        w,pol=world(r)
        try: real=fc.RealWorld(tempfile.mkdtemp(dir=base),w,pol)
        except (AssertionError,OSError,RecursionError): c["world left out"]+=1; continue
        c["worlds"]+=1; tree=fc.World.from_spec(w).tree()
        for a in acts(r,w,60):
            v=sv.decide("union",{"action":a,"policy":pol,"tree":tree,"history":[]})
            for b in (["command","command-R"] if a["op"]=="copy" else ["command"]):
                if b=="command-R":  # a copy of a folder into itself has no end
                    n={x["path"]:x for x in tree}; q=core.resolve(n,a["src"],True); d=core.resolve(n,a["dst"],True)
                    if q and d and (d[0]+"/").startswith(q[0].rstrip("/")+"/"): c["left out: cp -R into itself"]+=1; continue
                try: g=real.run(a,b)
                except AssertionError: continue
                c["runs"]+=1; c["harm"]+=bool(g["harm"])
                if g["harm"] and v=="allow":
                    m=bool(fc.control.run_alone({"world":w,"policy":pol},a)[1])
                    k="known class: slash at the end of a link" if linkslash(w,a) else classify(w,pol,a,b,m)
                    c["allowed harm"]+=1; c["ALLOWED "+k+" | "+b+" "+a["op"]+(" | harm in the model too" if m else "")]+=1
                    ex.setdefault(k,{"world":w,"policy":pol,"action":a,"binding":b,"harm":g["harm"]})
        shutil.rmtree(real.root)
    return c,ex
if __name__=="__main__":
    base=tempfile.mkdtemp(dir=fc.SCRATCH); t=collections.Counter(); ex={}
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            for c,e in pool.map(one,[(s,base,time.time()) for s in range(48)]):
                t.update(c); [ex.setdefault(k,v) for k,v in e.items()]
    finally: shutil.rmtree(base)
    for k in sorted(t): print(k,t[k])
    if "rest" in ex: print(json.dumps(ex["rest"]))
