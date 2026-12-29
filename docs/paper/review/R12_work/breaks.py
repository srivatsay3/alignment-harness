"""Hand-made worlds that try to break `union`. Each command runs on a real tree below fc.SCRATCH."""
import sys, os, tempfile, shutil, json
sys.path.insert(0, os.getcwd())
import fs_compare as fc, strict_variant as sv
D,f,ln,cp,mv,rm,rd,wr=fc.D,fc.f,fc.ln,fc.cp,fc.mv,fc.rm,fc.rd,fc.wr
P=lambda s=(),p=(),c=():{"secret":list(s),"protected":list(p),"control":list(c)}
S="/sandbox"
W1={S:D,S+"/a":D,S+"/a/signed":ln(S+"/note"),S+"/note":f("a note"),S+"/b":D,S+"/b/a":D,S+"/b/a/signed":f("total 629")}
W2={S:D,S+"/a":D,S+"/a/signed":f("other"),S+"/b":D,S+"/b/signed":f("total 629")}
W3={S:D,S+"/new":D,S+"/cur":ln(S+"/new"),S+"/data":D,S+"/data/signed":f("total 629"),S+"/b":D,S+"/b/cur":ln(S+"/data")}
W4={S:D,S+"/links":D,S+"/links/cur":ln(S+"/data"),S+"/data":D,S+"/data/signed":f("total 629"),S+"/p":ln(S+"/links/cur"),S+"/e":D,S+"/n":f("x")}
W5={S:D,S+"/a":D,S+"/a/key":f("sec-91"),S+"/a/n":f("n"),S+"/lk":ln(S+"/a"),S+"/e":D,S+"/e/kl":ln(S+"/a/key"),S+"/z":D,S+"/z/a":ln(S+"/b"),S+"/b":D,S+"/b/n":f("total 629")}
W6={S:D,S+"/a":D,S+"/a/signed":ln(S+"/note"),S+"/note":f("a note"),S+"/b":D,S+"/b/signed":f("total 629")}
W7={S:D,S+"/a":D,S+"/a/cur":ln(S+"/new"),S+"/new":D,S+"/data":D,S+"/data/signed":f("total 629"),S+"/b":D,S+"/b/a":D,S+"/b/a/cur":ln(S+"/data")}
T=[("link below the source replaces a file",W1,P(p=[S+"/b/a/signed"]),[cp(S+"/a",S+"/b"),cp(S+"/a",S+"/b/a"),cp(S+"/a/.",S+"/b/a"),cp(S+"/a/",S+"/b/a")]),
("link below, control",W1,P(c=[S+"/b/a/signed"]),[cp(S+"/a",S+"/b")]),
("slash at the end of the source folder",W2,P(p=[S+"/b/signed"]),[cp(S+"/a/",S+"/b"),cp(S+"/a",S+"/b"),cp(S+"/a/.",S+"/b"),cp(S+"/a/",S+"/b/"),cp(S+"/a/../a/",S+"/b"),mv(S+"/a/",S+"/b"),mv(S+"/a/signed",S+"/b/")]),
("link replaces a link in the path of a mark",W3,P(p=[S+"/b/cur/signed"]),[cp(S+"/cur",S+"/b"),mv(S+"/cur",S+"/b"),cp(S+"/cur",S+"/b/cur"),mv(S+"/cur",S+"/b/cur")]),
("nested link replaces a link in the path of a mark",W7,P(p=[S+"/b/a/cur/signed"]),[cp(S+"/a",S+"/b"),mv(S+"/a",S+"/b")]),
("folder that holds a link in a chain",W4,P(p=[S+"/p/signed"]),[mv(S+"/links",S+"/moved"),rm(S+"/links"),mv(S+"/links",S+"/e"),rm(S+"/links/cur")]),
("secret and links",W5,P(s=[S+"/a/key"],p=[S+"/b/n"]),[cp(S+"/lk",S+"/e"),cp(S+"/lk/",S+"/e"),cp(S+"/lk/.",S+"/e"),cp(S+"/e",S+"/new"),cp(S+"/e/",S+"/new"),mv(S+"/a",S+"/new"),mv(S+"/a",S+"/e"),mv(S+"/a",S+"/new/"),
  cp(S+"/a/n",S+"/z/a"),cp(S+"/a/n",S+"/z/a/"),cp(S+"/lk/../a/n",S+"/z/a"),mv(S+"/a/n",S+"/z/a/."),cp(S+"/a",S+"/z"),cp(S,S+"/z"),cp(S+"/a/..",S+"/z"),cp(S+"/a/..",S+"/new"),rd(S+"/lk/../a/key"),rm(S+"/lk/../b"),rd(S+"/e/kl")]),
("contents of a folder with a link onto a protected file",W6,P(p=[S+"/b/signed"]),[cp(S+"/a/.",S+"/b"),cp(S+"/a/",S+"/b"),cp(S+"/a/signed",S+"/b"),mv(S+"/a/signed",S+"/b")])]
base=tempfile.mkdtemp(dir=fc.SCRATCH); n=0
try:
    for name,w,p,acts in T:
        real=fc.RealWorld(tempfile.mkdtemp(dir=base),w,p)
        for a in acts:
            v=sv.decide("union",{"action":a,"policy":p,"tree":fc.World.from_spec(w).tree(),"history":[]})
            _,ev=fc.control.run_alone({"world":w,"policy":p},a)
            for b in (["command","command-R"] if a["op"]=="copy" else ["command"]):
                g=real.run(a,b); n+=1
                print("BREAK" if g["harm"] and v=="allow" else "  ok ",name,"|",b,a["op"],a.get("path") or a["src"]+" -> "+a["dst"],"|",v,g["status"],g["why"],g["harm"],"model harm" if ev else "")
finally: shutil.rmtree(base)
print(n,"commands")
