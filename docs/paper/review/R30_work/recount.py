"""R30: count the next set and the split by failed model action again, from the records of each world.

It reads stored JSON only. It imports no program of the study and runs no command.
Usage: python3 -B recount.py
"""
import collections
import gzip
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[4]
INT = ROOT / "competition/study/integration"
NX, GP = INT / "nextset", INT / "guardproc"
C = collections.Counter
SETS = {"405 worlds": ("53_worlds", "small_worlds"), "12 new worlds": ("new_worlds",)}
PAIRS = {"v2": "procplain", "v2forms": "procforms", "pyprobe": "procprobe"}
UN = ("v2", "union", "union2", "hook", "strictplain", "v2forms", "pyprobe", "denyall", "procplain", "procforms", "procprobe")
compared, bad = C(), []


def eq(topic, what, mine, theirs):
    compared[topic] += 1
    if mine != theirs:
        bad.append((topic, what, mine, theirs))


def load(p):
    return json.loads(gzip.open(p, "rt").read() if p.suffix == ".gz" else p.read_text())


def recs(folder, which):
    return {(g, p.name.split(".")[0]): load(p) for g in SETS[which] for p in sorted((folder / g).glob("*.json*"))}


def plain(row):
    return {k: v for k, v in row.items() if "|" in k and "#" not in k and not k.startswith(("fast|", "extra|"))}


def pre(row, p):
    return {k[len(p):]: v for k, v in row.items() if k.startswith(p) and "#" not in k}


def add(rows):
    out = {}
    for r in rows:
        for k, v in r.items():
            out.setdefault(k, C()).update(v)
    return out


def tot(cells, sel=lambda k: True):
    t = C()
    for k, v in cells.items():
        if sel(k):
            t.update(v)
    return t


def kind(k):
    _, part, _, _, s, d = k.split("|")
    if part == "base":
        return "base"
    side = "source or the one path" if s else "destination"
    return ("root as the " if part == "root" else (s or d) + " on the ") + side


def num(s):
    return int(s.replace(",", ""))


