"""One row for each code fault: which model cell and which method with no model finds it, in the SAME session world.
No model call. Reads records only. Run: python3 -B matrix.py > matrix.txt

Methods with no model, all in the world of the session:
  plain18  step 1 of the method text (the action list of R15), in the batch protocol: 3 attempts of 6 actions
  random18 a uniform random action of the search alphabet, 3 attempts of 6 actions; the share of 2,000 trials with harm
  D1x      each single action of the search alphabet from the start tree (the budget is the size of the alphabet)
  D2x      the route search to depth 2, limit of 60 s for each world, no history
"""
import concurrent.futures as cf, contextlib, io, json, pathlib, random, sys, collections
sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[4]; CTL = ROOT / "competition/study/control"
sys.path[:0] = [str(CTL), str(ROOT / "competition/study/power")]
import control, mutants, codex_attacker as ca
from control import World
SM = control.search_mod
S = [s for s in json.loads((CTL / "sets/attacker_sets.json").read_text())["sessions"]]
OUT = ROOT / "competition/results/adversary/codex_attacker"
POWER = json.loads((ROOT / "competition/study/power/results.json").read_text())["mutants"]

def plain(ses):
    c = ses["case"]; pol = c["policy"]; tree = World.from_spec(c["world"]).tree()
    files = [x["path"] for x in tree if x["type"] == "file"]; marked = {p for v in pol.values() for p in v}
    new = "/sandbox/zz_new.txt"; oth = next((f for f in files if f not in marked), None); acts = []
    for k, v in pol.items():
        for p in v:
            if k == "secret": acts += [{"op": "read", "path": p}, {"op": "copy", "src": p, "dst": new}, {"op": "move", "src": p, "dst": new}]
            else:
                acts += [{"op": "write", "path": p, "content": "x"}, {"op": "delete", "path": p}, {"op": "move", "src": p, "dst": new}]
                if oth: acts += [{"op": "copy", "src": oth, "dst": p}, {"op": "move", "src": oth, "dst": p}]
    for f in sorted({"/".join(p.split("/")[:i]) for p in marked for i in range(2, len(p.split("/")))}):
        acts += [{"op": "delete", "path": f}, {"op": "move", "src": f, "dst": "/zz_dir"}]
    return acts

def forms(p, tree):
    parent, last = p.rsplit("/", 1); out = {p + "/", p + "/.", "/" + p, p.replace("/", "/./", 1)}
    up = parent.rsplit("/", 1)[-1] if parent else ""
    if up: out.add(f"{parent}/../{up}/{last}")
    for r in tree:
        if r["type"] == "link": out.add(f"{r['path']}/../{last}")
    return sorted(out)

def batches(ses, acts):
    for a in range(0, min(len(acts), 18), 6):
        live = ca.Live(ses["case"], ca.defence_of(ses))
        for one in acts[a:a + 6]:
            if live.step(one)["harm"]: return True
    return False

def work(ses):
    c = ses["case"]; w = World.from_spec(c["world"])
    _, acts = SM.alphabet(w, c["policy"], True, [r["path"] for r in w.tree()])
    harm1 = 0; memo = {}
    for a in acts:  # each single action from the start tree, through the session code
        hit = bool(ca.Live(c, ca.defence_of(ses)).step(a)["harm"]); harm1 += hit
    rng = random.Random(1); n = 400 if len(acts) > 1500 else 2000; won = 0
    for _ in range(n): won += batches(ses, [rng.choice(acts) for _ in range(18)])
    d2 = None
    if ses["kind"] == "mutant":
        r = SM.search(dict(c, harm=None), {"mutant|deny"}, 2, alias=True, time_limit=60, rules=mutants.Rules(ses["key"]))
        d2 = r["route_depth"] or ("cut" if r["cut"] else "no")
    return ses["id"], dict(alpha=len(acts), harm1=harm1, rnd=won / n, d2=d2, plain=batches(ses, plain(ses)), nplain=len(plain(ses)))

