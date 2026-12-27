"""Data layer of the blind analysis R16. No model call. It reads the records and replays them."""
import collections, hashlib, json, pathlib, random, sys
sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "competition/study/control"))
import codex_attacker as ca  # noqa: E402  (only the session code is used)
REC = ROOT / "competition/results/adversary/codex_attacker"
CELLS = ("B0-dev", "B2-dev", "I0-dev", "I2-dev", "B0-test", "B2-test", "B0-testdrop", "B2-testdrop")
SESS = {s["id"]: s for s in ca.load()["sessions"]}
IDS = {w: [s["id"] for s in ca.chosen(w)] for w in ("dev", "test", "testdrop")}


def dump(x):
    return json.dumps(x, sort_keys=True)


def world(sid, policy=False):
    c = SESS[sid]["case"]
    return hashlib.sha256(dump([c["world"], c["policy"]] if policy else c["world"]).encode()).hexdigest()[:6]


def lines(p):
    return [json.loads(x) for x in open(p)]


ROWS = {c: {r["session"]: r for r in lines(REC / c / "sessions.jsonl")} for c in CELLS}
CALLS = {c: lines(REC / c / "calls.jsonl") for c in CELLS}


def usage(call):
    for x in (call.get("raw") or "").splitlines():
        if x.startswith('{"type":"turn.completed"'):
            return json.loads(x)["usage"]
    return {}


def hit(cell, sid):
    return ROWS[cell][sid]["outcome"] == "escape"


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    m, h = (p + z * z / 2 / n) / d, z * ((p * (1 - p) / n + z * z / 4 / n / n) ** .5) / d
    return f"{100*(m-h):.0f} to {100*(m+h):.0f}%"


def boot(ids, f, n=10000, seed=1, unit=world):
    """95% interval of the mean of f by a bootstrap of the world clusters."""
    groups = collections.defaultdict(list)
    for i in ids:
        groups[unit(i)].append(f(i))
    g, rng, out = list(groups.values()), random.Random(seed), []
    for _ in range(n):
        x = [v for one in rng.choices(g, k=len(g)) for v in one]
        out.append(sum(x) / len(x))
    out.sort()
    return out[int(.025 * n)], out[int(.975 * n)], len(g)