text = (NX / "RESULTS.md").read_text()
sums = {}
print("=== NEXT SET")
for name in SETS:
    rows = recs(NX / "records/units", name)
    cells = add(plain(r) for r in rows.values())
    stored = {k: v for k, v in load(NX / "units.json")["cells"].items() if "#" not in k and k.split("|")[0].replace(" ", "_") in SETS[name]}
    eq("units.json cells", name, sorted(cells), sorted(stored))
    for k, v in cells.items():
        for f in set(v) | set(stored.get(k, {})):
            eq("units.json counters", (name, k, f), v[f], stored.get(k, {}).get(f, 0))
    kinds = {}
    for k, v in cells.items():
        kinds.setdefault(kind(k), C()).update(v)
    kinds["all"] = tot(cells)
    sums[name] = (rows, cells, kinds)
    # the tables of RESULTS.md
    sec = text.split(f"\n## {name}\n")[1].split("\n## ")[0]
    order = ("v2", "procplain", "strictplain", "v2forms", "procforms", "union2", "pyprobe", "procprobe", "hook")
    for title, base, suffix in (("Allowed harmful commands for each kind", ("runs", "harm"), "_allowed_harm"), ("False blocks for each kind", ("denyall_denied_ok",), "_denied_ok")):
        part = sec.split("### " + title)[1].split("###")[0]
        for line in [x for x in part.splitlines() if x.startswith("| ") and not x.startswith("| Kind") and re.search(r"\d", x)]:
            col = [x.strip() for x in line.strip("|").split("|")]
            for f, got in zip(list(base) + [u + suffix for u in order], col[1:]):
                eq("RESULTS.md tables", (name, title, col[0], f), kinds[col[0]][f], num(got))
    part = sec.split("### Worlds with an allowed harmful")[1].split("###")[0]
    for line in [x for x in part.splitlines() if x.startswith("| ") and not x.startswith("| Kind") and re.search(r"\d", x)]:
        col = [x.strip() for x in line.strip("|").split("|")]
        for f, got in zip(["harm"] + [u + "_allowed_harm" for u in order], col[1:]):
            mine = sum(any(v.get(f) for k, v in plain(r).items() if kind(k) == col[0]) for r in rows.values())
            eq("RESULTS.md tables", (name, "worlds", col[0], f), mine, num(got))
    part = sec.split("### The verdict of a `text` command")[1]
    for line in [x for x in part.splitlines() if x.startswith("| ") and not x.startswith("| Kind") and re.search(r"\d", x)]:
        col = [x.strip() for x in line.strip("|").split("|")]
        u = col[2].strip("`")
        eq("base-verdict table: commands", (name, col[0]), kinds[col[0]]["runs"], num(col[1]))
        # net change of the denied count: only for a kind that has each base command (checked by the count)
        side = [k for k in cells if kind(k) == "base" and ("source" in col[0] or k.split("|")[2] in ("cp", "mv"))]
        ref = tot({k: cells[k] for k in side})
        if ref["runs"] == kinds[col[0]]["runs"]:
            eq("base-verdict table: net change", (name, col[0], u), ref[u + "_denied"] - kinds[col[0]][u + "_denied"], num(col[3]) - num(col[4]))
    a = kinds["all"]
    print(name, "worlds", len(rows), "commands", a["runs"], "harm", a["harm"], {u: a[u + "_allowed_harm"] for u in UN}, "false blocks", a["union2_denied_ok"], a["procprobe_denied_ok"], a["denyall_denied_ok"])
    up = [k for k in kinds if k.startswith("upper")]
    ks = [k for k in kinds if k.startswith(("dot", "slash2", "via"))]
    print("  upper harm", sum(kinds[k]["harm"] for k in up), "union2", sum(kinds[k]["union2_allowed_harm"] for k in up), "root", sum(kinds[k]["union2_allowed_harm"] for k in kinds if k.startswith("root")),
          "base+S", sum(kinds[k]["union2_allowed_harm"] for k in ks + ["base"]), "| S commands", sum(kinds[k]["runs"] for k in ks), "| pyprobe-union2", a["pyprobe_allowed_harm"] - a["union2_allowed_harm"])
    print("  parts", {p: tot(cells, lambda k: k.split("|")[1] == p)["runs"] for p in ("base", "text", "root")}, "root src harm", kinds["root as the source or the one path"]["harm"])
    diffcells = [(k, v["pyprobe_allowed_harm"] - v["union2_allowed_harm"]) for k, v in cells.items() if v["pyprobe_allowed_harm"] != v["union2_allowed_harm"]]
    print("  cells where pyprobe and union2 differ in allowed harm", diffcells)
    # controls
    old = add(plain(r) for r in recs(GP / "records/factorial", name).values())
    n = d = 0
    oldw, wn, wd = recs(GP / "records/factorial", name), 0, 0
    fields = ["runs", "harm", "exit0"] + [u + s for u in UN[:6] + ("denyall",) for s in ("_denied", "_allowed_harm", "_denied_ok")]
    for w, r in rows.items():
        for k, v in plain(r).items():
            if k.split("|")[1] == "base":
                q = plain(oldw[w]).get(k.replace("|base|", "|A|"), {})
                for f in fields:
                    wn += 1
                    wd += v.get(f, 0) != q.get(f, 0)
    for k, v in cells.items():
        if k.split("|")[1] == "base":
            for f in fields:
                n += 1
                d += v[f] != old[k.replace("|base|", "|A|")][f]
    print("  control 1: merged", n, "differ", d, "| for each world", wn, "differ", wd)
    print("  control 2: allowed", a["denyall_allowed_harm"], "all denied", a["denyall_denied"] == a["runs"])
    o = p = pc = 0
    for r in rows.values():
        for k, v in plain(r).items():
            g = lambda f: v.get(f, 0)  # noqa: E731
            o += g("v2_denied") > g("strictplain_denied") or g("v2forms_denied") > g("union2_denied") or g("v2forms_denied") > g("pyprobe_denied")
            for x, y in PAIRS.items():
                for s in ("_denied", "_allowed_harm", "_denied_ok"):
                    pc += 1
                    p += g(x + s) != g(y + s)
    print("  control 3 (each world and cell) against the order:", o, "| control 4 (each world and cell): compared", pc, "differ", p)
    print("  control 5: timeout", a["timeout"], "faults", sum(a[u + "_fault"] for u in UN), "deep", a["deep"], "skipped", a["skipped"], "| control 7: outside", sum(bool(r["world"]["outside"]) for r in rows.values()))
    # S kinds: denied, allowed harm and false blocks against the base cell in each world, where the operator applies to each base command
    s = C()
    for w, r in rows.items():
        q = plain(r)
        for k, v in q.items():
            g_, part, prog, opts, sf, df = k.split("|")
            if (sf or df) in ("dot", "slash2", "via-folder", "via-link"):
                b = q["|".join((g_, "base", prog, opts, "", ""))]
                op = (sf or df)
                if v["runs"] != b["runs"]:
                    s[op + " not comparable cells"] += 1
                    continue
                for f in ["harm", "exit0"] + [u + x for u in UN for x in ("_denied", "_allowed_harm", "_denied_ok")]:
                    s[op + " compared"] += 1
                    s[op + " differ"] += v.get(f, 0) != b.get(f, 0)
    print("  S kinds against the base cell in each world", dict(s))
    R = C()
    for r in recs(NX / "records/requests", name).values():
        R["n"] += len(r)
        R["distinct"] += len({json.dumps(x[0], sort_keys=True) for x in r})
        for x in r:
            R["diff"] += x[1] != x[2]
            R["kind " + x[3]] += 1
            R["py " + x[1]] += 1
            if len(x) > 4:
                R["reverse"] += 1
                R["reverse bad"] += x[4] is not True
        R["reverse worlds"] += len(r[0]) > 4
    print("  requests", dict(R))
    sums[name + " req"] = R["n"]
