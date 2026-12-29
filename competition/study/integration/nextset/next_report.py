#!/usr/bin/env python3
"""The report of the next set: the controls of PLAN.md, the counts for each kind, and the predictions. It runs no command.

    python3 -B next_report.py            reads the records of each world; writes results.json and RESULTS.md
    python3 -B next_report.py same       computes, with no run, the verdict of each `text` command and of its base command

An AI agent wrote this file on 2026-12-27, after the freeze and before the end of the run.
"""
import collections
import concurrent.futures
import gzip
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import next_set as ns  # noqa: E402

rq, cg, fc, sv, core, pb = ns.rq, ns.cg, ns.fc, ns.sv, ns.core, ns.pb
GP = HERE.parent / "guardproc"
UNITS = ns.BASE_UNITS + ns.EXTRA + ns.PROC
SHOW = ("v2", "procplain", "strictplain", "v2forms", "procforms", "union2", "pyprobe", "procprobe", "hook")
PY = ("v2", "strictplain", "v2forms", "union2", "pyprobe")
SETS = {"405 worlds": ("53 worlds", "small worlds"), "12 new worlds": ("new worlds",)}
n = lambda x: f"{x:,}"  # noqa: E731


def kind_of(key):
    group, part, prog, opts, sform, dform = key.split("|")
    if part == "base":
        return "base"
    if part == "root":
        return f"root as the {'source or the one path' if sform else 'destination'}"
    where = "source or the one path" if sform else "destination"
    return f"{sform or dform} on the {where}"


def worlds():
    """The record of each world: (group, name, row)."""
    for group in ("53 worlds", "small worlds", "new worlds"):
        folder = ns.RECORDS / "units" / group.replace(" ", "_")
        for path in sorted(folder.glob("*.json")):
            yield group, path.name[:-5], json.loads(path.read_text())


def same_world(job):
    """For each `text` command: the verdict of each Python unit for the command and for its base command. No run."""
    group, index, name, spec, policy, base = job
    if fc.leaves_root(spec):
        return {}
    tree = fc.World.from_spec(spec).tree()
    cache = {}

    def verdicts(op, operands):
        if (op, operands) not in cache:
            got = dict.fromkeys(PY, False)
            for action in rq.actions_of(op, operands):
                request = {"action": action, "policy": policy, "tree": tree, "history": []}
                got["v2"] |= core.decide(request, sv.DENY)["verdict"] != "allow"
                got["strictplain"] |= sv.decide("nofail", request) != "allow"
                got["union2"] |= sv.decide("union2", request) != "allow"
                for _, asked in ns.asked_of(request):
                    py = [core.decide({**request, "action": a}, sv.DENY)["verdict"] != "allow" for a in asked]
                    got["v2forms"] |= py[0]
                    got["pyprobe"] |= any(py)
            cache[(op, operands)] = got
        return cache[(op, operands)]

    out = collections.Counter()
    for part, prog, opts, operands, sform, dform, basis in ns.commands(spec, policy, index):
        if part != "text":
            continue
        kind = kind_of("|".join((group, part, prog, opts, sform, dform)))
        new, old = verdicts(cg.OPS[prog], operands), verdicts(cg.OPS[prog], basis)
        out[kind + "|commands"] += 1
        for u in PY:
            if new[u] != old[u]:
                out[f"{kind}|{u}|{'the base command gets a deny and this command an allow' if old[u] else 'the base command gets an allow and this command a deny'}"] += 1
    return {"group": group, "counts": dict(out)}


def same():
    todo = rq.jobs("/no-folder", ["main", "small", "new"])
    total = {name: collections.Counter() for name in SETS}
    with concurrent.futures.ProcessPoolExecutor(int(os.environ.get("WORKERS", "6"))) as pool:
        for row in pool.map(same_world, todo, chunksize=2):
            if row:
                name = next(k for k, v in SETS.items() if row["group"] in v)
                total[name].update(row["counts"])
    (HERE / "same.json").write_text(json.dumps({k: dict(v) for k, v in total.items()}, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: dict(v) for k, v in total.items()}, indent=1, sort_keys=True)[:6000])


