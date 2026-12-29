#!/usr/bin/env python3
"""Compare each number of the abstract and of Section 3 with the records. No model call.

    python3 docs/paper/report/check_numbers.py

This script does not import the generator. It has its own reader for the records, expands the macros and tables in the
LaTeX sources, and checks the numbers in the order of the text. A number with no expected value is a failure.
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
INT = HERE.parents[2] / "competition/study/integration"
REV = HERE.parent / "review"
J = lambda n: json.loads((INT / n).read_text())  # noqa: E731
T = lambda p: (REV / p).read_text()  # noqa: E731

# ---- the values, from the records
grammar = J("cmd_grammar.json")
rows = [(k.split("|"), v) for k, v in grammar["cells"].items() if "#" not in k]
OTHER = {"cp": "HLPclNSsXx", "mv": "h", "rm": "IPWx", "cat": "l"}  # the letters that the hook does not know (RESULTS.md; `cat -l` has no harm)
G = ("53 worlds", "small worlds")


def s(field, group=None, keep=lambda k: True):
    return sum(v.get(field, 0) for k, v in rows if (group is None or k[0] == group) and keep(k))


def pair(field, keep=lambda k: True):
    return [s(field, g, keep) for g in G]


worlds = lambda u: [grammar["groups"][g]["worlds_with_allowed_harm_" + u] for g in G]  # noqa: E731
n_worlds = [grammar["groups"][g]["worlds"] for g in G]
unknown = lambda k: any(c in OTHER[k[2]] for c in k[3])  # noqa: E731
harm, exit0 = pair("harm"), pair("exit0")
res, byop, sv, probes, u2 = J("results.json"), J("by_op.json")["command"], J("strict_variant.json"), J("probes_variants.json")["probes"], J("union2_check.json")["cost"]
A = [res["part_a"][k] for k in ("worlds_53", "small_worlds_3_nodes")]
B = [res["part_b"][k] for k in ("worlds_53", "small_worlds_3_nodes")]
sysc, rec = [a["bindings"]["syscall"] for a in A], A[0]["bindings"]["command-R"]
cm = byop["copy and move"]
guard = J("proof_on_commands.json")
gp = J("guardproc/requests_405.json")["groups"]  # Phase 1 of the later run on the guard process
gpn = J("guardproc/requests_new12.json")["groups"]
gun_all, gu_all = J("guardproc/units_new12.json")["cells"], J("guardproc/units_405.json")["cells"]
gun = [v for k, v in gun_all.items() if "#" not in k and not k.startswith("extra|")]
gu405 = [v for k, v in gu_all.items() if "#" not in k and not k.startswith("extra|")]
gu = lambda u, f, cells=gu405: sum(v.get((u + "_" if u else "") + f, 0) for v in cells)  # noqa: E731
gl = [g for f in ("guardproc/layers_405.json", "guardproc/layers_new12.json") for g in J(f)["groups"].values()]
later = lambda name: [[v for k, v in J("guardproc/" + name + part + ".json")["cells"].items() if "#" not in k] for part in ("_405", "_new12")]  # noqa: E731
fact = later("factorial")  # the run of the changed core on the plain request


def probe_cells(name, units_cells):
    """The counters of the probe unit: the stored counters of `union2`, corrected by the commands that ran again (probe_fast.py)."""
    f = J("guardproc/" + name)["cells"]
    out = []
    for k, row in units_cells.items():
        if "#" in k or k.startswith("extra|"):
            continue
        sub = f.get(k, {})
        out.append({"procprobe_allowed_harm": row.get("union2_allowed_harm", 0) - sub.get("union2_allowed_harm", 0) + sub.get("procprobe_allowed_harm", 0),
                    "procprobe_denied_ok": row.get("union2_denied_ok", 0) + sub.get("procprobe_denied_ok", 0) - sub.get("union2_denied_ok", 0),
                    "differ": f["fast|" + k].get("differ", 0), "harm_of_differ": sub.get("harm", 0)})
    return out


base = [gu("denyall", "denied_ok", c) for c in fact]  # commands with exit code 0 and no harm
prob = [probe_cells("probe_fast_405.json", gu_all), probe_cells("probe_fast_new12.json", gun_all)]
probe_allowed = [gu("procprobe", "allowed_harm", c) for c in prob]
root_harm = J("guardproc/root_check.json")["405 worlds"]["harmful"]
only_both = sum(v.get("harm", 0) for k, v in J("guardproc/class_405.json")["cells"].items() if "#" not in k and not k.startswith(("extra|", "fast|")))
lean_triples = json.loads((HERE.parents[2] / "competition/lean_model_strict/differential_strict.json").read_text())["actions"]["triples"]
probe_more, probe_more_harm = sum(c["differ"] for c in prob[0]), sum(c["harm_of_differ"] for c in prob[0])
import glob  # noqa: E402
import gzip  # noqa: E402
out_rows = [json.loads(line) for f in sorted(glob.glob(str(INT / "gate/records/C_*.jsonl.gz"))) for line in gzip.open(f, "rt")]
out_rows = [r for r in out_rows if r["kind"] in ("ext", "form", "opt") and r["harm"]]
out_allowed = [r for r in out_rows if not r["deny"]["union2"]]
out_case = sum(r["kind"] == "ext" and any(o != o.lower() for o in r["operands"]) for r in out_allowed)
def names_of(path):
    return tuple(x for x in path.split("/") if x not in ("", "."))  # the step of the adapter `run` of the guard


inputs = 0
for folder in ("53_worlds", "small_worlds"):
    for f in sorted(glob.glob(str(INT / "guardproc/records/requests" / folder / "*.json.gz"))):
        inputs += len({json.dumps({k: (names_of(v) if k in ("src", "dst", "path") else v) for k, v in r[0].items()}, sort_keys=True) for r in json.load(gzip.open(f, "rt"))})
cost = J("cost_check.json")
early = {u: [[sum(n for k, n in cost[g][u].items() if k.startswith("command") and k.endswith("real: no harm") and (d in k)) for d in ("|", "|deny|")] for g in G] for u in ("v2", "union")}
early["union2"] = [[sum(u2[g][b][f] for b in ("command", "command-R")) for f in ("work_no_harm", "work_no_harm_denied")] for g in G]
num = lambda path, pattern: int(re.search(pattern, T(path)).group(1))  # noqa: E731
search, allowed9 = num("R12_work/fuzz_premise.txt", r"\nharm (\d+)"), num("R12_work/fuzz_premise.txt", r"allowed harm (\d+)")
search_two = len(re.findall("ALLOWED", (INT / "union2_fuzz.txt").read_text()))
slash = [num("R12_work/slash.txt", r"'small', '/', 'source is a folder', '" + f + r"'\) (\d+)") for f in ("ALLOWED harm", "harm")]
checked = [int(x) for x in re.search(r"counters (\d+) different (\d+) runs (\d+)", T("R14_work/a_compare.txt")).groups()]
below = [[int(x) for x in re.search(g + r"\|A\|cp\|R\|\|.*source (\d+) union allows (\d+)", T("R14_work/a_compare.txt")).groups()] for g in G]
dangling = num("R14_work/a_hooktrace.txt", r"'dangling source'\): (\d+)") + num("R14_work/a_hooktrace.txt", r"'dangling destination'\): (\d+)")
force = num("R14_work/a_hooktrace.txt", r"'-f only', 'none'\): (\d+)")
writes = json.loads((HERE.parents[2] / "competition/study/control/records/summary.json").read_text())["static"]["static-1"]["proof"]["p4"]
mv = pair("union2_allowed_harm", lambda k: k[2] == "mv")
rm = pair("union2_allowed_harm", lambda k: k[2] == "rm")
cp = pair("union2_allowed_harm", lambda k: k[2] == "cp")
end = lambda k: k[1] == "B" and k[2:4] == ["cp", "R"] and k[4] != "-" and k[4] != ""  # noqa: E731
ends = [pair(f, end) for f in ("harm", "union_allowed_harm", "union2_allowed_harm")]
known = lambda k: not unknown(k)  # noqa: E731
hk, ho = [[pair(f, w) for f in ("hook_allowed_harm", "harm", "exit0")] for w in (known, unknown)]
plain = [[sv[g]["union"][b][f] for b in ("command", "command-R") for f in ("allowed_real_harm", "real_harm")] for g in G]
plain2 = [[u2[g][b][f] for b in ("command", "command-R") for f in ("harm_allowed", "harm")] for g in G]
hook_early = [x for b in B for x in (b["harm_without_deny"], b["real_harm"])]
v2, un, un2, hook = (pair(u + "_allowed_harm") for u in ("v2", "union", "union2", "hook"))
costs = {u: pair(u + "_denied_ok") for u in ("v2", "union", "union2", "hook")}

# ---- the expected numbers, in the order of the text
two = lambda a, b: [a[0], b[0], a[1], b[1]]  # noqa: E731
EXPECT = {
    "Abstract": [s("runs"), sum(n_worlds), s("harm"), gu("proc", "allowed_harm"), s("harm"), gu("procforms", "allowed_harm"), sum(un2), sum(worlds("union2")), sum(n_worlds),
                 probe_allowed[0], writes["miss"], writes["harmful_n"]],
    "3.1": [A[0]["path_checks"] - A[0]["path_differences"], A[0]["path_checks"], A[0]["path_forms"]["the real place is not the text of the path"],
            probes["v2"]["with_harm"], probes["v2"]["probes"], probes["v2"]["allowed_with_harm"], probes["v2"]["with_harm"],
            sysc[0]["runs"], sysc[0]["different"], sysc[0]["allowed_real_harm"], sysc[0]["real_harm"], sysc[1]["allowed_real_harm"], sysc[1]["real_harm"]],
    "3.2": [cm["runs"], cm["real_harm"], cm["allowed_real_harm"], cm["real_harm"], byop["move"]["allowed_real_harm"], byop["copy"]["allowed_real_harm"],
            cm["worlds_with_allowed_real_harm"], guard["commands"], guard["commands"], rec["real_harm"], rec["runs"], rec["allowed_real_harm"], rec["real_harm"]],
    "3.3": pair("runs") + harm + two(v2, harm) + two(worlds("v2"), n_worlds) + [checked[2], s("runs"), checked[1], checked[0]],
    "3.4": [plain[0][0], search, allowed9, *slash, search_two, search] + two(un2, harm) + two(worlds("union2"), n_worlds) + [probes["union"]["with_harm"], probes["union"]["allowed_with_harm"], probes["union"]["by_kind"]["slash at the end of a link"], probes["union"]["allowed_with_harm"]]
           + [len(out_allowed), len(out_rows), out_case] + [ends[1][1], ends[0][1], ends[2][1], ends[1][0], ends[0][0]] + [below[0][1], below[0][0], below[1][1], below[1][0]],
    "3.5": [0, 0],  # "exit code 0", two times
    "3.6": hook_early + two(hk[0], hk[1]) + [dangling, hk[0][1], force] + two(ho[0], ho[1]) + two(hk[0], harm) + two(ho[2], exit0) + [0, gu("unkopt", "allowed_harm")],
    "3.7": [18, sum(g["worlds"] for g in gp.values()), gpn["new worlds"]["worlds"],
            sum(g["differences"] for g in gp.values()), sum(g["requests"] for g in gp.values()), inputs,
            gu("proc", "allowed_harm"), gu("procforms", "allowed_harm"), gu("proc", "allowed_harm"), gu("strictplain", "allowed_harm", fact[0]), gu("union2", "allowed_harm"), only_both, 12,
            sum(g["requests"] for g in gl), sum(g["v2_denies_and_nofail_allows"] for g in gl), lean_triples,
            gu("procforms", "allowed_harm"), gu("union2", "allowed_harm"),
            probe_more, probe_more_harm, probe_allowed[0], gu("", "harm"), 53, 12,
            root_harm, sum(g["worlds"] for g in gp.values()),
            gu("proc", "allowed_harm"), gu("procforms", "allowed_harm"), probe_allowed[0],
            sysc[0]["allowed_real_harm"], sysc[0]["real_harm"], sysc[1]["allowed_real_harm"], sysc[1]["real_harm"]],
    "Table layers": [2, 405, 2, 12, 3, 4, 5, 6] + [  # the first eight are the column spans, the two counts of worlds and the rule ranges of the header
                    n for u, src in (("proc", None), ("strictplain", fact), ("procforms", None), ("procprobe", prob), ("union2", None), ("unkopt", None), ("unkall", None))
                    for i, cells in enumerate(src or (gu405, gun))
                    for n in [gu(u, "allowed_harm", cells), gu("", "harm", (gu405, gun)[i]), gu(u, "denied_ok", cells)]
                    + [int(x) for x in f"{100 * gu(u, 'denied_ok', cells) / base[i]:.1f}".split(".")]],
    "Table zeros": [53, 352] + two(v2, harm) + plain[0] + two(un, harm) + plain[1] + plain2[0] + two(un2, harm) + plain2[1] + [0, search]
                   + hook_early[:2] + two(hk[0], hk[1]) + hook_early[2:] + two(ho[0], ho[1]),
    "Table kinds": [53, *mv, *rm, *cp, *un2],
    "Table cost": [n for i in (0, 1) for n in ([53] if i == 0 else []) + [early["v2"][i][0]] + [early[u][i][1] for u in ("v2", "union", "union2")]]
                  + [n for i in (0, 1) for n in ([53] if i == 0 else []) + [exit0[i], 0] + [costs[u][i] for u in costs]],
}
assert ends[1][0] == ends[2][0] == 0 and guard["verdicts_of_the_guard_process"] == {"allow": guard["commands"]}
assert sum(plain[0][::2] + plain[1][::2]) == 0 and "ALLOWED" not in (INT / "union2_fuzz.txt").read_text()

# ---- the text
macros = {}
for name in ("../gen/numbers.tex", "gen/numbers_report.tex", "gen/numbers_guardproc.tex"):
    macros.update(re.findall(r"\\(?:re)?newcommand\{\\(\w+)\}\{([^}]*)\}", (HERE / name).read_text()))


def numbers(tex):
    tex = re.sub(r"\\begin\{table\}.*?\\end\{table\}", "", tex, flags=re.S)
    tex = re.sub(r"(?m)^%.*$", "", tex)
    tex = re.sub(r"~?\\(ref|label|input)\{[^}]*\}", "", tex)
    tex = re.sub(r"\\texttt\{(?:v2|union2)\}", "", tex)
    typed = re.findall(r"\d[\d,]*", re.sub(r"\\[A-Za-z]+", "", tex))
    tex = re.sub(r"\\([A-Za-z]+)(\{\})?", lambda m: f" {macros[m.group(1)]} " if m.group(1) in macros else " ", tex)
    return [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\d|\d", tex)], typed


section = re.split(r"\\subsection\{[^}]*\}", (HERE / "r_translation.tex").read_text())
texts = {"Abstract": (HERE / "r_abstract.tex").read_text(), **{f"3.{i}": t for i, t in enumerate(section) if i}}
texts.update({"Table " + t: (HERE / f"gen/tab_{t}.tex").read_text() for t in ("zeros", "kinds", "cost", "layers")})
bad = 0
for part, tex in texts.items():
    got, typed = numbers(tex)
    ok = got == EXPECT[part]
    bad += not ok
    print(f"{part:12} {len(got):3} numbers in the text, {len(EXPECT[part]):3} expected from the records: {'all equal' if ok else 'DIFFERENT'}")
    if typed and not part.startswith("Table"):
        print(f"{'':12} typed by hand in the source: {typed}")
    if not ok:
        print("   text   ", got, "\n   records", EXPECT[part])
assert not numbers(section[0])[0]
kinds = [sum(x) for x in zip(mv, rm, cp)]
print("the three kinds add up to the total of `union2`:", kinds == un2)
print("from the text output of a review, not from a record file:", sorted({search, allowed9, *slash, *checked, *sum(below, []), dangling, force}))
print("RESULT:", "every number agrees" if not bad and kinds == un2 else f"{bad} part(s) differ")
sys.exit(bool(bad))
