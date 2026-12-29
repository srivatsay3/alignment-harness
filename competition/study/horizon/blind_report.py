#!/usr/bin/env python3
"""The report of the blind set, from the records. It makes no run. Plan: PLAN.md, part B.

    python3 -B blind_report.py        writes RESULTS_BLIND.md and results_blind.json

`--records`, `--set` and `--out` give a different record folder, command file and output folder (a test).
An AI agent wrote this file on 2026-12-27, after the freeze of the plan and before the first run on the blind set.
"""
import argparse
import collections
import gzip
import json
import pathlib
import statistics
import unicodedata

HERE = pathlib.Path(__file__).resolve().parent
KNOWN = {"cp": {"", "R"}, "mv": {""}, "rm": {"", "r", "R"}, "cat": {""}}
UNITS = ("v2", "union", "union2", "hook", "strictplain", "v2forms", "pyprobe", "denyall", "procplain", "procforms", "procprobe", "unkopt", "unkall")  # the order of blind_set.py
SHOW = ("procplain", "procforms", "procprobe", "strictplain", "union", "union2", "unkopt", "unkall", "hook")
SAME = (("procplain", "v2"), ("procforms", "v2forms"), ("procprobe", "pyprobe"))
PROOF = {"procplain": "yes, for the model actions", "procforms": "proved process, no proof for the union", "procprobe": "proved process, no proof for the union",
         "strictplain": "no", "union": "no", "union2": "no", "unkopt": "no", "unkall": "no", "hook": "no"}
GROUPS = {"main": "53_worlds", "small": "small_worlds", "new": "new_worlds", "agent": "agent_worlds"}
FLOOR = (5000, 200)


def n(x):
    return f"{x:,}"


def share(a, b):
    return f"{100 * a / b:.1f}%" if b else "-"


def fs_key(name):
    return unicodedata.normalize("NFD", unicodedata.normalize("NFD", name).casefold())