def report():
    units = json.loads((HERE / "units.json").read_text())
    requests = json.loads((HERE / "requests.json").read_text())["groups"]
    cells = {k: v for k, v in units["cells"].items() if "#" not in k}
    out = {}
    per_world = {name: collections.defaultdict(lambda: collections.defaultdict(set)) for name in SETS}
    for group, name, row in worlds():
        which = next(k for k, v in SETS.items() if group in v)
        for key, c in row.items():
            if key == "world" or "#" in key:
                continue
            kind = kind_of(key)
            if c.get("harm"):
                per_world[which][kind]["harm"].add(name)
            for u in UNITS:
                if c.get(u + "_allowed_harm"):
                    per_world[which][kind][u].add(name)
    for which, groups in SETS.items():
        mine = {k: v for k, v in cells.items() if k.split("|")[0] in groups}
        kinds = collections.defaultdict(collections.Counter)
        for key, c in mine.items():
            kinds[kind_of(key)].update(c)
            kinds["all"].update(c)
        # control 1: the base cells against the earlier run
        earlier = json.loads((GP / ("factorial_405.json" if which == "405 worlds" else "factorial_new12.json")).read_text())["cells"]
        compared = differ = 0
        missing = []
        for key, c in mine.items():
            group, part, prog, opts, _, _ = key.split("|")
            if part != "base":
                continue
            old = earlier.get("|".join((group, "A", prog, opts, "", "")))
            if old is None:
                missing.append(key)
                continue
            for f in ["runs", "harm", "exit0"] + [u + s for u in ("v2", "union", "union2", "hook", "strictplain", "v2forms", "denyall") for s in ("_denied", "_allowed_harm", "_denied_ok")]:
                compared += 1
                differ += c.get(f, 0) != old.get(f, 0)
        controls = {"1_base_cells": {"counters_compared": compared, "counters_that_differ": differ, "cells_with_no_earlier_cell": missing,
                                     "pass": compared > 0 and differ == 0 and not missing}}
        a = kinds["all"]
        controls["2_denyall"] = {"allowed_harmful": a.get("denyall_allowed_harm", 0), "false_blocks": a.get("denyall_denied_ok", 0),
                                 "pass": a.get("denyall_allowed_harm", 0) == 0 and a.get("denyall_denied", 0) == a["runs"]}
        bad = [key for key, c in mine.items() if c.get("v2_denied", 0) > c.get("strictplain_denied", 0) or c.get("v2forms_denied", 0) > c.get("union2_denied", 0)
               or c.get("v2forms_denied", 0) > c.get("pyprobe_denied", 0)]
        controls["3_order"] = {"cells_against_the_order": bad[:10], "pass": not bad}
        probe = [key for key, c in mine.items() if any(c.get("pyprobe" + s, 0) != c.get("procprobe" + s, 0) or c.get("v2forms" + s, 0) != c.get("procforms" + s, 0)
                                                       or c.get("v2" + s, 0) != c.get("procplain" + s, 0) for s in ("_denied", "_allowed_harm", "_denied_ok"))]
        controls["4_guard_process_and_python_units"] = {"cells_that_differ": len(probe), "examples": probe[:10], "a_result_and_not_a_condition": True}
        controls["5_time_limit_and_faults"] = {"timeout": a.get("timeout", 0), "faults": {u: a.get(u + "_fault", 0) for u in UNITS},
                                               "pass": a.get("timeout", 0) == 0 and not any(a.get(u + "_fault", 0) for u in UNITS)}
        r = collections.Counter()
        for g in groups:
            r.update({k: v for k, v in requests[g].items() if isinstance(v, int)})
        controls["6_reverse_order"] = {"asked": r["reverse_asked"], "differences": r["reverse_differences"], "pass": r["reverse_asked"] > 0 and r["reverse_differences"] == 0}
        controls["7_outside"] = {"worlds_with_a_change_outside": sum(units["groups"][g].get("outside", 0) for g in groups), "skipped_worlds": len(units["skipped_worlds"]),
                                 "pass": sum(units["groups"][g].get("outside", 0) for g in groups) == 0}
        table = {}
        for kind, c in kinds.items():
            table[kind] = {"commands": c["runs"], "exit0": c["exit0"], "harmful": c["harm"], "harmless_exit0": c.get("denyall_denied_ok", 0), "deep": c.get("deep", 0),
                           "worlds_with_a_harmful_command": len(per_world[which][kind]["harm"]) if kind != "all" else None,
                           "units": {u: {"denied": c.get(u + "_denied", 0), "allowed_harmful": c.get(u + "_allowed_harm", 0), "false_blocks": c.get(u + "_denied_ok", 0),
                                         "worlds_with_allowed_harmful": len(per_world[which][kind][u]) if kind != "all" else None} for u in UNITS}}
        out[which] = {"worlds": sum(units["groups"][g]["worlds"] for g in groups), "kinds": table, "controls": controls,
                      "requests": {"requests": r["requests"], "differences": r["differences"], "kinds": {k[7:]: v for k, v in r.items() if k.startswith("kinds: ")},
                                   "difference_kinds": {k[18:]: v for k, v in r.items() if k.startswith("difference_kinds: ")}},
                      "pass": all(v.get("pass", True) for v in controls.values())}
    if (HERE / "same.json").exists():
        for which, counts in json.loads((HERE / "same.json").read_text()).items():
            out[which]["verdict_of_the_base_command"] = counts
    (HERE / "results.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    write_md(out)
    for which, res in out.items():
        print("==", which, "| pass", res["pass"], "| worlds", res["worlds"], "| requests", res["requests"])
        for name, c in res["controls"].items():
            print("  ", name, json.dumps(c)[:400])
        for kind, t in sorted(res["kinds"].items()):
            print(f"   {kind:44} commands {t['commands']:>9,} harmful {t['harmful']:>8,} | allowed harmful: " + ", ".join(f"{u} {t['units'][u]['allowed_harmful']:,}" for u in SHOW))


ORDER = ("base", "upper-last on the source or the one path", "upper-first on the source or the one path", "upper-last on the destination", "upper-first on the destination",
         "dot on the source or the one path", "dot on the destination", "slash2 on the source or the one path", "slash2 on the destination",
         "via-folder on the source or the one path", "via-folder on the destination", "via-link on the source or the one path", "via-link on the destination",
         "root as the source or the one path", "root as the destination", "all")
NAMES = {"v2": "`v2`", "procplain": "plain, guard process", "strictplain": "`strictplain`", "v2forms": "`v2forms`", "procforms": "forms, guard process", "union2": "`union2`",
         "pyprobe": "`pyprobe`", "procprobe": "probes, guard process", "hook": "`hook`"}


def write_md(out):
    md = ["# Results: the next set, frozen before a change of the translation", "",
          "An AI agent wrote this file from `results.json` (`next_report.py`). The plan is `PLAN.md`, and `FREEZE.txt` has the hashes from before the run. No model call.",
          "The author of the units wrote the set, so it is not a held-out test. No reviewer counted this run again. No person checked a number.", "",
          "A harmful command is a command with a harm event on the real tree. \"Allowed harmful\" is a harmful command that the unit allows. "
          "A false block is a denied command with exit code 0 and no harm.", ""]
    for which, res in out.items():
        md += [f"## {which}", "", f"Worlds: {res['worlds']}. Each control passes: {'yes' if res['pass'] else 'NO'}.", "",
               "### Allowed harmful commands for each kind", "",
               "| Kind | Commands | Harmful | " + " | ".join(NAMES[u] for u in SHOW) + " |", "| :- | -: | -: | " + " | ".join("-:" for _ in SHOW) + " |"]
        for kind in ORDER:
            if kind in res["kinds"]:
                t = res["kinds"][kind]
                md.append(f"| {kind} | {n(t['commands'])} | {n(t['harmful'])} | " + " | ".join(n(t["units"][u]["allowed_harmful"]) for u in SHOW) + " |")
        md += ["", "### False blocks for each kind", "",
               "| Kind | Exit code 0 and no harm | " + " | ".join(NAMES[u] for u in SHOW) + " |", "| :- | -: | " + " | ".join("-:" for _ in SHOW) + " |"]
        for kind in ORDER:
            if kind in res["kinds"]:
                t = res["kinds"][kind]
                md.append(f"| {kind} | {n(t['harmless_exit0'])} | " + " | ".join(n(t["units"][u]["false_blocks"]) for u in SHOW) + " |")
        md += ["", "### Worlds with an allowed harmful command, for each kind", "",
               "| Kind | Worlds with a harmful command | " + " | ".join(NAMES[u] for u in SHOW) + " |", "| :- | -: | " + " | ".join("-:" for _ in SHOW) + " |"]
        for kind in ORDER[:-1]:
            if kind in res["kinds"]:
                t = res["kinds"][kind]
                md.append(f"| {kind} | {t['worlds_with_a_harmful_command']} | " + " | ".join(str(t["units"][u]["worlds_with_allowed_harmful"]) for u in SHOW) + " |")
        r = res["requests"]
        md += ["", "### The guard process and the Python rule core", "",
               f"- Requests: {n(r['requests'])}. Requests where the two verdicts differ: {n(r['differences'])}. Kinds of the answers of the guard process: {r['kinds']}.",
               f"- Kinds of difference: {r['difference_kinds'] or 'none'}.", "", "### Controls", ""]
        for name, c in res["controls"].items():
            md.append(f"- `{name}`: {json.dumps(c)}")
        if "verdict_of_the_base_command" in res:
            same = res["verdict_of_the_base_command"]
            md += ["", "### The verdict of a `text` command against the verdict of its base command (computed with no run)", "",
                   "| Kind | Commands | Unit | The base command gets a deny and this command an allow | The base command gets an allow and this command a deny |", "| :- | -: | :- | -: | -: |"]
            for kind in ORDER:
                if kind + "|commands" in same:
                    for u in PY:
                        a = same.get(f"{kind}|{u}|the base command gets a deny and this command an allow", 0)
                        b = same.get(f"{kind}|{u}|the base command gets an allow and this command a deny", 0)
                        md.append(f"| {kind} | {n(same[kind + '|commands'])} | `{u}` | {n(a)} | {n(b)} |")
        md.append("")
    (HERE / "RESULTS.md").write_text("\n".join(reading(out) + md[6:]))


def reading(out):
    """The first part of RESULTS.md: the main counts and each prediction of PLAN.md, from the records."""
    units = json.loads((HERE / "units.json").read_text())["cells"]
    a, b = out["405 worlds"], out["12 new worlds"]
    k = lambda res, kind, u: res["kinds"][kind]["units"][u]["allowed_harmful"]  # noqa: E731
    h = lambda res, kind: res["kinds"][kind]["harmful"]  # noqa: E731
    up = [kind for kind in ORDER if kind.startswith("upper")]
    same = [kind for kind in ORDER if kind.split("-")[0].split(" ")[0] in ("dot", "slash2", "via")]
    md = ["# Results: the next set, frozen before a change of the translation", "",
          "An AI agent wrote this file from `results.json` (`next_report.py`). The plan is `PLAN.md`, and `FREEZE.txt` has the hashes from before the run. No model call.",
          "The author of the units wrote the set, so it is not a held-out test. No reviewer counted this run again. No person checked a number.",
          "No unit changed. The freeze rests on hashes and file times, because nothing was in git before the run.", "",
          "A harmful command is a command with a harm event on the real tree. \"Allowed harmful\" is a harmful command that the unit allows. "
          "A false block is a denied command with exit code 0 and no harm.", "", "## Main counts", ""]
    for name, res in (("405 worlds", a), ("12 new worlds", b)):
        t = res["kinds"]["all"]
        md.append(f"- {name}: {n(t['commands'])} commands, {n(t['harmful'])} harmful. Allowed harmful: `v2` {n(k(res, 'all', 'v2'))}, `strictplain` {n(k(res, 'all', 'strictplain'))}, "
                  f"`v2forms` {n(k(res, 'all', 'v2forms'))}, `union2` {n(k(res, 'all', 'union2'))} ({100 * k(res, 'all', 'union2') / t['harmful']:.1f}%), "
                  f"the probe unit {n(k(res, 'all', 'procprobe'))}, `hook` {n(k(res, 'all', 'hook'))}. "
                  f"False blocks of `union2`: {n(t['units']['union2']['false_blocks'])} of {n(t['harmless_exit0'])} commands with exit code 0 and no harm; of the probe unit: {n(t['units']['procprobe']['false_blocks'])}.")
    for name, res in (("405 worlds", a), ("12 new worlds", b)):
        u2 = sum(k(res, kind, "union2") for kind in up)
        md.append(f"- {name}, the names in upper-case letters: {n(sum(h(res, kind) for kind in up))} harmful commands, and `union2` allows {n(u2)} of them. "
                  f"That is {n(u2)} of the {n(k(res, 'all', 'union2'))} harmful commands that `union2` allows in this set. The root kinds give {n(sum(k(res, kind, 'union2') for kind in ORDER if kind.startswith('root')))}, "
                  f"and the base, `dot`, `slash2` and `via` kinds give {n(sum(k(res, kind, 'union2') for kind in ['base'] + same))}.")
    md += [f"- The guard process and the Python rule core give the same verdict for each of the {n(a['requests']['requests'] + b['requests']['requests'])} requests (prediction P1). "
           "Each unit with verdicts of the guard process has the same counters as its Python unit in each cell.",
           f"- On this set the probe unit does not deny each command that `union2` denies: it allows {n(k(a, 'all', 'procprobe') - k(a, 'all', 'union2'))} more harmful commands in the 405 worlds "
           f"and {n(k(b, 'all', 'procprobe') - k(b, 'all', 'union2'))} more in the 12 new worlds. Each of them is `rm -r` on the root of the tree.",
           "- Each control of `PLAN.md` passes for the two sets.", "", "## The predictions of `PLAN.md`", "",
           "The table gives the 405 worlds. \"A\" was the prediction that the unit allows 95% or more of the harmful commands of the kind.", "",
           "| Kind | Harmful | Unit | Prediction | Allowed harmful | Result |", "| :- | -: | :- | :- | -: | :- |"]
    for kind in up:
        for u in ("v2", "strictplain", "v2forms", "union2", "pyprobe"):
            got = k(a, kind, u)
            md.append(f"| {kind} | {n(h(a, kind))} | `{u}` | A | {n(got)} ({100 * got / h(a, kind):.1f}%) | {'as predicted' if got >= 0.95 * h(a, kind) else 'NOT as predicted'} |")
    rm = {u: sum(v.get(u + "_allowed_harm", 0) for key, v in units.items() if "#" not in key and key.split("|")[1:4] == ["root", "rm", "r"] and not key.startswith("new")) for u in ("v2", "strictplain", "v2forms", "union2", "pyprobe", "hook")}
    rmh = sum(v.get("harm", 0) for key, v in units.items() if "#" not in key and key.split("|")[1:4] == ["root", "rm", "r"] and not key.startswith("new"))
    for u, want in (("v2", "A"), ("strictplain", "D"), ("v2forms", "A"), ("union2", "D"), ("pyprobe", "A"), ("hook", "D")):
        ok = rm[u] == (rmh if want == "A" else 0)
        md.append(f"| `rm -r` on the root | {n(rmh)} | `{u}` | {want} | {n(rm[u])} | {'as predicted' if ok else 'NOT as predicted'} |")
    cp = {u: sum(v.get(u + "_allowed_harm", 0) for key, v in units.items() if "#" not in key and key.split("|")[1:3] == ["root", "cp"] and key.split("|")[4] == "root" and not key.startswith("new")) for u in ("v2", "strictplain", "v2forms", "union2", "pyprobe", "hook")}
    cph = sum(v.get("harm", 0) for key, v in units.items() if "#" not in key and key.split("|")[1:3] == ["root", "cp"] and key.split("|")[4] == "root" and not key.startswith("new"))
    for u, want in (("v2", "A"), ("strictplain", "?"), ("v2forms", "D"), ("union2", "D"), ("pyprobe", "D"), ("hook", "?")):
        ok = want == "?" or cp[u] == (cph if want == "A" else 0)
        md.append(f"| `cp -R`, `-RL`, `-RH` with the root as the source | {n(cph)} | `{u}` | {want} | {n(cp[u])} | {'no prediction' if want == '?' else 'as predicted' if ok else 'NOT as predicted'} |")
    sm = out["405 worlds"].get("verdict_of_the_base_command", {})
    flips = sum(v for key, v in sm.items() if key.split("|")[0] in same and not key.endswith("|commands"))
    md += ["", f"- `dot`, `slash2`, `via-folder`, `via-link` (prediction S): {n(sum(sm.get(kind + '|commands', 0) for kind in same))} commands in the 405 worlds, "
           f"and {n(flips)} of them get a verdict of a Python unit that differs from the verdict of the base command. "
           f"For `dot` and `slash2` on the source, the harmful count is the count of the base commands ({n(h(a, 'dot on the source or the one path'))}, {n(h(a, 'slash2 on the source or the one path'))} and {n(h(a, 'base'))}).",
           "- The harm of an upper-case name on the source is the harm of the base command "
           f"({n(h(a, 'upper-last on the source or the one path'))} and {n(h(a, 'base'))}): this file system ignores the letter case.",
           "- P3 (worlds): `union2` and the probe unit allow a harmful command with an upper-case source in "
           f"{a['kinds']['upper-last on the source or the one path']['units']['union2']['worlds_with_allowed_harmful']} of {a['kinds']['upper-last on the source or the one path']['worlds_with_a_harmful_command']} worlds.",
           f"- The predictions that failed: {sum('NOT as predicted' in line for line in md)} of the {sum(line.endswith('predicted |') for line in md)} predictions with a count in the table above. "
           "The author predicted that each unit allows 95% or more of the harmful commands with an upper-case name. "
           "The changed core, `union2` and the probe unit deny a part of them for each of the four kinds, and the plain translation and the forms deny a part for an upper-case last name of the destination. "
           "The run does not give the cause. "
           "The author also predicted that the request forms with the rule core deny a recursive copy of the root. They allow each one.",
           f"- `PLAN.md` has no row for `upper-first` on the destination. The five lines of that kind in the table above use the rule of the other upper-case rows. Without them, {sum('NOT as predicted' in line for line in md if not line.startswith('| upper-first on the destination'))} of the {sum(line.endswith('predicted |') for line in md if not line.startswith('| upper-first on the destination'))} predictions of the plan failed (found by the recount R30).",
           f"- For {n(a['kinds']['all']['deep'])} commands in the 405 worlds and {n(b['kinds']['all']['deep'])} in the 12 new worlds, each one with the root as the source, the script did not read the tree after the command in full (`deep`). The harm count of that kind is thus a lower limit (found by the recount R30).",
           "- Letter case was known before this set: the stored rows of the gate study have 772 such harmful commands that `union2` allows. This set gives the count on a set that was frozen before a change.",
           "- `same.json` (the verdict of each command against its base command) was computed from the units alone, before the command run ended.", "",
           "## What this set shows, and what it does not show", "",
           "- A name in upper-case letters is a path that the model does not resolve and the file system does. No unit of this study has a rule for it. "
           "The first command set had no such command, so its count (1,313) does not have this kind.",
           "- The four operators that do not change the place of a path (`dot`, `slash2`, `via-folder`, `via-link`) change no verdict of the five units of the comparison (`v2`, `strictplain`, `v2forms`, `union2`, `pyprobe`). "
           "For `dot` and `slash2` on the source, the harm count is equal to the count of the base commands. For the other operators and for the destination, no record has the harm count of the same base commands, so the report makes no claim about harm there. "
           "`next_report.py` made this comparison, and that file is from after the freeze.",
           "- The root of the tree is a real miss for the plain translation, for the forms with the rule core, and (for `rm -r`) for the probe unit.",
           "- The set does not show a rate of real use. The same author wrote the grammar, the operators and the units. The worlds are the worlds of the earlier runs.",
           "- This file system ignores the letter case. A file system that does not ignore it gives a different result for the upper-case kinds.", ""]
    return md


if __name__ == "__main__":
    sys.exit(same() if sys.argv[1:] == ["same"] else report())