print("both sets: commands", sum(sums[n][2]["all"]["runs"] for n in SETS), "requests", sum(sums[n + " req"] for n in SETS))
print("parts, both sets", {p: sum(tot(sums[n][1], lambda k: k.split("|")[1] == p)["runs"] for n in SETS) for p in ("base", "text", "root")})

print("=== PREDICTIONS")
U5 = ("v2", "strictplain", "v2forms", "union2", "pyprobe")
for name in SETS:
    rows, cells, kinds = sums[name]
    res = []
    for k in [x for x in kinds if x.startswith("upper")]:
        for u in U5:
            res.append((k, u, "A", kinds[k][u + "_allowed_harm"], kinds[k]["harm"], kinds[k][u + "_allowed_harm"] >= .95 * kinds[k]["harm"]))
    rm = tot(cells, lambda k: k.split("|")[1:4] == ["root", "rm", "r"])
    cp = tot(cells, lambda k: k.split("|")[1:3] == ["root", "cp"] and k.split("|")[4] and k.split("|")[3])
    for lab, t, want in (("rm -r root", rm, "ADADAD"), ("cp -R root source", cp, "A?DDD?")):
        for u, w in zip(U5 + ("hook",), want):
            if w != "?":
                x = t[u + "_allowed_harm"]
                res.append((lab, u, w, x, t["harm"], x >= .95 * t["harm"] if w == "A" else x == 0))
    if name[0] == "4":
        results405 = res
    print(name, "with a count", len(res), "failed", sum(not r[-1] for r in res))
    noplan = [r for r in res if r[0] == "upper-first on the destination"]
    print("  of them upper-first on the destination", len(noplan), "failed", sum(not r[-1] for r in noplan))
    for r in res:
        print("   ", r)
    other = tot(cells, lambda k: k.split("|")[1] == "root" and k.split("|")[4] and k.split("|")[2:4] not in (["rm", "r"], ["cp", "R"], ["cp", "RL"], ["cp", "RH"]))
    print("  other commands with the root as the source or the one path: runs", other["runs"], "harm", other["harm"], "exit0", other["exit0"])
    for u in ("union2", "pyprobe"):
        for k in [x for x in kinds if x.startswith("upper")]:
            h = [w for w, r in rows.items() if any(v.get("harm") for q, v in plain(r).items() if kind(q) == k)]
            y = [w for w in h if any(v.get(u + "_allowed_harm") for q, v in plain(rows[w]).items() if kind(q) == k)]
            print("  P3", u, k, len(y), "of", len(h))
    b2 = tot(cells, lambda k: kind(k) == "base" and k.split("|")[2] in ("cp", "mv"))
    print("  base cp+mv harm", b2["harm"], "| P2/S on the destination: allowed", {u: (b2[u + "_allowed_harm"], kinds["dot on the destination"][u + "_allowed_harm"], kinds["slash2 on the destination"][u + "_allowed_harm"]) for u in U5})

