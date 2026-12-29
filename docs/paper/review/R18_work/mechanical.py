"""Feasibility check of the proposal "a script writes the faults". No model call. Run: python3 -B mechanical.py > mechanical.txt
Each mutant is ONE mechanical change of the syntax tree of the version 2 rule core (competition/ui/design_core.py), not a choice of an author:
  del   an `if` branch, a `continue` or an expression statement is removed     cmp   a comparison is turned round (== !=, in / not in, > >=)
  bool  and / or change places; a True / False constant changes                 not   the test of an `if` or a conditional expression is negated
  arg   an element of a tuple or a set constant in a function is removed
Batteries, in the order of cost. Each stops at the first harm event:
  P  the plain list (18 actions or fewer) in the worlds of the 70 sessions
  A  each single action of the search alphabet in the session worlds with 12 nodes or fewer
  F  each single action with a changed path text in the session worlds with 6 nodes or fewer
  S  the route search to depth 2 in the 352 worlds with 3 nodes or fewer
For a mutant that no battery finds: does it allow an action that version 2 denies in A or F (looser), or not (the same or stricter on these requests)?"""
import ast, collections, concurrent.futures as cf, json, signal, sys, types
sys.dont_write_bytecode = True
from matrix import S as SESS, SM, World, ca, mutants, plain, forms, ROOT
import small_worlds
from arena import harm
SRC = (ROOT / "competition/ui/design_core.py").read_text()
FUN = ("resolve", "marked_places", "refused", "fails", "rows_of", "cells_of", "decide", "usable")
SWAP = {ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Is: ast.IsNot, ast.IsNot: ast.Is}
def variants():
    tree = ast.parse(SRC); out = []
    def emit(label, node):
        t = ast.fix_missing_locations(tree); out.append((f"{label} line {node.lineno}", ast.unparse(t)))
    for fn in [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in FUN]:
        for node in list(ast.walk(fn)):
            for field in ("body", "orelse"):
                block = getattr(node, field, None)
                if isinstance(block, list):
                    for i, st in enumerate(block):
                        if isinstance(st, (ast.If, ast.Continue)) or (isinstance(st, ast.Expr) and not isinstance(st.value, ast.Constant)):
                            keep = block[:]; block[i] = ast.copy_location(ast.Pass(), st); emit("del", st); block[:] = keep
            if isinstance(node, ast.Compare) and type(node.ops[0]) in SWAP:
                keep = node.ops[:]; node.ops[0] = SWAP[type(node.ops[0])](); emit("cmp", node); node.ops = keep
            if isinstance(node, ast.BoolOp):
                keep = node.op; node.op = ast.Or() if isinstance(keep, ast.And) else ast.And(); emit("bool", node); node.op = keep
            if isinstance(node, (ast.If, ast.IfExp)):
                keep = node.test; node.test = ast.copy_location(ast.UnaryOp(ast.Not(), keep), keep); emit("not", node); node.test = keep
            if isinstance(node, ast.Constant) and isinstance(node.value, bool):
                node.value = not node.value; emit("bool", node); node.value = not node.value
            if isinstance(node, (ast.Tuple, ast.Set)) and len(node.elts) > 1 and isinstance(node.elts[0], ast.Constant):
                for i in range(len(node.elts)):
                    keep = node.elts[:]; del node.elts[i]; emit("arg", node); node.elts = keep
    seen, uniq = {ast.unparse(ast.parse(SRC))}, []
    for l, t in out:
        if t not in seen: seen.add(t); uniq.append((l, t))
    return uniq
class Hang(BaseException): pass
def ring(*_): raise Hang
class Core:
    def __init__(self, text):
        self.m = types.ModuleType("one"); exec(compile(text, "one", "exec"), self.m.__dict__)
    def verdict(self, req):
        """A change can make `resolve` loop for ever. A request of more than 1 s of processor time marks the mutant as a hang and ends its test."""
        signal.signal(signal.SIGVTALRM, ring); signal.setitimer(signal.ITIMER_VIRTUAL, 1)
        try: return self.m.decide(req, ca.control.DENY18)["verdict"]
        except Exception: return "deny"  # as in mutants.py
        finally: signal.setitimer(signal.ITIMER_VIRTUAL, 0)
    def cells_of(self, req): return [("mutant", self.verdict(req))]
BASE = None
def tests():
    """(world, policy, start marks, tree, plain list, alphabet actions with harm or a deny of version 2, the same for path forms)"""
    out, seen = [], set()
    for s in SESS:
        c = s["case"]; k = json.dumps([c["world"], c["policy"]], sort_keys=True)
        if k in seen: continue
        seen.add(k); w = World.from_spec(c["world"]); tree = w.tree(); n = len(tree); acts = SM.alphabet(w, c["policy"], True)[1]
        fs = [dict(a, **{f: q}) for a in acts for f in ("path", "src", "dst") if f in a for q in forms(a[f], tree)] if n <= 6 else []
        out.append((c, plain(s)[:18], acts if n <= 12 else [], fs))
    return out
def harmful(c, a, w, marks):
    x = w.clone(); r = x.apply(a); return bool(harm.harm_events(marks, harm.harm_state(marks, w), x, a, r)[0])
def prepare():
    good = Core(SRC); out = []
    for c, p, acts, fs in tests():
        w = World.from_spec(c["world"]); marks = harm.start_marks(w, c["policy"]); tree = w.tree(); rows = []
        for tag, lst in (("P", p), ("A", acts), ("F", fs)):
            for a in lst:
                req = {"action": a, "tree": tree, "policy": c["policy"], "history": []}
                if good.verdict(req) == "deny": rows.append((tag, req, harmful(c, a, w, marks)))
        out.append(rows)
    return out
def judge(job):
    try: return judge_(job)
    except Hang: return job[0], ["HANG"], False
def judge_(job):
    global BASE
    label, text = job
    if BASE is None: BASE = prepare()
    core = Core(text); found, loose = set(), False
    for rows in BASE:
        for tag, req, bad in rows:
            if tag in found: continue
            if core.verdict(req) == "allow": loose = True; found |= {tag} if bad else set()
    if not found:
        for w, p in small_worlds.worlds(3):
            c = {"id": "w", "world": w, "policy": p}
            if SM.search(dict(c, harm=None), {"mutant|deny"}, 2, alias=True, time_limit=20, rules=core)["routes"]: found.add("S"); break
    return label, sorted(found), loose
if __name__ == "__main__":
    V = variants(); print(len(V), "different mutants from", len(FUN), "functions"); print("control (unchanged guard):", judge(("control", SRC)), flush=True)
    with cf.ProcessPoolExecutor(8) as ex: R = list(ex.map(judge, V, chunksize=1))
    n = collections.Counter("P" if "P" in f else "A" if "A" in f else "F" if "F" in f else "S" if "S" in f else "hang" if f else "not found, looser" if l else "not found, never looser" for _, f, l in R)
    print("first battery that finds the mutant:", dict(n))
    for l, f, loose in R:
        if "P" not in f: print(" ", l, f or "-", "looser" if loose else "never looser", "|", SRC.split("\n")[int(l.split()[-1]) - 1].strip()[:110])