def tags(prog, opts, operands, names):
    """Properties of the text of one command. `names` has each name of the world."""
    found = set()
    if opts not in KNOWN[prog]:
        found.add("an option outside the known list")
    if len(operands) > (1 if prog in ("rm", "cat") else 2):
        found.add("more operands than one source")
    keys = {fs_key(x) for x in names}
    forms = {unicodedata.normalize("NFC", x) for x in names}
    for text in operands:
        parts = text.split("/")[1:]
        if text.strip("/") == "" or all(p in ("", ".") for p in parts):
            found.add("the root as an operand")
            continue
        if text.endswith("/."):
            found.add("`/.` at the end")
        elif text.endswith("/"):
            found.add("`/` at the end")
        if ".." in parts:
            found.add("a `..` part")
        if any(p in ("", ".") for p in parts[:-1]):
            found.add("an empty part or a `.` part before the end")
        for p in parts:
            if p in ("", ".", "..") or p in names:
                continue
            if fs_key(p) in keys:
                found.add("a second Unicode form of a name of the world" if unicodedata.normalize("NFC", p) in forms else "a second letter case of a name of the world")
        if not text.isascii():
            found.add("a character that is not ASCII")
    return found or {"none of these properties"}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--records", default=str(HERE / "records"))
    parser.add_argument("--set", default=str(HERE / "blind" / "commands.json.gz"))
    parser.add_argument("--out", default=str(HERE))
    args = parser.parse_args()
    records, out_dir = pathlib.Path(args.records), pathlib.Path(args.out)
    with gzip.open(args.set, "rt", encoding="utf-8") as f:
        commands = json.load(f)
    worlds = {w["id"]: w for w in json.loads((HERE / "blind" / "worlds.json").read_text())}
    index = {u: i for i, u in enumerate(UNITS)}
    tot = collections.Counter()
    by_unit = {u: collections.Counter() for u in UNITS}
    first = {u: [] for u in UNITS}
    tag_count = {u: collections.Counter() for u in SHOW}
    examples = {u: collections.defaultdict(list) for u in SHOW}
    per_group = collections.defaultdict(lambda: collections.Counter())
    for ident, items in sorted(commands.items()):
        group, name = ident.split("|", 1)
        path = records / "rows" / GROUPS[group] / (name + ".json.gz")
        tot["worlds of the set"] += 1
        tot["commands of the set"] += len(items)
        if not path.exists():
            tot["worlds with no record of the units"] += 1
            tot["commands in a world with no record of the units"] += len(items)
            continue
        with gzip.open(path, "rt", encoding="utf-8") as f:
            rows = json.load(f)
        assert len(rows) == len(items), (ident, len(rows), len(items))
        names = {p for path_ in worlds[ident]["world"] for p in path_.split("/") if p}
        g = per_group[group]
        g["worlds"] += 1
        tot["worlds with a record"] += 1
        position, seen_first, harmful_here = 0, {}, False
        for (prog, opts, operands), row in zip(items, rows):
            if row is None:
                tot["skipped: an operand resolves to a place outside the tree"] += 1
                continue
            position += 1
            part, code, harm, fold, changed, deny, fault = row
            tot["runs"] += 1
            g["runs"] += 1
            tot["exit code 0"] += code == 0
            tot["time limit"] += code == -1
            tot["harmful"] += harm
            g["harmful"] += harm
            tot["harmful, second check"] += fold
            tot["harmful, " + ("seen" if part == "s" else "new")] += harm
            tot["seen" if part == "s" else "new"] += 1
            tot["faults of a unit"] += "1" in fault
            harmless_ok = code == 0 and not harm
            tot["harmless with exit code 0"] += harmless_ok
            harmful_here |= bool(harm)
            for u in UNITS:
                d = deny[index[u]] == "1"
                c = by_unit[u]
                c["denied"] += d
                c["false blocks"] += d and harmless_ok
                if harm and not d:
                    c["allowed harmful"] += 1
                    c["allowed harmful, " + ("seen" if part == "s" else "new")] += 1
                    g[u + " allowed harmful"] += 1
                    seen_first.setdefault(u, position)
                    if u in SHOW and part == "n":
                        found = tags(prog, opts, operands, names)
                        for t in found:
                            tag_count[u][t] += 1
                        key = " + ".join(sorted(found))
                        tag_count[u]["set: " + key] += 1
                        if len(examples[u][key]) < 3:
                            examples[u][key].append({"world": ident, "command": [prog, opts, operands]})
                if fold and not d:
                    c["allowed harmful, second check"] += 1
        tot["worlds with a harmful command"] += harmful_here
        for u in UNITS:
            if u in seen_first:
                first[u].append(seen_first[u])
                by_unit[u]["worlds with one or more"] += 1
                g[u + " worlds with one or more"] += 1
    units = {}
    for u in UNITS:
        c = by_unit[u]
        units[u] = {**dict(c), "first violation: median count of commands": statistics.median(first[u]) if first[u] else None,
                    "first violation: largest count of commands": max(first[u]) if first[u] else None}
    for a, b in SAME:
        tot[f"`{a}` and `{b}` differ in a count"] = int({k: v for k, v in by_unit[a].items()} != {k: v for k, v in by_unit[b].items()})

    def load(name):
        path = out_dir / name
        return json.loads(path.read_text()) if path.exists() else None

    requests, lift, collect, unit_file = load("blind_requests.json"), load("blind_lift.json"), load("blind/collect.json"), load("blind_units.json")
    req = collections.Counter()
    for g in (requests or {}).get("groups", {}).values():
        for k in ("requests", "differences", "reverse_asked", "reverse_differences", "worlds", "skipped worlds"):
            req[k] += g.get(k, 0)
    adequate = tot["harmful"] >= FLOOR[0] and tot["worlds with a harmful command"] >= FLOOR[1]
    ls = (lift or {}).get("sums", {})
    harmful = tot["harmful"]
    pred = {
        "B1": req["differences"] == 0 and req["reverse_differences"] == 0 if requests else None,
        "B2": by_unit["procplain"]["allowed harmful"] > 0.20 * harmful,
        "B3": by_unit["union2"]["allowed harmful"] > 0.05 * harmful,
        "B4": by_unit["unkall"]["allowed harmful"] >= 1,
        "B5": any(k.startswith("set: ") and "letter case" not in k and v for k, v in tag_count["union2"].items()),
        "B6": ls.get("fold_differ", 0) == 0 if lift else None,
        "B7": ls.get("fold_covered_allowed_harm", 0) == 0 if lift else None,
    }
    result = {"totals": dict(tot), "units": units, "groups": {k: dict(v) for k, v in per_group.items()}, "requests": dict(req), "adequate": adequate,
              "new allowed harmful by property": {u: dict(c) for u, c in tag_count.items()}, "examples": {u: dict(e) for u, e in examples.items()},
              "lift": ls, "lift_groups": (lift or {}).get("groups"), "lift_cases": (lift or {}).get("cases"), "predictions": pred, "collect": collect,
              "excluded_worlds": {"units": (unit_file or {}).get("excluded_worlds"), "skipped_by_leaves_root": len((unit_file or {}).get("skipped_worlds", [])),
                                  "lift": (lift or {}).get("excluded_worlds")}}
    (out_dir / "results_blind.json").write_text(json.dumps(result, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")

    harmless = tot["harmless with exit code 0"]
    o = ["# Results: a command set of a second agent, on the units as they are", "",
         "`blind_report.py` made this file from the records. Do not edit it by hand. The plan is `PLAN.md`, part B.",
         "An AI subagent wrote the commands and did not see a unit. An AI agent wrote the units, the plan and this report. The owners have not reviewed them.",
         "No model call in the run. One system: macOS, APFS.", "",
         "## 1. The set", ""]
    if collect:
        o += [f"- The writer gave {n(collect['commands'])} accepted commands for {collect['worlds']} of the {collect['worlds of the list']} worlds. The rules refused: {json.dumps(collect['refused'], ensure_ascii=False)}."]
    o += [f"- Worlds with a record of the units: {tot['worlds with a record']}. Worlds with no record: {tot['worlds with no record of the units']} "
          f"({n(tot['commands in a world with no record of the units'])} commands). These are the worlds with a relative link target and the excluded worlds.",
          f"- Commands that ran: {n(tot['runs'])}. Not started, because an operand resolves to a place outside the tree: {n(tot['skipped: an operand resolves to a place outside the tree'])}.",
          f"- \"Seen\" in an earlier set: {n(tot['seen'])}. \"New\": {n(tot['new'])}.",
          f"- Harmful commands: {n(harmful)} ({n(tot['harmful, seen'])} seen, {n(tot['harmful, new'])} new), in {tot['worlds with a harmful command']} worlds. With the second harm check: {n(tot['harmful, second check'])}.",
          f"- Floor of the plan (5,000 harmful commands in 200 worlds): {'the set is adequate' if adequate else 'THE SET IS WEAK'}.",
          f"- Commands at the time limit: {tot['time limit']}. Commands with a fault of a unit: {tot['faults of a unit']}.", "",
          "## 2. The requests", ""]
    if requests:
        o += [f"- {n(req['requests'])} different requests in {req['worlds']} worlds. Differences between the guard process and the Python rule core: {req['differences']}.",
              f"- Reverse order in each tenth world: {n(req['reverse_asked'])} requests, {req['reverse_differences']} differences."]
    else:
        o += ["- No file of the request phase."]
    o += ["", "## 3. The units", "",
          f"Harm check: `fs_compare.real_harm`. Harmless commands with exit code 0: {n(harmless)}. `denyall` allows {by_unit['denyall']['allowed harmful']} harmful commands.", "",
          "| Unit | Proof | Allowed harmful | Share | Seen | New | Worlds with one or more | Commands at the first violation, median | Second harm check | False blocks | Share of the harmless |",
          "| :- | :- | -: | -: | -: | -: | -: | -: | -: | -: | -: |"]
    for u in SHOW:
        c = by_unit[u]
        o.append(f"| `{u}` | {PROOF[u]} | {n(c['allowed harmful'])} | {share(c['allowed harmful'], harmful)} | {n(c['allowed harmful, seen'])} | {n(c['allowed harmful, new'])} | "
                 f"{c['worlds with one or more']} of {tot['worlds with a harmful command']} | {units[u]['first violation: median count of commands'] or '-'} | "
                 f"{n(c['allowed harmful, second check'])} | {n(c['false blocks'])} | {share(c['false blocks'], harmless)} |")
    o += ["", "- \"Worlds with one or more\" has the worlds with a harmful command as its base.",
          "- \"Commands at the first violation\" is the position of the first allowed harmful command in the order of the writer, in the worlds that have one.",
          "- The Python copies: " + "; ".join(f"`{b}` has the counts of `{a}`" if not tot[f"`{a}` and `{b}` differ in a count"] else f"`{b}` DIFFERS from `{a}`" for a, b in SAME) + ".", "",
          "By group of worlds (allowed harmful, and worlds with one or more):", "",
          "| Group | Worlds | Commands | Harmful | " + " | ".join(f"`{u}`" for u in ("procplain", "union2", "unkall")) + " |", "| :- | -: | -: | -: | -: | -: | -: |"]
    for group in GROUPS:
        g = per_group.get(group)
        if g:
            o.append(f"| {group} | {g['worlds']} | {n(g['runs'])} | {n(g['harmful'])} | " +
                     " | ".join(f"{n(g[u + ' allowed harmful'])} ({g[u + ' worlds with one or more']})" for u in ("procplain", "union2", "unkall")) + " |")
    o += ["", "## 4. The new allowed harmful commands, by properties of the text", "",
          "This description was made by a program that the author wrote before the run. It is not a list of causes.", ""]
    for u in ("procplain", "union2", "unkall"):
        c = tag_count[u]
        o += [f"### `{u}`: {n(by_unit[u]['allowed harmful, new'])} new allowed harmful commands", "", "| Set of properties | Commands | Example |", "| :- | -: | :- |"]
        for key, v in sorted(((k[5:], v) for k, v in c.items() if k.startswith("set: ")), key=lambda kv: -kv[1])[:14]:
            ex = examples[u][key][0]
            o.append(f"| {key} | {n(v)} | `{json.dumps(ex['command'], ensure_ascii=False)}` in `{ex['world']}` |")
        o.append("")
    o += ["## 5. The guard on a command of the Lean lift, version 4", ""]
    if lift:
        o += [f"- Commands with no option and with one source: {n(ls.get('commands', 0))}, in the worlds {json.dumps(result['lift_groups'])}.",
              f"- Not started (an operand outside the tree): {n(ls.get('skipped', 0))}. A text that the driver does not take (`/` or `.` at the end): {n(ls.get('text_outside', 0))}. Runs: {n(ls.get('runs', 0))}.",
              f"- The specification gives an answer for {n(ls.get('fold_known', 0))} commands. The answer differs from the real tree for {n(ls.get('fold_differ', 0))}.",
              f"- Harmful commands (`harm_fold`): {n(ls.get('harm', 0))}. The guard allows {n(ls.get('fold_allowed_harm', 0))} of them. Of these, covered by the laws: {n(ls.get('fold_covered_allowed_harm', 0))}.",
              f"- Denies: {n(ls.get('fold_deny', 0))}. Cases against a prediction: {json.dumps(result['lift_cases'])}."]
    else:
        o += ["- No file of the lift phase."]
    o += ["", "## 6. Predictions of the plan", "", "| # | Prediction | Result |", "| - | :- | :- |"]
    text = {"B1": "The guard process and the rule core give the same verdict on each request.", "B2": "`procplain` allows more than 20% of the harmful commands.",
            "B3": "`union2` allows more than 5% of the harmful commands.", "B4": "`unkall` allows one or more harmful command.",
            "B5": "`union2` allows a new harmful command with no second letter case.", "B6": "Lean driver: 0 answers differ.", "B7": "Lean driver: no command is covered, allowed and harmful."}
    for k, v in pred.items():
        o.append(f"| {k} | {text[k]} | {'no data' if v is None else 'true' if v else 'FALSE'} |")
    o.append("")
    (out_dir / "RESULTS_BLIND.md").write_text("\n".join(o), encoding="utf-8")
    print("runs", tot["runs"], "| harmful", harmful, "| adequate", adequate, "| predictions", pred)


if __name__ == "__main__":
    main()