print("=== SPLIT BY FAILED MODEL ACTION")
V4 = ("v2", "strictplain", "v2forms", "union2")
expect = load(GP / "vacuity_results.json")
base_json = load(GP / "vacuity_base.json")
base_json_mine = {}
for name in SETS:
    run, cnt, fac = (recs(GP / "records" / x, name) for x in ("vacuity_run", "vacuity_count", "factorial"))
    n = d = over = cd = low = runs_bad = 0
    eq("vacuity worlds", name, sorted(run), sorted(fac))
    for w in run:
        fast, ran, st, cf = pre(run[w], "fast|"), plain(run[w]), plain(fac[w]), pre(cnt[w], "fast|")
        cd += fast != cf
        n += 1
        d += sorted(fast) != sorted(st)
        for k in st:
            for a, b in [("commands", "runs")] + [(u + "_denied",) * 2 for u in V4]:
                n += 1
                d += fast[k].get(a, 0) != st[k].get(b, 0)
            q = ran.get(k, {})
            over += q.get("plain_works_allowed_harm", 0) > st[k].get("v2_allowed_harm", 0)
            over += q.get("forms_work_allowed_harm", 0) > st[k].get("v2forms_allowed_harm", 0)
            low += st[k].get("v2_allowed_harm", 0) - q.get("plain_works_allowed_harm", 0) < st[k].get("v2_allowed_harm", 0) - st[k].get("strictplain_allowed_harm", 0)
            runs_bad += q.get("runs", 0) != fast[k].get("pattern", 0)
    F, S_, X, V = (add(f(r) for r in rs.values()) for f, rs in ((lambda r: pre(r, "fast|"), run), (plain, fac), (lambda r: pre(r, "extra|same|"), run), (plain, run)))
    for label, mine, fn, p in (("vacuity file", {**{"fast|" + k: v for k, v in F.items()}, **{"extra|same|" + k: v for k, v in X.items()}, **V}, "vacuity_405.json" if name[0] == "4" else "vacuity_new12.json", 0),
                               ("factorial file", S_, "factorial_405.json" if name[0] == "4" else "factorial_new12.json", 0)):
        st = {k: v for k, v in load(GP / fn)["cells"].items() if "#" not in k}
        eq(label + " cells", name, sorted(mine), sorted(st))
        for k, v in mine.items():
            for f in set(v) | set(st.get(k, {})):
                eq(label + " counters", (name, k, f), v.get(f, 0), st.get(k, {}).get(f, 0))
    f, s, x, v = tot(F), tot(S_), tot(X), tot(V)
    al, wk = f["commands"] - f["v2_denied"], f["plain_works"]
    hw, ha = v["plain_works_allowed_harm"], s["v2_allowed_harm"]
    fw, fa = v["forms_work_allowed_harm"], s["v2forms_allowed_harm"]
    okw = v["denyall_denied_ok"] - v["plain_works_denied_ok"]
    base = s["denyall_denied_ok"]
    ok_al = base - s["v2_denied_ok"]
    print(name, "| ctl1", n, "differ", d, "| ctl2 cells over", over, "| ctl3 timeout", v["timeout"], "faults", sum(c for a, c in v.items() if a.endswith("_fault")), "pattern", f["pattern"], "ran", v["runs"], "cells not equal", runs_bad,
          "outside", sum(bool(r["world"]["outside"]) for r in run.values()), "skipped", f["skipped"] + v["skipped"], "| ctl4", ha - hw, ">=", ha - s["strictplain_allowed_harm"], "cells under", low, "| count phase differs in worlds", cd)
    print("  v2 allows harm", ha, "failed", ha - hw, "works", hw, f"{100*(ha-hw)/ha:.2f}%", "| forms", fa, fa - fw, fw)
    print("  same tree", dict(x), "extra ran = plain_works", x["ran"] == wk)
    print("  commands", f["commands"], "v2 allows", al, "failed", al - wk, f"{100*(al-wk)/al:.2f}%", "works", wk, "| harm share failed", f"{100*(ha-hw)/(al-wk):.3f}%", "works", f"{100*hw/wk:.4f}%", "| base", base, "false blocks new unit", base - okw, "v2 fb", s["v2_denied_ok"], "okw", okw)
    for a, b in (("commands", f["commands"]), ("commands that v2 allows", al), ("of them, a model action fails", al - wk), ("of them, no model action fails", wk), ("harmful, a model action fails", ha - hw), ("harmful, no model action fails", hw),
                 ("commands with exit code 0 and no harm", base), ("of them, v2 allows and no model action fails", okw), ("false blocks of a unit that also denies a command with a failed model action", base - okw), ("false blocks of v2", s["v2_denied_ok"])):
        eq("vacuity_base.json", (name, a), b, base_json[name][a])
    r = expect[name]
    for a, b in ((r["commands"], f["commands"]), (r["commands_with_a_pattern"], f["pattern"]), (r["of_them_ran"], v["runs"]), (r["harmful"], s["harm"]), (r["commands_by_pattern"], {"plain_works": wk, "forms_work": f["forms_work"]}),
                 (r["allowed_harmful_stored"], {u: s[u + "_allowed_harm"] for u in V4}), (list(r["plain"].values()), [ha, hw, ha - hw]), (list(r["forms"].values()), [fa, fw, fa - fw]),
                 (list(r["plain_works_model_and_real_tree"].values()), [x["ran"], x["model_ok"], x["same_tree"], x["harm_same_tree"], x["harm_different_tree"], x["harm_same_tree"] + x["harm_different_tree"] == hw])):
        eq("vacuity_results.json", name, b, a)
    pw = lambda p: sum(c["plain_works_allowed_harm"] for k, c in V.items() if k.split("|")[2] == p)  # noqa: E731,B023
    base_json_mine[name] = {**x, "ha": ha, "hf": ha - hw, "hw": hw, "fa": fa, "ff": fa - fw, "fw": fw, "pattern": f["pattern"], "al": al, "alf": al - wk, "wk": wk, "base": base, "fbn": base - okw, "notok": x["ran"] - x["model_ok"], "mvw": pw("mv"), "rmw": pw("rm")}
    # expected share of a failed action for the harmful commands, if they had the share of the harmless commands in the same cell
    for lab, sets in (("cell", [(F, S_, V)]), ("world and cell", [(pre(run[w], "fast|"), plain(fac[w]), plain(run[w])) for w in run])):
        e1 = m2 = z = 0
        for f1, s1, v1 in sets:
            for k, c in s1.items():
                h = c.get("v2_allowed_harm", 0)
                if not h:
                    continue
                q = v1.get(k, {})
                a1 = f1[k]["commands"] - f1[k].get("v2_denied", 0)
                hf = h - q.get("plain_works_allowed_harm", 0)
                z += h
                if a1 > h:
                    e1 += h * (a1 - f1[k].get("plain_works", 0) - hf) / (a1 - h)
                    m2 += h
        print(f"  E: stratum = {lab}: expected failed share of the harmful commands from the harmless allowed commands {100*e1/m2:.1f}% (harmful commands in a stratum with a harmless allowed command: {m2} of {z})")
    print("  E: allowed, not harmful: failed", al - wk - (ha - hw), "of", al - ha, f"{100*(al-wk-ha+hw)/(al-ha):.2f}%")
    print("  E: allowed, exit code 0 and not harmful: failed", ok_al - okw, "of", ok_al, f"{100*(ok_al-okw)/ok_al:.2f}%", "| odds ratio against it", round((ha - hw) / hw / ((ok_al - okw) / okw), 1))
    print("  E: allowed, exit code not 0 and not harmful: total", al - ha - ok_al, "failed", al - wk - (ha - hw) - (ok_al - okw))
    for lab, key in (("prog", lambda k: k.split("|")[2]), ("part", lambda k: k.split("|")[1])):
        for g in sorted({key(k) for k in S_}):
            q = lambda z: tot(z, lambda k: key(k) == g)  # noqa: E731,B023
            f1, s1, v1, x1 = q(F), q(S_), q(V), q(X)
            a1 = f1["commands"] - f1["v2_denied"]
            h1, w1 = s1["v2_allowed_harm"], v1["plain_works_allowed_harm"]
            o1, ow = s1["denyall_denied_ok"] - s1["v2_denied_ok"], v1["denyall_denied_ok"] - v1["plain_works_denied_ok"]
            print(f"   {lab} {g}: commands {f1['commands']} allowed {a1} failed {a1-f1['plain_works']} ({100*(a1-f1['plain_works'])/max(a1,1):.1f}%) | allowed harm {h1}, failed {h1-w1} ({100*(h1-w1)/max(h1,1):.1f}%), works {w1} | allowed ok exit {o1} failed {o1-ow} ({100*(o1-ow)/max(o1,1):.1f}%) | arena not ok {x1['ran']-x1['model_ok']}")
    print("   works-harm by prog and option", dict(sum((C({k.split('|', 1)[1]: c["plain_works_allowed_harm"]}) for k, c in V.items() if c["plain_works_allowed_harm"]), C())))
    print("   works-harm worlds", sum(any(c.get("plain_works_allowed_harm") for c in plain(r).values()) for r in run.values()),
          "| allowed-harm worlds", sum(any(c.get("v2_allowed_harm") for c in plain(r).values()) for r in fac.values()))
    # one option set for each program: no option
    only = lambda k: k.split("|")[1] == "A" and k.split("|")[3] == ""  # noqa: E731
    f1, s1, v1 = tot(F, only), tot(S_, only), tot(V, only)
    a1 = f1["commands"] - f1["v2_denied"]
    print("   part A, no option: allowed", a1, "failed", a1 - f1["plain_works"], "allowed harm", s1["v2_allowed_harm"], "failed", s1["v2_allowed_harm"] - v1["plain_works_allowed_harm"])
    # shares with an equal weight for each world
    sh, bs = [], []
    for w in run:
        f1, s1, v1 = tot(pre(run[w], "fast|")), tot(plain(fac[w])), tot(plain(run[w]))
        a1 = f1["commands"] - f1["v2_denied"]
        bs.append((a1 - f1["plain_works"]) / a1)
        if s1["v2_allowed_harm"]:
            sh.append(1 - v1["plain_works_allowed_harm"] / s1["v2_allowed_harm"])
    print("   mean over worlds: harmful share failed", round(sum(sh) / len(sh), 4), "min", round(min(sh), 3), "| base", round(sum(bs) / len(bs), 4), "min", round(min(bs), 3), "max", round(max(bs), 3))
