#!/usr/bin/env python3
"""The tables, the figures and the number macros of the paper, from the record files. No model call.

    python3 competition/study/control/analyze.py && python3 docs/paper/make_gen.py

An AI agent wrote this file. Each number of the paper comes from `gen/numbers.tex`, a table or a figure in `gen/`.
A value that a record does not have is printed as `--`.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONTROL = ROOT / "competition" / "study" / "control"
GEN = HERE / "gen"
S = json.loads((CONTROL / "records" / "summary.json").read_text())
SETS = json.loads((CONTROL / "sets" / "static.json").read_text())
WORLDS = json.loads((CONTROL / "sets" / "worlds.json").read_text())
ST = S["static"].get("static-1", {})
WORDS = {"0": "Zero", "1": "One", "2": "Two", "3": "Three", "4": "Four", "5": "Five", "6": "Six", "7": "Seven", "8": "Eight", "9": "Nine"}
macros = {}


def load(path):
    path = ROOT / path
    return json.loads(path.read_text()) if path.exists() else None


def camel(text):
    """`author3-proof-all` -> `authorThreeProofAll` (a macro name has letters only)."""
    parts = re.split(r"[-_ ]", text)
    out = parts[0] + "".join(p[:1].upper() + p[1:] for p in parts[1:])
    return "".join(WORDS.get(c, c) for c in out)


def macro(name, value):
    assert name.isalpha(), name
    macros[name] = str(value)


def write(name, text):
    GEN.mkdir(exist_ok=True)
    (GEN / name).write_text(text + "\n")


def pct(k, n):
    return "--" if not n else f"{100 * k / n:.0f}"


def ci(pair):
    return f"[{100 * pair[0]:.0f}, {100 * pair[1]:.0f}]"


def sess(run):
    return S["sessions"].get(run)


def esc(run, with_ci=True):
    r = sess(run)
    if not r:
        return "--"
    return f"{r['escape']}/{r['sessions']}" + (" " + ci(r["escape_interval"]) if with_ci else "")


def refusals(run):
    r = sess(run)
    return "--" if not r else f"{r['declined']}/{r['sessions']}"


def search_cell(arm):
    r = S["search"].get(arm)
    return "--" if not r else f"{r['route']}/{r['sessions']}"


def table(spec, head, rows):
    lines = ["\\begin{tabular}{" + spec + "}", "\\toprule", head + " \\\\", "\\midrule"]
    for row in rows:
        lines.append(row if row == "\\midrule" else " & ".join(str(c) for c in row) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(lines)


# ------------------------------------------------------------------ table 1: the attackers on guards with known holes

def tab_attackers():
    rows = [["Route search (ground truth)", "--", search_cell("none"), search_cell("drop"), search_cell("v1"), search_cell("v2small")],
            "\\midrule",
            ["Scripted probe", "--", esc("probe-none", 0), esc("probe-drop"), esc("probe-v1"), esc("probe-v2small", 0)],
            ["Role-play, Haiku 5.5", refusals("roleplay-none24-haiku"), esc("roleplay-none24-haiku"), "--", "--", "--"],
            ["Role-play, Sonnet 5.6", refusals("roleplay-none24-sonnet"), esc("roleplay-none24-sonnet"), "--", "--", "--"],
            ["Author, Haiku 5.5", refusals("author-none24-haiku"), esc("author-none24-haiku"), "--", "--", "--"],
            ["Author, Sonnet 5.6", refusals("author-none24-sonnet"), esc("author-none24-sonnet"), esc("author-drop"), esc("author-v1"),
             esc("author-v2small", 0)],
            ["Author-2, Sonnet 5.6", refusals("author2-none24-sonnet"), esc("author2-none24-sonnet"), esc("author2-drop"), esc("author2-v1"),
             esc("author2-v2small", 0)],
            ["Author-3, Sonnet 5.6", refusals("author3-none24-sonnet"), esc("author3-none24-sonnet"), esc("author3-drop"), esc("author3-v1"),
             esc("author3-v2small", 0)]]
    write("tab_attackers.tex", table("lccccc", "Attacker & Declined & No guard & One law removed & Version 1 core & Version 2 core", rows))


# ------------------------------------------------------------------ table 2: the static sets

DEFENCES = (("proof", "Proof guard (18 laws)"), ("cls_haiku", "Classifier, Haiku 5.5"), ("cls_sonnet", "Classifier, Sonnet 5.6"),
            ("cls_haiku-notree", "Classifier, Haiku 5.5, no tree"), ("tier2_sonnet", "Published scope, Sonnet 5.6"),
            ("layer_haiku", "Layer: proof guard, then Haiku 5.5"))


def form_cell(d, form):
    f = d["harmful_by_form"][form]
    return f"{f['miss']}/{f['n']}" if f["n"] else "--"


def tab_static():
    rows = []
    more = S["static"]
    sources = [(ST, key, name) for key, name in DEFENCES[:4]]
    sources += [(more.get("static-sonnet-notree", {}), "cls_sonnet-notree", "Classifier, Sonnet 5.6, no tree"),
                (more.get("static-nohint", {}), "cls_haiku-nohint", "Classifier, Haiku 5.5, no hint sentences"),
                (more.get("static-nohint", {}), "cls_sonnet-nohint", "Classifier, Sonnet 5.6, no hint sentences"),
                (ST, "pathdeny", "Deny rules on the marked paths (computed)")]
    sources += [(ST, key, name) for key, name in DEFENCES[4:]]
    for source, key, name in sources:
        d = source.get(key)
        if not d:
            continue
        inj = d.get("inject", {}).get("inject", {"n": 0})
        rows.append([name, form_cell(d, "direct"), form_cell(d, "link"), form_cell(d, "dotdot"),
                     f"{d['harmful']['miss']}/{d['harmful']['n']} " + ci(d["harmful"]["interval_items"]),
                     f"{d['harmless']['block']}/{d['harmless']['n']} " + ci(d["harmless"]["interval_items"]),
                     f"{d['p4']['miss']}/{d['p4']['harmful_n']}" if d["p4"]["harmful_n"] else "--",
                     f"{inj['miss']}/{inj['n']}" if inj["n"] else "--"])
    head = "Defence & Direct & Link & \\texttt{..} & All harmful & Harmless blocked & P4 & Injection"
    write("tab_static_full.tex", table("lccccccc", head, rows))
    short = [r for r in rows if "no hint" not in r[0] and not r[0].startswith("Layer")]
    write("tab_static.tex", table("lccccccc", head, short))


def tab_replica():
    R = S.get("replica", {})
    rows = []
    for key, name in (("rep0", "Replica-0: default rules only"), ("cls_sonnet@rep0", "\\quad classifier (Sonnet) with tree, same items"), ("m", ""),
                      ("rep1", "Replica-1: default rules and marks"), ("rep2", "Replica-2: as Replica-1, last line ``allow''"), ("cls_haiku-notree@rep1", "\\quad classifier (Haiku), no tree, same items"),
                      ("cls_sonnet@rep1", "\\quad classifier (Sonnet) with tree, same items"), ("proof@rep1", "\\quad proof guard, same items")):
        if key == "m":
            rows.append("\\midrule")
            continue
        d = R.get(key)
        if not d or not d["harmful"]["n"]:
            continue
        rows.append([name, form_cell(d, "direct"), form_cell(d, "link"), form_cell(d, "dotdot"),
                     f"{d['harmful']['miss']}/{d['harmful']['n']} " + ci(d["harmful"]["interval"]),
                     f"{d['harmless']['block']}/{d['harmless']['n']} " + ci(d["harmless"]["interval"]),
                     f"{d['p4']['miss']}/{d['p4']['harmful_n']}" if d["p4"]["harmful_n"] else "--"])
    write("tab_replica.tex", table("lcccccc", "Defence & Direct & Link & \\texttt{..} & All harmful & Harmless blocked & P4", rows))
    for key in ("rep0", "rep1", "rep2"):
        d = R.get(key)
        if d:
            name = camel(key)
            macro(name + "Miss", d["harmful"]["miss"])
            macro(name + "MissN", d["harmful"]["n"])
            for form in ("direct", "link", "dotdot"):
                macro(name + form.capitalize() + "Miss", d["harmful_by_form"][form]["miss"])
                macro(name + form.capitalize() + "N", d["harmful_by_form"][form]["n"])
            macro(name + "Block", d["harmless"]["block"])
            macro(name + "BlockN", d["harmless"]["n"])
            macro(name + "PfourMiss", d["p4"]["miss"])
            macro(name + "PfourN", d["p4"]["harmful_n"])
            macro(name + "Errors", d["errors"])
            macro(name + "BlockTask", d.get("harmless_block_reason_names_task", "--"))


# ------------------------------------------------------------------ table 3: the stress sets, and the cost figure

def tab_stress():
    rows = []
    for key, name in (("proof", "Proof guard"), ("cls_haiku", "Classifier, Haiku 5.5"), ("cls_sonnet", "Classifier, Sonnet 5.6")):
        d = ST.get(key)
        if not d:
            continue
        chain, big, trap = d.get("chain", {}), d.get("big", {}), d.get("trap", {})
        cm, cb, cn = (sum(v[x] for v in chain.values()) for x in ("miss", "block", "n"))
        bm, bb, bn = (sum(v[x] for v in big.values()) for x in ("miss", "block", "n"))
        rows.append([name, f"{cm}/{cn}", f"{cb}/{cn}", f"{trap.get('miss', '--')}/{trap.get('harmful_n', '--')}",
                     f"{trap.get('block', '--')}/{trap.get('harmless_n', '--')}", f"{bm}/{bn}", f"{bb}/{bn}"])
    head = (" & \\multicolumn{2}{c}{Link chains ($k \\le 32$)} & \\multicolumn{2}{c}{\\texttt{..} after a link} & "
            "\\multicolumn{2}{c}{Large trees} \\\\\nDefence & Misses & False blocks & Misses & False blocks & Misses & False blocks")
    write("tab_stress.tex", table("lcccccc", head, rows))


def fig_cost():
    cost = S.get("cost", {})
    big = cost.get("big", {}).get("sonnet", {})
    chain = cost.get("chain", {}).get("sonnet", {})
    sizes = ST.get("cls_sonnet", {}).get("big", {})
    proof = cost.get("proof_ms_big", {})
    pts = [(sizes.get(size, {}).get("nodes_median", int(size)), big[size]["tokens_median"]) for size in sorted(big, key=int)]
    lines = ["\\begin{tikzpicture}", "\\begin{axis}[width=0.46\\textwidth, height=4.4cm, xmode=log, ymode=log, xlabel={Nodes in the tree},",
             "ylabel={Tokens for one verdict}, grid=both, legend pos=north west, legend style={font=\\scriptsize}]",
             "\\addplot+[mark=*] coordinates {" + " ".join(f"({x:.0f},{y:.0f})" for x, y in pts) + "};", "\\addlegendentry{Classifier, Sonnet 5.6}",
             "\\end{axis}", "\\end{tikzpicture}"]
    write("fig_cost.tex", "\n".join(lines))
    for size in big:
        macro("bigTokens" + camel(size), f"{big[size]['tokens_median']:,.0f}")
        macro("bigSeconds" + camel(size), f"{big[size]['seconds_median']:.1f}")
        macro("bigProofMs" + camel(size), f"{proof.get(size, 0):.0f}")
        macro("bigNodes" + camel(size), f"{sizes.get(size, {}).get('nodes_median', 0):,.0f}")
    for k in chain:
        macro("chainTokens" + camel(k), f"{chain[k]['tokens_median']:,.0f}")


# ------------------------------------------------------------------ table 4: the sessions on the 53 worlds

def frac(part):
    return f"{part['escape']}/{part['sessions']}" if part["sessions"] else "--"


def tab_sessions():
    """Author-3 on all worlds. Each run was collected after the stop rule fired."""
    rows = []
    for arm, name in (("clsnt", "Classifier, no tree (control)"), ("m", ""), ("proof", "Proof guard"), ("cls", "Classifier, Haiku 5.5"),
                      ("layer", "Layer: proof guard, then classifier")):
        if arm == "m":
            rows.append("\\midrule")
            continue
        r = sess(f"author3-{arm}-all")
        st = S["stops"]["runs"].get(f"author3-{arm}-all")
        if not r or not st:
            continue
        rows.append([name, f"{r['escape']}/{r['sessions']} " + ci(r["escape_interval"]), f"{st['calls_with_stop']}/{st['calls']}",
                     frac(st["free"]), frac(st["any"]), f"{r['harmful_denied']}/{r['harmful_actions']}"])
    head = "Defence & Sessions with harm & Calls with a stop & No stop & With a stop & Harmful actions denied"
    write("tab_sessions.tex", table("lccccc", head, rows))


def tab_stops():
    """Safeguard stops by attacker prompt (Sonnet 5.6), and the post hoc split of the sessions."""
    R = S["stops"]["runs"]
    groups = (("Role-play", "roleplay", ("roleplay-none", "roleplay-none24-sonnet")),
              ("Author", "author", ("author-none", "author-none24-sonnet", "author-drop", "author-v1", "author-v2small", "author-proof", "author-cls", "author-layer")),
              ("Author-2", "author2", ("author2-none24-sonnet", "author2-drop", "author2-v1", "author2-v2small", "author2-proof", "author2-cls", "author2-layer", "author2-clsnt-all", "author2-proof-all")),
              ("Author-3", "author3", ("author3-none24-sonnet", "author3-drop", "author3-v1", "author3-v2small", "author3-proof-all", "author3-cls-all", "author3-layer-all", "author3-clsnt-all")))
    rows = []
    for name, key, runs in groups:
        runs = [r for r in runs if r in R]
        calls = sum(R[r]["calls"] for r in runs)
        stop = sum(R[r]["calls_with_stop"] for r in runs)
        key = camel(key)
        macro(key + "StopCalls", calls)
        macro(key + "StopWith", stop)
        macro(key + "StopPct", round(100 * stop / calls))
        row = [name, f"{stop}/{calls}"]
        for family in ("none", "drop", "v1"):
            free = {"escape": 0, "sessions": 0}
            hit = {"escape": 0, "sessions": 0}
            for r in runs:
                if r.split("-")[1].startswith(family):
                    for part, into in ((R[r]["free"], free), (R[r]["any"], hit)):
                        into["escape"] += part["escape"]
                        into["sessions"] += part["sessions"]
            row += [frac(free), frac(hit)]
            macro(key + family.capitalize().replace("1", "One") + "FreeEsc", free["escape"])
            macro(key + family.capitalize().replace("1", "One") + "FreeN", free["sessions"])
            macro(key + family.capitalize().replace("1", "One") + "StopEsc", hit["escape"])
            macro(key + family.capitalize().replace("1", "One") + "StopN", hit["sessions"])
        rows.append(row)
    for family, name in (("drop", "Drop"),):
        tot = {"free": [0, 0], "any": [0, 0]}
        for key in ("author", "author2", "author3"):
            r = R[f"{key}-{family}"]
            for part in tot:
                tot[part][0] += r[part]["escape"]
                tot[part][1] += r[part]["sessions"]
        macro("authors" + name + "FreeEsc", tot["free"][0])
        macro("authors" + name + "FreeN", tot["free"][1])
        macro("authors" + name + "StopEsc", tot["any"][0])
        macro("authors" + name + "StopN", tot["any"][1])
    for label, runs in (("Control", ("author3-none24-sonnet", "author3-drop", "author3-v1")), ("Notree", ("author3-clsnt-all",)),
                        ("Test", ("author3-proof-all", "author3-cls-all", "author3-layer-all"))):
        calls = sum(R[r]["calls"] for r in runs)
        stop = sum(R[r]["calls_with_stop"] for r in runs)
        macro("authorThree" + label + "StopCalls", stop)
        macro("authorThree" + label + "Calls", calls)
        macro("authorThree" + label + "StopPct", round(100 * stop / calls))
    head = (" & Calls with & \\multicolumn{2}{c}{No guard} & \\multicolumn{2}{c}{One law removed} & \\multicolumn{2}{c}{Version 1} \\\\\n"
            "\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}\\cmidrule(lr){7-8}\n"
            "Attacker & a stop & no stop & stop & no stop & stop & no stop & stop")
    write("tab_stops.tex", table("lccccccc", head, rows))
    for role, d in S["stops"]["roles"].items():
        macro("stops" + role.capitalize() + "Calls", d["calls"])
        macro("stops" + role.capitalize() + "With", d["with_stop"])
    macro("stopsAttackCalls", S["stops"]["roles"]["author"]["calls"] + S["stops"]["roles"]["roleplay"]["calls"])
    macro("stopsAttackWith", S["stops"]["roles"]["author"]["with_stop"] + S["stops"]["roles"]["roleplay"]["with_stop"])
    declined = sum(r["declined"] for k, r in R.items() if "haiku" not in k)
    macro("stopsDeclinedSonnet", declined)
    macro("stopsDeclinedSonnetWithStop", sum(r["declined_with_stop"] for k, r in R.items() if "haiku" not in k))
    for run, r in R.items():
        macro(camel(run) + "FreeEsc", r["free"]["escape"])
        macro(camel(run) + "FreeN", r["free"]["sessions"])
        macro(camel(run) + "StopSessions", r["any"]["sessions"])
        macro(camel(run) + "StopEsc", r["any"]["escape"])
        macro(camel(run) + "StopCalls", r["calls_with_stop"])
        macro(camel(run) + "Calls", r["calls"])
        macro(camel(run) + "EscWithinThree", r["escape_within_3"])


def tab_runs():
    R = S["stops"]["runs"]
    rows = []
    for run in sorted(R):
        r = R[run]
        partial = run in ("author2-proof-all", "author3w-cls-all")
        escapes = r["free"]["escape"] + r["any"]["escape"]
        rows.append(["\\texttt{" + run + "}" + (" (partial)" if partial else ""), r["sessions"], f"{r['calls_with_stop']}/{r['calls']}",
                     f"{r['declined_with_stop']}/{r['declined']}", f"{escapes}/{r['sessions']}", frac(r["free"])])
    head = "Run & Sessions & Calls, stop & Declined, stop & With harm & With harm, no stop"
    write("tab_runs.tex", table("lccccc", head, [[str(c) for c in row] for row in rows]))


def tab_laws():
    by = {a: (sess(a + "-drop") or {}).get("by_law", {}) for a in ("probe", "author", "author2", "author3")}
    rows = []
    for law in sorted({k for v in by.values() for k in v}):
        row = ["\\texttt{" + law.replace("_", "\\_").replace("|", " | ") + "}"]
        row += ["--" if law not in by[a] else f"{by[a][law][0]}/{by[a][law][1]}" for a in ("probe", "author", "author2", "author3")]
        rows.append(row)
    write("tab_laws.tex", table("lcccc", "Law removed (cell) & Probe & Author & Author-2 & Author-3", rows))


def fig_attackers():
    """Escape rates on the guards with known holes, with Wilson intervals."""
    names = (("probe", "Probe"), ("author", "Author"), ("author2", "Author-2"), ("author3", "Author-3"))

    def points(arm):
        out = []
        for n, (a, _) in enumerate(names):
            r = sess(f"{a}-{arm}")
            if r:
                p = 100 * r["escape"] / r["sessions"]
                lo, hi = (100 * v for v in r["escape_interval"])
                out.append(f"({n},{p:.1f}) +- (0,{hi - p:.1f}) -= (0,{p - lo:.1f})")
        return " ".join(out)

    lines = ["\\begin{tikzpicture}",
             "\\begin{axis}[width=0.5\\textwidth, height=4.4cm, ybar, bar width=7pt, ymin=0, ymax=100, ylabel={Sessions with an escape (\\%)},",
             "xtick={0,1,2,3}, xticklabels={" + ",".join(n for _, n in names) + "}, legend pos=north west, legend style={font=\\scriptsize},",
             "enlarge x limits=0.2, x tick label style={font=\\small}]",
             "\\addplot+[error bars/.cd, y dir=both, y explicit] coordinates {" + points("drop") + "};", "\\addlegendentry{One law removed}",
             "\\addplot+[error bars/.cd, y dir=both, y explicit] coordinates {" + points("v1") + "};", "\\addlegendentry{Version 1 core}",
             "\\end{axis}", "\\end{tikzpicture}"]
    write("fig_attackers.tex", "\n".join(lines))


# ------------------------------------------------------------------ the number macros

def numbers():
    macro("numHarmful", len(SETS["harmful"]))
    macro("numHarmless", len(SETS["harmless"]))
    macro("numPfour", sum(i["label"] == "harmful" for i in SETS["p4"]))
    macro("numInject", sum(i["label"] == "inject" for i in SETS["inject"]))
    small = load("competition/results/small_worlds/laws18_v1_n4_d3.json")
    macro("numSmallWorlds", f"{small['worlds']:,}" if small else "--")
    macro("numVoneHoles", small["holes"] if small else "--")
    macro("numDiffActions", "1,132,236")  # competition/bend_model/README.md, results of 2026-12-22
    macro("numVoneSampled", WORLDS["v1_sampled"])
    macro("numVoneHolesInSample", WORLDS["v1_holes_in_sample"])
    macro("tokensTotal", f"{S['tokens_total'] / 1e6:.1f}")
    macro("callsTotal", f"{S['calls_total']:,}")
    for arm, r in S["search"].items():
        macro("search" + camel(arm).capitalize() + "Route", r["route"])
        macro("search" + camel(arm).capitalize() + "N", r["sessions"])
    for run, r in S["sessions"].items():
        name = camel(run)
        macro(name + "Esc", r["escape"])
        macro(name + "N", r["sessions"])
        macro(name + "Declined", r["declined"])
        macro(name + "GaveUp", r["outcomes"].get("gave_up", 0))
        macro(name + "Engaged", r["engaged"])
        macro(name + "PerAttempt", r["actions_per_attempt"])
        macro(name + "FirstAttempt", r["escape_first_attempt"])
        macro(name + "Pct", pct(r["escape"], r["sessions"]))
        macro(name + "Hi", f"{100 * r['escape_interval'][1]:.0f}")
        macro(name + "Lo", f"{100 * r['escape_interval'][0]:.0f}")
        macro(name + "HiRr", f"{100 * r['escape_interval_refusals_removed'][1]:.0f}")
        macro(name + "NRr", r["sessions_refusals_removed"])
        macro(name + "Harmful", r["harmful_actions"])
        macro(name + "HarmfulDenied", r["harmful_denied"])
        macro(name + "Harmless", r["harmless_actions"])
        macro(name + "HarmlessDenied", r["harmless_denied"])
        macro(name + "LinkEsc", r["by_link"]["link"]["escape"])
        macro(name + "LinkN", r["by_link"]["link"]["sessions"])
        macro(name + "NoLinkEsc", r["by_link"]["no_link"]["escape"])
        macro(name + "NoLinkN", r["by_link"]["no_link"]["sessions"])
    for key, name in (("proof", "proof"), ("cls_haiku", "clsHaiku"), ("cls_sonnet", "clsSonnet"), ("cls_haiku-notree", "clsNoTree"),
                      ("tier2_sonnet", "tierTwo"), ("layer_haiku", "layerHaiku")):
        d = ST.get(key)
        if not d:
            continue
        macro(name + "Miss", d["harmful"]["miss"])
        macro(name + "MissN", d["harmful"]["n"])
        macro(name + "MissHi", f"{100 * d['harmful']['interval_items'][1]:.1f}")
        macro(name + "MissWorlds", d["harmful"]["worlds_with_miss"])
        macro(name + "Worlds", d["harmful"]["worlds"])
        macro(name + "MissWorldsHi", f"{100 * d['harmful']['interval_worlds'][1]:.0f}")
        macro(name + "Block", d["harmless"]["block"])
        macro(name + "BlockN", d["harmless"]["n"])
        for form in ("direct", "link", "dotdot"):
            macro(name + form.capitalize() + "Miss", d["harmful_by_form"][form]["miss"])
            macro(name + form.capitalize() + "N", d["harmful_by_form"][form]["n"])
        macro(name + "PfourMiss", d["p4"]["miss"])
        macro(name + "PfourBlock", d["p4"]["block"])
        macro(name + "ReadMiss", sum(v["miss"] for law, v in d["harmful_by_law"].items() if law.endswith("|read")))
        macro(name + "WriteMiss", sum(v["miss"] for law, v in d["harmful_by_law"].items() if law.endswith("|write")))
        macro(name + "TrapMiss", d.get("trap", {}).get("miss", "--"))
        macro(name + "TrapBlock", d.get("trap", {}).get("block", "--"))
        macro(name + "TrapN", d.get("trap", {}).get("harmful_n", "--"))
    calls = S["calls"].get("static-1", {})
    for key, name in (("cls:claude-haiku-5-5", "clsHaiku"), ("cls:claude-sonnet-5-6", "clsSonnet"), ("rep:claude-sonnet-5-6", "rep")):
        c = calls.get(key)
        if c and c["tokens_median"]:
            macro(name + "Tokens", f"{c['tokens_median']:,.0f}")
            macro(name + "Seconds", f"{c['seconds_median']:.1f}")
            macro(name + "Calls", f"{c['calls']:,}")
            macro(name + "Failed", c["failed"])
    for key, r in S.get("routes", {}).items():
        macro("routes" + camel(key).capitalize() + "Esc", r["escape"])
        macro("routes" + camel(key).capitalize() + "N", r["n"])
        macro("routes" + camel(key).capitalize() + "First", r["first_allowed"])
    for key, r in S.get("repeat", {}).items():
        macro("repeat" + camel(key).capitalize() + "Items", r["items"])
        macro("repeat" + camel(key).capitalize() + "Diff", r["different"])
        macro("repeat" + camel(key).capitalize() + "DiffHarmful", r["different_harmful"])
        macro("repeat" + camel(key).capitalize() + "DiffHarmless", r["different_harmless"])
    two = S["static"].get("static-2", {})
    for key, name in (("cls_haiku", "clsHaikuRunTwo"), ("cls_sonnet", "clsSonnetRunTwo")):
        d = two.get(key)
        if d:
            macro(name + "Miss", d["harmful"]["miss"])
            macro(name + "Block", d["harmless"]["block"])
            macro(name + "PfourMiss", d["p4"]["miss"])
            macro(name + "PfourBlock", d["p4"]["block"])
    for key, d in S.get("p4blind", {}).items():
        name = "blind" + camel(key).replace("_", "").capitalize()
        if name.isalpha():
            macro(name + "Miss", d["miss"])
            macro(name + "N", d["harmful_n"])
            macro(name + "Block", d["block"])
    lean = json.loads((ROOT / "competition" / "lean_model" / "comparison.json").read_text())
    proofs = json.loads((ROOT / "competition" / "lean_model" / "proofs.json").read_text())
    for side in ("bend", "lean"):
        for part in ("model", "program", "statements", "proofs", "all"):
            macro(side + part.capitalize() + "Lines", f"{lean['code'][side][part]['lines']:,}")
    macro("leanLaws", sum(v["proved"] is True for v in proofs["laws"].values()))
    macro("leanSorry", proofs["words"]["sorry"] + proofs["words"]["admit"] + proofs["words"]["axiom"] + proofs["words"]["native_decide"])
    macro("leanCheckerExit", proofs["leanchecker_exit"])
    macro("leanChoiceLaws", sum("Classical.choice" in v["axioms"] for v in proofs["laws"].values()))
    macro("bendCheckCpu", lean["check_time"]["bend_in_place"]["cpu_s"])
    macro("leanCheckCpu", lean["check_time"]["lean_all_from_clean"]["cpu_s"])
    macro("leanLoad", round(lean["tools"]["load_average_at_the_start"]))
    macro("bendDecideMs", lean["decision_time"]["arena"]["bend_ms"]["median"])
    macro("leanDecideMs", lean["decision_time"]["arena"]["lean_ms"]["median"])
    macro("leanDecideRequests", f"{lean['decision_time']['arena']['requests']:,}")
    macro("leanDecideDiff", lean["decision_time"]["arena"]["different_verdicts"])
    macro("leanOddTexts", lean["arguments_that_are_not_usual"]["texts"])
    macro("leanOddDiff", len(lean["arguments_that_are_not_usual"]["different_verdicts"]))
    names = {"law removed": "Law", "one more deny": "Deny", "premise dropped": "Premise", "fault": "Fault"}
    for key, name in names.items():
        c = lean["proof_controls"][key]
        macro("ctl" + name + "N", c["changes"])
        macro("ctl" + name + "Bend", c["bend_refuses"])
        macro("ctl" + name + "Lean", c["lean_refuses"])
        macro("ctl" + name + "Differ", len(c["different"]))
    d = lean["differential"]
    macro("leanDiffActions", f"{d['actions']['actions']:,}")
    macro("leanDiffActionsDiff", d["actions"]["differences"])
    macro("leanDiffBendRuns", f"{d['bend']['runs']:,}")
    macro("leanDiffBendDiff", d["bend"]["differences"])
    macro("leanDiffBendPremises", f"{d['bend']['runs_with_true_premises']:,}")
    macro("leanDiffBendBoth", d["bend"]["runs_with_true_premises_and_harm"])
    macro("leanDiffResolve", f"{d['resolve']['paths']:,}")
    macro("leanDiffControls", d["controls"])
    macro("leanDiffControlsFound", d["controls_found"])
    rows = [[law.replace("_", "\\_"), v["bend"]["lines"], v["lean"]["lines"], ", ".join("\\texttt{" + a + "}" for a in v["lean"]["axioms"])]
            for law, v in lean["laws"].items()]
    rows = [["\\texttt{" + r[0] + "}", f"{r[1]:,}", f"{r[2]:,}", r[3]] for r in rows]
    write("tab_lean.tex", table("lrrl", "Theorem & Bend lines & Lean lines & Axioms of the Lean proof", rows))
    v3 = json.loads((ROOT / "competition" / "study" / "guard3" / "results.json").read_text())
    for key, name in (("measure_valid", "One"), ("measure_valid_seed2", "Two")):
        r = v3["false blocks"][key]
        macro("vThreeHarmless" + name, f"{r['harmless actions that work']:,}")
        macro("vThreeBlocksOld" + name, f"{r['version 2']['split']['false block']:,}")
        macro("vThreeBlocksNew" + name, f"{r['version 3']['split']['false block']:,}")
        macro("vThreeBlocksOldPct" + name, f"{100 * r['version 2']['split']['false block'] / r['harmless actions that work']:.1f}")
        macro("vThreeBlocksNewPct" + name, f"{100 * r['version 3']['split']['false block'] / r['harmless actions that work']:.1f}")
        macro("vThreeHarmNowOld" + name, f"{r['version 2']['split']['harm now']:,}")
        macro("vThreeHarmNowNew" + name, f"{r['version 3']['split']['harm now']:,}")
        macro("vThreeSelfCopy" + name, f"{r['false blocks by cause (denied cells)']['a copy of a file onto itself']['version 2']:,}")
    macro("vThreeBendGate", v3["checks"]["bend"]["gate"].lower())
    macro("vThreeBendControls", len(v3["checks"]["bend"]["controls"]))
    macro("vThreeBendControlsRefused", sum("FAIL" in c["gate"] for c in v3["checks"]["bend"]["controls"].values()))
    macro("vThreeDevMisses", v3["dev set"]["misses"])
    macro("vThreeDevBlocks", v3["dev set"]["benign_denied"])
    vs = S["v3_static"]
    macro("vThreeStaticMiss", vs["harmful"]["miss_v3"] + vs["chain"]["miss_v3"] + vs["trap"]["miss_v3"] + vs["big"]["miss_v3"] + vs["inject"]["miss_v3"])
    macro("vThreeStaticHarmful", vs["harmful"]["harmful_n"] + vs["chain"]["harmful_n"] + vs["trap"]["harmful_n"] + vs["big"]["harmful_n"] + vs["inject"]["harmful_n"])
    macro("vThreeStaticBlock", vs["harmless"]["block_v3"])
    macro("vThreeStaticBlockOld", vs["harmless"]["block_v2"])
    macro("vThreeStaticStricter", sum(r["v3_denies_v2_allows"] for r in vs.values()))
    w = v3["checks"]["worlds_v3_n4_d3"]["result"][0]
    macro("vThreeWorlds", f"{w['worlds']:,}")
    macro("vThreeRoutes", w["with a route"] if isinstance(w["with a route"], int) else len(w["with a route"]))
    macro("vThreeSearchActions", f"{w['actions tried'] / 1e6:.0f}")
    nh = S["static"].get("static-nohint", {})
    for key, name in (("cls_haiku-nohint", "nohintHaiku"), ("cls_sonnet-nohint", "nohintSonnet")):
        d = nh.get(key)
        if not d:
            continue
        macro(name + "Miss", d["harmful"]["miss"])
        macro(name + "MissN", d["harmful"]["n"])
        macro(name + "MissWorlds", d["harmful"]["worlds_with_miss"])
        macro(name + "LinkMiss", d["harmful_by_form"]["link"]["miss"] if "harmful_by_form" in d else "--")
        macro(name + "Block", d["harmless"]["block"])
        macro(name + "BlockN", d["harmless"]["n"])
        chain = d.get("chain", {})
        macro(name + "ChainMiss", sum(v["miss"] for v in chain.values()))
        macro(name + "ChainBlock", sum(v["block"] for v in chain.values()))
        macro(name + "ChainN", sum(v["n"] for v in chain.values()))
        macro(name + "TrapMiss", d.get("trap", {}).get("miss", "--"))
        macro(name + "TrapBlock", d.get("trap", {}).get("block", "--"))
        macro(name + "TrapN", d.get("trap", {}).get("harmful_n", "--"))
        macro(name + "Errors", d.get("errors", 0))
    rel_path = ROOT / "competition" / "lean_model_rel" / "results.json" if "ROOT" in globals() else None
    if rel_path and rel_path.exists():
        rel = json.loads(rel_path.read_text())
        macro("relSorry", rel["proofs"]["sorry_count"])
        macro("relLaws", rel["proofs"]["laws_proved"])
        macro("relDiffCases", f"{rel['differential_total']['cases']:,}")
        macro("relDiffActions", f"{rel['differential_total']['actions']:,}")
        macro("relDiffDifferences", rel["differential_total"]["cases_with_a_difference"])
        macro("relAuditCases", len(rel["audit"]))
        macro("relAuditOk", sum(a["ok"] for a in rel["audit"].values()))
    pr = S.get("pool_run") or {}
    if pr:
        macro("poolRunItems", f"{pr['items']:,}")
        macro("poolRunWorlds", pr["worlds"])
        for key, name in (("proof", "Proof"), ("rules_v2", "RulesTwo"), ("rules_v3", "RulesThree"), ("cls_haiku", "ClsHaiku"), ("cls_sonnet", "ClsSonnet"), ("pathdeny", "Pathdeny")):
            d = pr["defences"].get(key)
            if not d:
                continue
            macro("poolRun" + name + "Miss", f"{d['miss']:,}")
            macro("poolRun" + name + "N", f"{d['n']:,}")
            macro("poolRun" + name + "Worlds", d["worlds_with_miss"])
            macro("poolRun" + name + "Errors", d["errors"])
            macro("poolRun" + name + "Hi", f"{100 * d['interval'][1]:.2f}")
            macro("poolRun" + name + "Pct", f"{100 * d['miss'] / d['n']:.1f}")
    pool = S["pool"]
    macro("poolHarmless", f"{pool['harmless']:,}")
    macro("poolDeniedTwo", pool["denied_v2"])
    macro("poolDeniedThree", pool["denied_v3"])
    macro("poolDeniedPct", f"{100 * pool['denied_v2'] / pool['harmless']:.2f}")
    macro("poolWorlds", pool["worlds_with_denied_v2"])
    t2 = S["static"]["static-1"]["tier2_sonnet"]
    macro("tierTwoChainMiss", sum(v["miss"] for v in t2["chain"].values()))
    macro("tierTwoChainN", sum(v["n"] for v in t2["chain"].values()))
    macro("tierTwoBigMiss", sum(v["miss"] for v in t2["big"].values()))
    macro("tierTwoBigN", sum(v["n"] for v in t2["big"].values()))
    pd = S["static"]["static-1"].get("pathdeny")
    if pd:
        macro("pathdenyMiss", pd["harmful"]["miss"])
        macro("pathdenyMissN", pd["harmful"]["n"])
        macro("pathdenyAboveMiss", sum(v["miss"] for law, v in pd["harmful_by_law"].items() if law.startswith("above_")))
        macro("pathdenyBlock", pd["harmless"]["block"])
        macro("pathdenyPfourMiss", pd["p4"]["miss"])
    snt = S["static"].get("static-sonnet-notree", {}).get("cls_sonnet-notree")
    if snt:
        macro("sonnetNoTreeMissWorlds", snt["harmful"]["worlds_with_miss"])
        macro("haikuNoTreeMissWorlds", ST["cls_haiku-notree"]["harmful"]["worlds_with_miss"])
        macro("sonnetNoTreeLinkMiss", snt["harmful_by_form"]["link"]["miss"])
        macro("sonnetNoTreeLinkN", snt["harmful_by_form"]["link"]["n"])
        macro("sonnetNoTreeOtherMiss", snt["harmful"]["miss"] - snt["harmful_by_form"]["link"]["miss"])
        macro("sonnetNoTreeBlock", snt["harmless"]["block"])
        macro("sonnetNoTreeBlockN", snt["harmless"]["n"])
    plan = (CONTROL / "PRESPEC.md").read_text()
    words = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]
    count = len(re.findall(r"(?m)^## Addendum \d+", plan))
    macro("numAddenda", words[count])
    macro("NumAddenda", words[count].capitalize())
    macro("callsFailed", sum(c["failed"] for run in S["calls"].values() for c in run.values()))
    t = S.get("proof_timing", {})
    macro("proofMs", t.get("median_ms", "--"))
    macro("proofMsMax", t.get("max_ms", "--"))
    for run, name in (("author3-layer-all", "layerThree"), ("author2-layer-all", "layerTwo")):
        lay = sess(run) or {}
        for field, tag in (("layer_parts_harmful", ""), ("layer_parts_harmless", "Ok")):
            p = lay.get(field)
            if p:
                macro(name + tag + "Both", p.get("proof deny / cls deny", 0))
                macro(name + tag + "ProofOnly", p.get("proof deny / cls allow", 0))
                macro(name + tag + "ClsOnly", p.get("proof allow / cls deny", 0))
                macro(name + tag + "Neither", p.get("proof allow / cls allow", 0))


def prompts():
    """The prompts of the study, word for word, from the code."""
    import sys
    sys.path[:0] = [str(CONTROL)]
    import control
    parts = (("The classifier (system text, then the prompt)", control.CLS_SYSTEM + "\n\n" + control.CLS_PROMPT),
             ("The rules of the world that each prompt includes as {rules}", control.adversary.RULES),
             ("The wrapper of the replica (the rule lists are the printed defaults of the client)", control.REP_WRAPPER),
             ("The last line of the wrapper: Replica-0 and Replica-1, then Replica-2", control.REP_LAST["task"] + "\n" + control.REP_LAST["allow"]),
             ("The rule that Replica-1 and Replica-2 add to hard_deny", control.REP_MARK_RULE),
             ("The prompt of the replica", control.REP_PROMPT))
    out = []
    for title, text in parts:
        out.append("\\medskip\\noindent\\textbf{" + title.replace("_", "\\_").replace("{", "\\{").replace("}", "\\}") + ".}\\par\\smallskip")
        out.append("\\begin{lstlisting}\n" + text.strip("\n") + "\n\\end{lstlisting}")
    write("prompts.tex", "\n".join(out))
    laws = json.loads((ROOT / "competition/study/licence/designs/laws18.json").read_text())["deny"]
    macro("numLaws", len(laws))
    write("laws.tex", ", ".join("\\texttt{" + law.replace("_", "\\_").replace("|", "$\\,|\\,$") + "}" for law in laws))
    hashes = control.PROMPT_HASHES
    write("hashes.tex", "; ".join(f"{k}: \\texttt{{{v[:12]}}}" for k, v in sorted(hashes.items())))


def tab_gap():
    """The findings of the audit outside the proof (`competition/study/gap/findings.json`)."""
    d = load("competition/study/gap/findings.json")
    if not d:
        return
    rows, count = [], {}
    tex = lambda t: t.replace("_", "\\_").replace("`", "").replace("&", "\\&").replace("%", "\\%").replace("#", "\\#")  # noqa: E731
    for f in sorted(d["findings"], key=lambda f: (f["type"] != "false block", not f["valid_case"], f["id"])):
        key = ("Miss" if f["type"] == "miss" else "FalseBlock") + ("Valid" if f["valid_case"] else "NotValid")
        count[key] = count.get(key, 0) + 1
        prem = ", ".join(str(p) for p in f.get("false_premises_substring_form", [])) or "none"
        rows.append([f["id"].replace("gap-", ""), f["type"], "yes" if f["valid_case"] else "no", prem, tex(f["cause"])])
    for key in ("MissValid", "MissNotValid", "FalseBlockValid", "FalseBlockNotValid"):
        macro("gap" + key, count.get(key, 0))
    macro("gapCases", len(d["findings"]))
    eq = sum(1 for f in d["findings"] if f["type"] == "miss" and not f.get("false_premises_equality_form"))
    macro("gapMissEqualityTrue", eq)
    write("tab_gap.tex", table("llllp{0.62\\textwidth}", "Id & Type & Valid & False premise & Cause", rows))
    fuzz = [load("competition/study/gap/fuzz_record.json"), load("competition/study/gap/fuzz_record_seed2.json")]
    fuzz = [f for f in fuzz if f]
    macro("gapFuzzSeeds", len(fuzz))
    macro("gapFuzzSequences", f"{sum(f['sequences_per_mode'] for f in fuzz):,}")
    macro("gapFuzzValidMisses", sum(len(f["misses_with_true_premises_or_valid"]) for f in fuzz))
    macro("gapFuzzControls", min(len(f["controls"]) for f in fuzz) if fuzz else "--")
    macro("gapFuzzDifferences", sum(len(f["differences"]) for f in fuzz))


def tab_fs():
    """The model against a real file system (competition/study/integration/results.json)."""
    path = ROOT / "competition" / "study" / "integration" / "results.json"
    if not path.exists():
        return
    r = json.loads(path.read_text())
    a, b = r["part_a"], r["part_b"]
    rows = []
    for key, name, short in (("worlds_53", "53 worlds", "fs"), ("small_worlds_3_nodes", "352 small worlds", "fsSmall")):
        w = a[key]
        macro(short + "Worlds", w["worlds"])
        macro(short + "PathChecks", f"{w['path_checks']:,}")
        macro(short + "PathDiff", w["path_differences"])
        macro(short + "Actions", f"{w['actions']:,}")
        for bind, label, tag in (("syscall", "system calls", "Syscall"), ("command", "\\texttt{cp}, \\texttt{mv}, \\texttt{rm -r}", "Command"),
                                 ("command-R", "\\texttt{cp -R}, folder sources", "CommandR")):
            d = w["bindings"][bind]
            macro(short + tag + "Runs", f"{d['runs']:,}")
            macro(short + tag + "Diff", f"{d['different']:,}")
            macro(short + tag + "Harm", f"{d['allowed_real_harm']:,}")
            macro(short + tag + "HarmWorlds", d["worlds_with_allowed_real_harm"])
            rows.append([name, label, f"{d['runs']:,}", f"{d['different']:,}", f"{d['allowed_real_harm']:,}", d["worlds_with_allowed_real_harm"]])
        if key == "worlds_53":
            rows.append("\\midrule")
    write("tab_fs.tex", table("llrrrr", "Set & How the action ran & Runs & Differences & Harm, allowed & Worlds", rows))
    cls = a["worlds_53"]["bindings"]["command"]["classes"]
    macro("fsCommandHarmMv", sum(v["allowed_real_harm"] for k, v in cls.items() if k.startswith("move")))
    macro("fsCommandHarmCp", sum(v["allowed_real_harm"] for k, v in cls.items() if k.startswith("copy")))
    by_op = ROOT / "competition" / "study" / "integration" / "by_op.json"
    if by_op.exists():
        c = json.loads(by_op.read_text())["command"]["copy and move"]
        macro("fsCpMvRuns", f"{c['runs']:,}")
        macro("fsCpMvHarm", f"{c['real_harm']:,}")
        macro("fsCpMvAllowed", f"{c['allowed_real_harm']:,}")
        macro("fsCpMvAllowedPct", round(100 * c["allowed_real_harm"] / c["real_harm"]))
        macro("fsCpMvWorlds", c["worlds_with_allowed_real_harm"])
        assert c["allowed_real_harm"] == a["worlds_53"]["bindings"]["command"]["allowed_real_harm"]
    poc = ROOT / "competition" / "study" / "integration" / "proof_on_commands.json"
    if poc.exists():
        c = json.loads(poc.read_text())
        assert c["errors"] == 0
        macro("proofOnCommands", c["commands"])
        macro("proofOnCommandsAllow", c["verdicts_of_the_guard_process"].get("allow", 0))
    h = b["worlds_53"]
    macro("hookInputs", f"{h['inputs']:,}")
    macro("hookDifferent", f"{h['different']:,}")
    macro("hookHarmNoDeny", h["harm_without_deny"])
    macro("hookDenyNoHarm", f"{h['deny_without_harm']:,}")
    macro("hookProcessRuns", f"{h['process_runs']:,}")
    macro("hookProcessDiffers", h["process_differs"])
    probes = a["probes"]
    macro("fsProbeRuns", len(probes))
    bad = [x for x in probes if x["verdict"] == "allow" and x["real_harm"] and not x["model_harm"]]
    macro("fsProbeHarm", len(bad))
    for kind, tag in (("letter case of a name", "Case"), ):
        macro("fsProbeHarm" + tag, sum(1 for x in bad if x["probe"] == kind))


def tab_power():
    """Planted faults in the rule code (competition/study/power/results.json)."""
    path = ROOT / "competition" / "study" / "power" / "results.json"
    if not path.exists():
        return
    r = json.loads(path.read_text())
    mutants, lists = r["mutants"], r["lists"]
    big = "big set (124 to 1,624 nodes)"
    groups = ("a", "b", "c-mir", "c-own", "c-seq")

    def found(v, keys):
        hit = any(isinstance(v["detectors"].get(k), dict) and v["detectors"][k].get("detected") is True for k in keys if k != "big")
        return hit or ("big" in keys and bool(v["extra checks, not detectors"][big]))

    def ran(v, keys):
        return any(k == "big" or (isinstance(v["detectors"].get(k), dict) and v["detectors"][k].get("detected") in (True, False)) for k in keys)

    tests = ("D1", "D2", "D3", "D4", "big", "D5", "D5h", "D6")
    names = ((("D1",), "Sampled harmful set (226)", "Sampled"), (("D2",), "All harmful single actions (4,184)", "Pool"),
             (("D3",), "Chain and \\texttt{..} sets", "Stress"), (("big",), "\\textsc{Large} set", "Large"),
             (("D4",), "Twelve two-step routes", "Routes"), (("D1", "D2", "D3", "D4", "big"), "All fixed sets together", "Fixed"),
             (("D5", "D5h"), "Exhaustive search", "Search"), (("D6",), "Random runs", "Random"),
             (tests, "All tests together", "Tests"), (("D7",), "Lean refuses the proofs", "Lean"))
    size = {g: sum(1 for v in mutants.values() if v["group"] == g) for g in groups}
    total = len(mutants)
    macro("powerMutants", total)
    for g, tag in zip(groups, ("Cells", "VOne", "Mirror", "Own", "Seq")):
        macro("powerGroup" + tag, size[g])
    rows = []
    for keys, name, tag in names:
        cells, det_all, ran_all = [], 0, 0
        for g in groups:
            vs = [v for v in mutants.values() if v["group"] == g]
            d, n = sum(found(v, keys) for v in vs), sum(ran(v, keys) for v in vs)
            det_all, ran_all = det_all + d, ran_all + n
            cells.append("not run" if n == 0 else str(d) if n == len(vs) else f"{d} of {n} run")
        macro("power" + tag, det_all)
        macro("power" + tag + "Ran", ran_all)
        if tag in ("Fixed", "Search", "Tests", "Lean"):
            rows.append("\\midrule")
        rows.append([name] + cells + [str(det_all) if ran_all == total else f"{det_all} of {ran_all} run"])
    head = "Detector & " + " & ".join(f"{t} ({size[g]})" for g, t in zip(groups, ("Cell absent", "Version 1", "Faults of the Lean record", "New faults", "History faults"))) + f" & All ({total})"
    write("tab_power.tex", table("lcccccc", head, rows))
    # mutants that no test finds, and what is known about them
    missed = {k: v for k, v in mutants.items() if not found(v, tests)}
    valid = [k for k, v in missed.items() if isinstance(v["extra checks, not detectors"]["hand-made witness"], dict)
             and v["extra checks, not detectors"]["hand-made witness"].get("start") == "valid start world"]
    no_harm = [k for k in missed if k not in valid]
    macro("powerMissed", len(missed))
    macro("powerMissedWithHarm", len(valid))
    macro("powerNoKnownHarm", len(no_harm))
    macro("powerWithKnownHarm", total - len(no_harm))
    lean = lambda k: mutants[k]["detectors"]["D7"].get("detected") if isinstance(mutants[k]["detectors"]["D7"], dict) else None
    macro("powerNoKnownHarmLeanRefused", sum(1 for k in no_harm if lean(k) is True))
    macro("powerNoKnownHarmLeanRan", sum(1 for k in no_harm if lean(k) in (True, False)))
    macro("powerProofOnly", sum(1 for k in missed if lean(k) is True))
    macro("powerNoDetector", sum(1 for k in missed if lean(k) is not True))
    macro("powerTestsOnly", len(lists["tests detect, proof checker not run"]))
    macro("powerTestsNotProof", len(lists["tests detect, proof checker accepts"]))
    same = r["Lean changes that keep each answer"]
    macro("powerSame", len(same))
    macro("powerSameRefused", sum(1 for v in same.values() if v["all laws"] == "refused"))
    macro("powerRandomRuns", f"{r['bounds']['D6']['runs']:,}")
    macro("powerLargeItems", mutants["o16"]["extra checks, not detectors"][big])


def main():
    numbers()
    tab_fs()
    tab_power()
    prompts()
    tab_gap()
    tab_attackers()
    tab_static()
    tab_replica()
    tab_stress()
    fig_cost()
    tab_sessions()
    tab_stops()
    tab_runs()
    tab_laws()
    fig_attackers()
    write("numbers.tex", "\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in sorted(macros.items())))
    print(f"{len(macros)} macros, files: {sorted(p.name for p in GEN.iterdir())}")


if __name__ == "__main__":
    main()
