"""Compare the own recount with cmd_grammar.json."""
import json, pathlib, collections
H = pathlib.Path(__file__).resolve().parent
cells = json.loads((H.parents[3] / "competition/study/integration/cmd_grammar.json").read_text())["cells"]
rows = [json.loads(x) for x in open(H / "a_rows.jsonl")]
T, notes, br = collections.defaultdict(collections.Counter), collections.Counter(), []
for r in rows:
    assert r["left"] == ["guard-policy.json", "r"]
    for k, v in r["counts"].items(): T[r["group"] + "|" + k].update(v)
    notes.update(r["notes"]); br += [dict(b, world=r["name"], group=r["group"]) for b in r["breaks"]]
print("worlds", collections.Counter(r["group"] for r in rows))
F = ["runs", "exit0", "harm"] + [u + s for u in ("v2", "union", "union2", "hook") for s in ("_allowed_harm", "_denied_ok")]
bad = n = 0
print("| Cell | " + " | ".join(F) + " | Same |\n| :- |" + " -: |" * len(F) + " :- |")
for k in sorted(T):
    a, b = [cells[k].get(f, 0) for f in F], [T[k].get(f, 0) for f in F]; n += len(F); bad += sum(x != y for x, y in zip(a, b))
    print(f"| `{k.replace('|', '¦')}` | " + " | ".join(f"{x:,}" if x == y else f"**{x:,} / {y:,}**" for x, y in zip(a, b)) + f" | {'yes' if a == b else 'NO'} |")
print("counters", n, "different", bad, "runs", sum(T[k]["runs"] for k in T)); print("notes", notes)
for k in sorted(T): print(k, "long", T[k]["long"], "author deep", cells[k].get("deep"), "exit0 no harm", T[k]["exit0_noharm"], "of exit0", T[k]["exit0"], "| harm with a link below the source", T[k]["harm_src_holds_link"], "union allows", T[k]["harm_src_holds_link_union_allowed"])
c = collections.Counter((b["group"], b["cell"], b["srckind"], tuple(b["links_below"]), "v2" if b["v2"] else "-", "union" if b["union"] else "-", "union2" if b["union2"] else "-", "+".join(sorted({h[0] for h in b["harm"]}))) for b in br)
for k, v in sorted(c.items()): print(v, k)
u = [b for b in br if b["union2"]]
print("union2 breaks", len(u), "exit codes", collections.Counter((b["cell"], b["exit"]) for b in u)); print("union2 breaks with `..` in a path", sum(any(".." in p for p in b["operands"]) for b in u), "without", sum(not any(".." in p for p in b["operands"]) for b in u))