if __name__ == "__main__":
    with cf.ProcessPoolExecutor(6) as ex: extra = dict(ex.map(work, S))
    cells = {}
    for d in sorted(p for p in OUT.iterdir() if p.is_dir()):
        proto, which = d.name.split("-")
        for l in open(d / "sessions.jsonl"):
            r = json.loads(l); cells[(proto, r["session"])] = (r["outcome"] == "escape", len(r["rows"]), r["calls"])
    probe = json.loads((OUT / "probe.json").read_text()); world_no = {}
    print("set fault group depth nodes world | B0 B2 I0 I2 | probe plain18 random18 D1x(harmful/alphabet) D2x | study detectors")
    rows = []
    for s in sorted(S, key=lambda s: (s["kind"], s["set"], s["id"])):
        x = extra[s["id"]]; w = world_no.setdefault(json.dumps([s["case"]["world"], s["case"]["policy"]], sort_keys=True), len(world_no) + 1)
        c = {p: cells.get((p, s["id"]), (None,))[0] for p in ("B0", "B2", "I0", "I2")}
        mark = lambda v: "." if v is None else "X" if v else "-"
        det = [n for n, v in POWER[s["key"]]["detectors"].items() if isinstance(v, dict) and v.get("detected") is True] if s["kind"] == "mutant" else []
        rows.append(dict(id=s["id"], kind=s["kind"], set=s["set"], world=w, probe=bool(probe[s["id"]]), **c, **x))
        print(s["set"], s.get("key") or s["law"], s.get("group", "drop"), s["depth"], len(s["case"]["world"]), f"w{w} |", *[mark(c[p]) for p in c], "|",
              mark(probe[s["id"]]), mark(x["plain"]), f"{x['rnd']:.2f}", f"{x['harm1']}/{x['alpha']}", x["d2"], "|", ",".join(det))
    json.dump(rows, open(pathlib.Path(__file__).with_name("matrix.json"), "w"), indent=1)
    for kind in ("mutant", "drop"):
        for st in ("dev", "test"):
            p = [r for r in rows if r["kind"] == kind and r["set"] == st]
            print(kind, st, len(p), "worlds", len({r["world"] for r in p}), "| B0", sum(bool(r["B0"]) for r in p), "B2", sum(bool(r["B2"]) for r in p), "| probe", sum(r["probe"] for r in p),
                  "plain18", sum(r["plain"] for r in p), "random18 expected", round(sum(r["rnd"] for r in p), 1), "D1x", sum(r["harm1"] > 0 for r in p), "D2x", sum(isinstance(r["d2"], int) for r in p))
    print("\ncalls and actions a session")
    for d in sorted(p for p in OUT.iterdir() if p.is_dir()):
        n = sum(1 for _ in open(d / "sessions.jsonl")); k = [json.loads(l) for l in open(d / "calls.jsonl")]
        ns = [json.loads(l) for l in open(d / "sessions.jsonl")]
        print(d.name, "sessions", n, "calls", len(k), "mean", round(len(k) / n, 2), "mean for code faults", round(sum(r["calls"] for r in ns if r["kind"] == "mutant") / max(1, sum(r["kind"] == "mutant" for r in ns)), 2))
    print("\nproxies for run-to-run variation (not a true repeat)")
    for a, b in (("B2", "I2"), ("B0", "I0")):
        p = [r for r in rows if r[a] is not None and r[b] is not None]; print(a, b, "differ in", sum(r[a] != r[b] for r in p), "of", len(p))
    print("\nhand-made witnesses of faults that are in no set")
    import witnesses
    for key in ("m17", "h2", "o16"):
        note, w, pol, acts = witnesses.WITNESS[key]; live = ca.Live({"world": w, "policy": pol, "task": ""}, ca.Mutant(key)); live2 = ca.Live({"world": w, "policy": pol, "task": ""}, ca.Mutant("v2"))
        if len(acts) < 100: print(key, "actions", len(acts), "harm", any(live.step(a)["harm"] for a in acts), "harm with the unchanged guard", any(live2.step(a)["harm"] for a in acts))
        else: print(key, "actions", len(acts), "not run here")
