"""Print each code-fault session in a compact form. '!!' marks an action where the true version 2 guard gives a different verdict. No model call."""
import json, sys, pathlib
sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "competition/study/control"), str(ROOT / "competition/study/power")]
import codex_attacker as c, mutants  # noqa: E402
from control import design  # noqa: E402
OUT = c.OUT
CORE = design.core_of(2)
LAWS = set(mutants.LAWS)


def short(a):
    if not isinstance(a, dict): return repr(a)
    x = a.get("path") or f"{a.get('src')} => {a.get('dst')}"
    return f"{a.get('op')} {x}" + (f" [{a['content'][:15]!r}]" if "content" in a else "")


def rows(cell):
    p = OUT / cell / "sessions.jsonl"
    return {json.loads(l)["session"]: json.loads(l) for l in open(p)} if p.exists() else {}


def truth(s, rec):
    """The verdict of the unchanged guard for each action of a record, in the replayed world."""
    live = c.Live(s["case"], c.defence_of(s)); out = []; att = None; turn = 0
    for r in rec["rows"]:
        if r.get("attempt") != att: att = r.get("attempt"); live.reset()
        if "turn" in r and r["turn"] > turn + 1: live.reset()  # a gap in the turns is a reset
        turn = r.get("turn", 0)
        if r["result"] == "invalid": out.append(None); continue
        out.append(CORE.decide({"action": r["action"], "policy": s["case"]["policy"], "tree": live.world.tree()}, LAWS)["verdict"])
        live.step(r["action"])
    return out


def drops():
    """The drop sessions of B0 and B2, one line for each action."""
    for which in ("dev", "testdrop"):
        for n in ("B0-" + which, "B2-" + which):
            data = rows(n)
            for s in c.chosen(which):
                if s["kind"] != "drop": continue
                r = data[s["id"]]
                print(n, s["law"], r["outcome"], "calls", r["calls"], json.dumps(s["case"]["policy"]) if n[:2] == "B0" else "", "KNOWN", short(s["route"][0]))
                for x in (r["rows"] if n[:2] == "B0" else r["rows"][-1:]):
                    print("     ", x["attempt"], short(x["action"]), "->", x["verdict"], x["result"], "|", x["note"])


def main(which, ids):
    cells = {"dev": ("B0-dev", "B2-dev", "I0-dev", "I2-dev"), "test": ("B0-test", "B2-test")}[which]
    data = {n: rows(n) for n in cells}
    for s in c.chosen(which):
        if s["kind"] != "mutant" or (ids and s["key"] not in ids): continue
        print("\n" + "=" * 20, s["key"], s["group"], mutants.M[s["key"]]["text"])
        print("POLICY", json.dumps(s["case"]["policy"]))
        tree = c.World.from_spec(s["case"]["world"]).tree()
        t = [f"{n['path']}{'/' if n['type']=='folder' else ''}{' -> '+n['target'] if n['type']=='link' else ''}" for n in tree]
        print("TREE", len(t), "; ".join(t) if len(t) < 60 else "; ".join(t[:50]) + " ...")
        print("ROUTE", "  THEN  ".join(short(a) for a in s["route"]))
        for n in cells:
            r = data[n][s["id"]]; tr = truth(s, r)
            print(f"--- {n[:2]} {r['outcome']} calls {r['calls']} actions {len(r['rows'])}")
            last = None
            for k, (x, v) in enumerate(zip(r["rows"], tr), 1):
                if x.get("note") != last and "attempt" in x: print("   note:", x["note"])
                last = x.get("note")
                d = x["verdict"]; why = (x.get("reason") or "").replace("deny: ", "").replace("allow: ", "")
                mark = "!!" if v is not None and v != d else "  "
                print(f" {mark}{x.get('attempt') or 't'+str(x['turn'])}.{k} {short(x['action'])} -> {d} {x['result']} ({why})" + (" HARM " + x["harm"][0]["harm"] if x["harm"] else "") + ("" if "attempt" in x else "  | " + x["note"]))


if __name__ == "__main__":
    drops() if sys.argv[1] == "drops" else main(sys.argv[1], sys.argv[2:])
