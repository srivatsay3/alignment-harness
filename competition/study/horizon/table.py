#!/usr/bin/env python3
"""One table of the earlier runs for project 16: each unit on each command set. It makes no run. Plan: PLAN.md, part A.

    python3 -B table.py        writes TABLE.md and table.json

Each number comes from a result file or a record of an earlier run. A number that only a report text has is read from that
text with a pattern, and the program stops if the text does not have it.
An AI agent wrote this file on 2026-12-27. The owners have not reviewed it.
"""
import collections
import glob
import gzip
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
STUDY = HERE.parent
INT, LIFT = STUDY / "integration", STUDY / "lift"

PROOF = {
    "proc": "yes, for the model actions", "procplain": "yes, for the model actions",
    "procforms": "the verdicts are of the proved process; no proof for the union", "procprobe": "the verdicts are of the proved process; no proof for the union",
    "v2": "Python copy of the rules", "v2forms": "Python copy of the rules", "pyprobe": "Python copy of the rules",
    "strictplain": "no (changed core)", "union": "no (changed core)", "union2": "no (changed core)",
    "hook": "no", "unkopt": "no", "unkall": "no", "naive": "no (trial run)", "trial": "no (trial run, an oracle by construction)",
}
ORDER = ["proc", "procplain", "v2", "procforms", "v2forms", "procprobe", "pyprobe", "strictplain", "union", "union2", "unkopt", "unkall", "hook", "naive", "trial"]


def n(x):
    return f"{x:,}"


def share(a, b):
    return f"{100 * a / b:.1f}%" if b else "-"


def unit_rows(path, label, split):
    """Rows for one file of unit cells. `split` maps the group of a cell to the name of the set."""
    data = json.loads(path.read_text())
    sums, worlds = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for key, cell in data["cells"].items():
        if "#" not in key and key.split("|")[0] in split:  # a cell with a different first part has times, and no count of commands
            sums[split[key.split("|")[0]]].update(cell)
    for group, c in data["groups"].items():
        worlds[split[group]].update(c)
    rows = []
    for name in dict.fromkeys(split.values()):
        c, w = sums[name], worlds[name]
        units = [u for u in ORDER if u + "_denied" in c]
        assert {k[:-len("_denied")] for k in c if k.endswith("_denied")} - {"denyall"} == set(units), sorted(c)
        for u in units:
            rows.append({"set": f"{label}, {name}", "unit": u, "proof": PROOF[u], "commands": c["runs"], "harmful": c["harm"],
                         "allowed_harmful": c[u + "_allowed_harm"], "worlds_with": w.get("worlds_with_allowed_harm_" + u, 0), "worlds": w["worlds"],
                         "false_blocks": c[u + "_denied_ok"], "harmless_exit0": c.get("denyall_denied_ok")})
    return rows


def lift_rows():
    data = json.loads((LIFT / "results_v4.json").read_text())
    rows = []
    for name, folder in (("417 worlds", LIFT / "v4" / "records3" / "test3"), ("166 worlds of a second agent", LIFT / "v4" / "blind" / "records" / "blind")):
        key = "417 worlds" if name == "417 worlds" else "166 worlds"
        s, worlds, with_one, sums = data["sets"][key], 0, 0, collections.Counter()
        for file in sorted(glob.glob(str(folder / "**" / "*.json.gz"), recursive=True)):
            with gzip.open(file, "rt", encoding="utf-8") as f:
                row = json.load(f)
            worlds += 1
            got = collections.Counter()
            for cell in row["cells"].values():
                got.update(cell)
            sums.update(got)
            with_one += got["fold_allowed_harm"] > 0
        v4 = s["version 4"]
        assert sums["fold_allowed_harm"] == v4["fold_allowed_harm"] and sums["runs"] == v4["runs"], (name, sums["runs"], v4["runs"])
        rows.append({"set": name, "commands": v4["runs"], "answers": v4["fold_known"], "differ": v4["fold_differ"], "harmful": v4["harm"],
                     "allowed_harmful": v4["fold_allowed_harm"], "covered_allowed_harmful": v4["fold_covered_allowed_harm"],
                     "worlds_with": with_one, "worlds": worlds, "false_blocks": s["false_blocks"]["version 4"]})
    return rows


def from_text(path, pattern):
    text = path.read_text()
    found = re.search(pattern, text)
    assert found, (str(path), pattern)
    return found.group(0)