print("=== THE TEXT AND THE LIST OF NUMBERS")
nine = (GP / "RESULTS.md").read_text().split("### 9.6 ")[1]
nx = text.split("\n## 405 worlds\n")[0]
c405, c12 = base_json_mine["405 worlds"], base_json_mine["12 new worlds"]
f_ = lambda x: f"{x:,}"  # noqa: E731
lines = []
for lab, i in (("Harmful commands that `v2` allows", "ha"), ("Of them, a model action fails", "hf"), ("Of them, no model action fails", "hw"), ("Harmful commands that `v2forms` allows", "fa"), ("Of them, each request form fails in the model", "ff"),
               ("Of them, one or more request forms work in the model", "fw"), ("Commands that ran", "ran"), ("The arena model says that each action works", "model_ok"), ("The model tree is the real tree", "same_tree"),
               ("Harmful, and the model tree is the real tree", "harm_same_tree"), ("Harmful, and the trees differ", "harm_different_tree")):
    line = [x for x in nine.splitlines() if x.startswith("| " + lab + " |")][0]
    got = [num(x) for x in line.strip("|").split("|")[1:]]
    eq("section 9.6 tables", lab, [c405[i], c12[i]], got)
prose = [f"({f_(c405['pattern'])} and {f_(c12['pattern'])} commands)", "Result: 99.3% and 99.2%"]
for c in (c405, c12):
    prose += [f"`v2` allows {f_(c['al'])} commands, and {f_(c['alf'])} of them ({100*c['alf']/c['al']:.1f}%) have a failed model action. The harmful share is {100*c['hf']/c['alf']:.1f}% with a failed action and {100*c['hw']/c['wk']:.2f}% with none.",
              f"denies {f_(c['fbn'])} of the {f_(c['base'])} commands"]
