"""R31. The `mv` commands where the two tests of a failed action differ. Model only: no command runs, no tree on disk.
For each two-source `mv` of the set that `v2` allows with no failed action: does the arena model fail only after the first action?"""
import collections, pathlib, random, sys
I = pathlib.Path(__file__).resolve().parents[4] / "competition/study/integration"
sys.path.insert(0, str(I / "guardproc"))
import list_requests as rq
import fail_reasons as fr
cg, fc, sv = rq.cg, rq.fc, rq.sv
for which in ("main", "small", "new"):
    n = collections.Counter(); why = collections.Counter()
    for group, index, name, spec, policy, base in rq.jobs("/nonexistent", [which]):
        if fc.leaves_root(spec):
            continue
        tree = fc.World.from_spec(spec).tree()
        acts = fc.control.candidates({"world": spec, "policy": policy})
        pairs = [(a["src"], a["dst"]) for a in acts if a["op"] == "move"]
        isdir = lambda d: d == "/" or fc.kind_at(spec, d, True) == "folder"
        sources = sorted({s for s, _ in pairs}); folders = sorted({d for _, d in pairs if isdir(d)})
        triples = [(a, b, d) for a in sources for b in sources if a != b for d in folders]
        if len(triples) > cg.TRIPLES:
            triples = random.Random(index).sample(triples, cg.TRIPLES)
        for t in triples:
            A = rq.actions_of("move", t)
            R = [{"action": a, "policy": policy, "tree": tree, "history": []} for a in A]
            if any(fr.reasons(r) for r in R) or any(sv.decide("v2", r) != "allow" for r in R):
                continue
            n["plain_works"] += 1
            w = fc.World.from_spec(spec)
            seq = [w.apply(a) for a in A]
            alone = [fc.World.from_spec(spec).apply(a)["status"] for a in A]
            if any(x["status"] != "ok" for x in seq):
                n["a step fails in sequence"] += 1
                n["first step fails"] += seq[0]["status"] != "ok"
                n["each action alone works"] += all(x == "ok" for x in alone)
                n["the same place two times"] += fc.model_place(fc.World.from_spec(spec), t[0], False)[0] == fc.model_place(fc.World.from_spec(spec), t[1], False)[0]
                why[str({k: v for k, v in seq[1].items() if k != "status"})[:90]] += 1
    print(which, dict(n), why.most_common(4))