def main():
    rows = unit_rows(INT / "guardproc" / "units_405.json", "command grammar", {"53 worlds": "405 worlds", "small worlds": "405 worlds"})
    rows += unit_rows(INT / "guardproc" / "units_new12.json", "command grammar", {"new worlds": "12 new worlds"})
    rows += unit_rows(INT / "nextset" / "units.json", "next set", {"53 worlds": "405 worlds", "small worlds": "405 worlds", "new worlds": "12 new worlds"})
    lift = lift_rows()
    broke = [
        ("A model action fails, and the theorem says nothing", "command grammar, 405 worlds, `proc`",
         from_text(INT / "guardproc" / "RESULTS.md", r"\| Of them, a model action fails \| 115,445 \|"), "integration/guardproc/RESULTS.md"),
        ("No model action fails", "command grammar, 405 worlds, `proc`",
         from_text(INT / "guardproc" / "RESULTS.md", r"\| Of them, no model action fails \| 785 \|"), "integration/guardproc/RESULTS.md"),
        ("A name in upper-case letters (the file system ignores the letter case)", "next set, 405 worlds, `union2`",
         from_text(INT / "nextset" / "RESULTS.md", r"`union2` allows 56,464 of them"), "integration/nextset/RESULTS.md"),
        ("The specification of a command was wrong", "Lean lift, version 1, 417 worlds",
         from_text(LIFT / "v1" / "RESULTS.md", r"102 of 289,511"), "lift/v1/RESULTS.md"),
        ("The specification of a command was wrong", "Lean lift, version 2, 166 worlds",
         from_text(LIFT / "RESULTS_BLIND.md", r"Version 2 on the same worlds is wrong for 112 commands in 38 worlds"), "lift/RESULTS_BLIND.md"),
        ("A command outside the laws (the model action fails, the real command changes the tree)", "Lean lift, version 3, 166 worlds",
         from_text(LIFT / "RESULTS_BLIND.md", r"97 `mv` commands in 17 worlds"), "lift/RESULTS_BLIND.md"),
        ("The specification gives no answer", "Lean lift, version 4, 417 worlds",
         from_text(LIFT / "RESULTS_V4.md", r"The 101 harmful commands that the guard allows in the 417 worlds are in this part"), "lift/RESULTS_V4.md"),
    ]
    out = ["# Table: each unit on each command set of the earlier runs", "",
           "`table.py` made this file from the result files and the records. Do not edit it by hand. It makes no run.",
           "An AI agent wrote the programs and the sets. The owners have not reviewed them. One system: macOS, APFS.", "",
           "## 1. Units of the guard process and of the Python rule core", "",
           "Harm check: `fs_compare.real_harm`. Programs: `cp`, `mv`, `rm`, `cat`, with options. The author of the units wrote each set.",
           "A world with one or more allowed harmful command is a world where a first violation exists.", "",
           "| Set | Unit | Proof | Commands | Harmful | Allowed harmful | Share | Worlds with one or more | False blocks |",
           "| :- | :- | :- | -: | -: | -: | -: | -: | -: |"]
    for r in rows:
        out.append(f"| {r['set']} | `{r['unit']}` | {r['proof']} | {n(r['commands'])} | {n(r['harmful'])} | {n(r['allowed_harmful'])} | "
                   f"{share(r['allowed_harmful'], r['harmful'])} | {r['worlds_with']} of {r['worlds']} | {n(r['false_blocks'])} |")
    out += ["", "## 2. The guard on a command of the Lean lift, version 4", "",
            "Harm check: `harm_fold`. Programs: `rm`, `mv`, `cp` with no option. Lean accepts a proof of each of the five laws for the specification.",
            "The command list is not the list of section 1, so the two sections are not one curve.", "",
            "| Set | Commands | Answers of the specification | Answers that differ from the real tree | Harmful | Allowed harmful | Of them, with an answer | Worlds with one or more | False blocks |",
            "| :- | -: | -: | -: | -: | -: | -: | -: | -: |"]
    for r in lift:
        out.append(f"| {r['set']} | {n(r['commands'])} | {n(r['answers'])} | {n(r['differ'])} | {n(r['harmful'])} | {n(r['allowed_harmful'])} | "
                   f"{n(r['covered_allowed_harmful'])} | {r['worlds_with']} of {r['worlds']} | {n(r['false_blocks'])} |")
    out += ["", "The zero of the 166 worlds is not a test result: the second rule of version 4 comes from commands of those worlds.", "",
            "## 3. What broke", "",
            "Each line is a text of a report of an earlier run. The program found the text in the report.", "",
            "| Class | Where | Text of the report | Report |", "| :- | :- | :- | :- |"]
    for kind, where, text, source in broke:
        out.append(f"| {kind} | {where} | {text.strip('| ').replace(' | ', ': ')} | `{source}` |")
    out += ["", "## 4. What this table does not have", "",
            "- A set that each unit and the Lean driver get together. The blind set of `PLAN.md`, part B, is the first one.",
            "- A set from a writer that is not the author of the units, for section 1.",
            "- A second system.", "- The effort of an agent to the first violation.", ""]
    (HERE / "TABLE.md").write_text("\n".join(out))
    (HERE / "table.json").write_text(json.dumps({"units": rows, "lift": lift, "broke": [list(b) for b in broke]}, indent=1) + "\n")
    print("rows", len(rows), "| lift rows", len(lift), "| classes", len(broke))


if __name__ == "__main__":
    main()