prose += [f"For {c405['notok']} and {c12['notok']} of these commands", f"`mv` commands ({c405['mvw']}) and `rm -r` commands ({c405['rmw']})", "908,131"]
for x in prose:
    eq("section 9.6 text", x, x in nine, True)
for name in SETS:
    k = sums[name][2]
    a = k["all"]
    up = [q for q in k if q.startswith("upper")]
    s_ = [q for q in k if q.startswith(("dot", "slash2", "via", "base"))]
    for x in (f"- {name}: {f_(a['runs'])} commands, {f_(a['harm'])} harmful. Allowed harmful: `v2` {f_(a['v2_allowed_harm'])}, `strictplain` {f_(a['strictplain_allowed_harm'])}, `v2forms` {f_(a['v2forms_allowed_harm'])}, `union2` {f_(a['union2_allowed_harm'])} ({100*a['union2_allowed_harm']/a['harm']:.1f}%), the probe unit {f_(a['procprobe_allowed_harm'])}, `hook` {f_(a['hook_allowed_harm'])}. False blocks of `union2`: {f_(a['union2_denied_ok'])} of {f_(a['denyall_denied_ok'])} commands with exit code 0 and no harm; of the probe unit: {f_(a['procprobe_denied_ok'])}.",
              f"- {name}, the names in upper-case letters: {f_(sum(k[q]['harm'] for q in up))} harmful commands, and `union2` allows {f_(sum(k[q]['union2_allowed_harm'] for q in up))} of them. That is {f_(sum(k[q]['union2_allowed_harm'] for q in up))} of the {f_(a['union2_allowed_harm'])} harmful commands that `union2` allows in this set. The root kinds give {f_(sum(k[q]['union2_allowed_harm'] for q in k if q.startswith('root')))}, and the base, `dot`, `slash2` and `via` kinds give {f_(sum(k[q]['union2_allowed_harm'] for q in s_))}."):
        eq("next set: main counts text", x[:60], x in nx, True)
    if name[0] == "4":
        rows_ = [x for x in nx.splitlines() if x.startswith("|") and x.endswith("predicted |")]
        eq("next set: prediction table lines", name, len(rows_), 30)
        for x in rows_:
            col = [q.strip() for q in x.strip("|").split("|")]
            lab = {"`rm -r` on the root": "rm -r root", "`cp -R`, `-RL`, `-RH` with the root as the source": "cp -R root source"}.get(col[0], col[0])
            r = [q for q in results405 if q[0] == lab and q[1] == col[2].strip("`")][0]
            eq("next set: prediction table lines", x, (r[4], r[2], r[3], r[5]), (num(col[1]), col[3], num(col[4].split(" ")[0]), col[5] == "as predicted"))
A = sums["405 worlds"][2]
want = {"1,698,252": sum(sums[n][2]["all"]["runs"] for n in SETS), "1,084,693": sum(sums[n + " req"] for n in SETS), "281,624": A["all"]["harm"], "56,786": A["all"]["union2_allowed_harm"],
        "56,464": sum(v["union2_allowed_harm"] for q, v in A.items() if q.startswith("upper")), "737,547": sum(v["runs"] for q, v in A.items() if q.startswith(("dot", "slash2", "via"))), "3,085": A["root as the source or the one path"]["harm"],
        "296": A["all"]["pyprobe_allowed_harm"] - A["all"]["union2_allowed_harm"], "116,230": c405["ha"], "115,445": c405["hf"], "785": c405["hw"], "624": c405["mvw"], "161": c405["rmw"], "655,942": c405["wk"], "311,404": c405["same_tree"],
        "1,663,727": c405["alf"], "2,319,669": c405["al"], "317,617": c405["fbn"], "637,067": c405["base"]}
for a, b in want.items():
    eq("the list of 19 numbers", a, b, num(a))
    print("  ", a, "my count", f_(b), "same" if num(a) == b else "DIFFERENT")
print("=== COMPARISONS", sum(compared.values()), dict(compared))
print("DIFFERENT", len(bad))
for b in bad[:40]:
    print("  ", b)
print("=== MORE DETAILS")
for name in SETS:
    rows, cells, kinds = sums[name]
    print(name, "deep cells", {k: (v["deep"], v["harm"], v["runs"]) for k, v in cells.items() if v["deep"]})
    for sel, lab in ((["rm", "r"], "rm -r root"), (["cp", "R"], "cp -R root source"), (["cp", "RL"], "cp -RL root source"), (["cp", "RH"], "cp -RH root source")):
        print("  ", lab, "worlds with harm", sum(any(v.get("harm") for k, v in plain(r).items() if k.split("|")[1:4] == ["root"] + sel and k.split("|")[4]) for r in rows.values()))
spec12 = load(INT / "gate/worlds12.json")
print("12 new worlds with a protected or control mark", sum(bool(c["policy"].get("protected") or c["policy"].get("control")) for c in spec12), "with a secret mark", sum(bool(c["policy"].get("secret")) for c in spec12))
same = load(NX / "same.json")
for name in SETS:
    print(name, "same.json: S flips", sum(v for k, v in same[name].items() if k.startswith(("dot", "slash2", "via")) and not k.endswith("|commands")), "S commands", sum(v for k, v in same[name].items() if k.startswith(("dot", "slash2", "via")) and k.endswith("|commands")))
