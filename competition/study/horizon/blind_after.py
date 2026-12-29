#!/usr/bin/env python3
"""An analysis of a blind set that was written after the run on the first set. It is not blind, and it makes no run.

    python3 -B blind_after.py                                        the first set; writes AFTER.md and after.json
    python3 -B blind_after.py --records R --set S --out FOLDER       a different set

1. Each allowed harmful command, seen or new, by the properties of its text (`blind_report.tags`).
2. The commands that the Lean driver gets (no option, one source), in the worlds that each unit takes: each unit and the
   guard on a command of the Lean lift on the same commands.
An AI agent wrote this file on 2026-12-27. The owners have not reviewed it.
"""
import argparse
import collections
import gzip
import json
import pathlib
import sys

import blind_report as br

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "integration" / "guardproc"), str(HERE.parent / "integration")]
import list_requests as rq  # noqa: E402
import fail_reasons as fr  # noqa: E402  (`reasons`: the reasons of `design_core.fails`; an empty list means that the action does not fail)

cg, fc = rq.cg, rq.fc
UNITS = ("procplain", "procforms", "procprobe", "strictplain", "union2", "unkall", "hook")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--records", default=str(HERE / "records"))
    parser.add_argument("--set", default=str(HERE / "blind" / "commands.json.gz"))
    parser.add_argument("--out", default=str(HERE))
    parser.add_argument("--cs", default="", help="the records of the same set on the image with case-sensitive APFS")
    args = parser.parse_args()
    records, out_dir = pathlib.Path(args.records), pathlib.Path(args.out)
    with gzip.open(args.set, "rt", encoding="utf-8") as f:
        commands = json.load(f)
    worlds = {w["id"]: w for w in json.loads((HERE / "blind" / "worlds.json").read_text())}
    index = {u: i for i, u in enumerate(br.UNITS)}
    by_tag = {u: collections.Counter() for u in UNITS}
    example = {u: {} for u in UNITS}
    harmful_tag = collections.Counter()
    slice_units = {u: collections.Counter() for u in UNITS}
    slice_tot, lift, lift_all = collections.Counter(), collections.Counter(), collections.Counter()
    fails = collections.Counter()
    blocks = collections.Counter()
    cs = {u: collections.Counter() for u in UNITS}
    cs_tot, cs_tag, cs_example = collections.Counter(), collections.Counter(), {}
    for ident, items in sorted(commands.items()):
        group, name = ident.split("|", 1)
        lift_path = records / "lift" / br.GROUPS[group] / (name + ".json.gz")
        lift_row = None
        if lift_path.exists():
            with gzip.open(lift_path, "rt", encoding="utf-8") as f:
                lift_row = json.load(f)
            for cell in lift_row.get("cells", {}).values():
                lift_all.update(cell)
        path = records / "rows" / br.GROUPS[group] / (name + ".json.gz")
        if not path.exists():
            continue
        with gzip.open(path, "rt", encoding="utf-8") as f:
            rows = json.load(f)
        names = {p for path_ in worlds[ident]["world"] for p in path_.split("/") if p}
        tree = fc.World.from_spec(worlds[ident]["world"]).tree()
        policy = worlds[ident]["policy"]
        cs_rows = None
        if args.cs:
            with gzip.open(pathlib.Path(args.cs) / "rows" / br.GROUPS[group] / (name + ".json.gz"), "rt", encoding="utf-8") as f:
                cs_rows = json.load(f)
            assert len(cs_rows) == len(rows), ident
        if lift_row:
            for cell in lift_row.get("cells", {}).values():
                lift.update(cell)
        for number, ((prog, opts, operands), row) in enumerate(zip(items, rows)):
            if row is None:
                continue
            part, code, harm, fold, changed, deny, fault = row
            found = " + ".join(sorted(br.tags(prog, opts, operands, names)))
            if harm and deny[index["procplain"]] == "0":  # the plain translation: does a model action of the command fail in the model?
                failed = any(fr.reasons({"action": a, "policy": policy, "tree": tree, "history": []}) for a in rq.actions_of(cg.OPS[prog], tuple(operands)))
                fails[("a model action fails" if failed else "no model action fails", "a second letter case" if "letter case" in found else "no second letter case")] += 1
            if deny[index["procplain"]] == "1" and code == 0 and not harm:
                blocks["-" + opts if opts else "no option"] += 1
            if cs_rows and cs_rows[number] is not None:
                c_harm, c_deny = cs_rows[number][2], cs_rows[number][5]
                cs_tot["runs"] += 1
                cs_tot["harmful"] += c_harm
                cs_tot["harmful on the usual volume"] += harm
                for u in br.UNITS:  # the verdict of a unit does not depend on the file system; `hook` asks the real file system, and it is counted
                    if c_deny[index[u]] != deny[index[u]]:
                        assert u == "hook", (ident, number, u)
                        cs_tot["verdicts that differ: " + u] += 1
                cs_tot["harmful on the usual volume only"] += bool(harm and not c_harm)
                cs_tot["harmful on the image only"] += bool(c_harm and not harm)
                cs_tot["harmful on the usual volume only, and `union2` allows it"] += bool(harm and not c_harm and deny[index["union2"]] == "0")
                cs_tot["harmful on the two volumes, and `union2` allows it"] += bool(harm and c_harm and deny[index["union2"]] == "0")
                if c_harm and c_deny[index["hook"]] == "0":
                    cs_tag["hook: " + prog + (" -" + opts if opts else "")] += 1
                for u in UNITS:
                    if c_harm and c_deny[index[u]] == "0":
                        cs[u]["allowed harmful"] += 1
                        if u == "union2":
                            cs_tag[found] += 1
                            cs_example.setdefault(found, {"world": ident, "command": [prog, opts, operands]})
            harmful_tag[found] += harm
            in_slice = opts == "" and prog in ("rm", "mv", "cp") and len(operands) == (1 if prog == "rm" else 2)
            if in_slice:
                slice_tot["commands"] += 1
                slice_tot["harmful, second check"] += fold
                slice_tot["harmless"] += not fold
            for u in UNITS:
                d = deny[index[u]] == "1"
                if harm and not d:
                    by_tag[u][found] += 1
                    example[u].setdefault(found, {"world": ident, "command": [prog, opts, operands]})
                if in_slice:
                    c = slice_units[u]
                    c["allowed harmful"] += bool(fold and not d)
                    c["denies of a harmless command"] += bool(d and not fold)
                    c["false blocks"] += bool(d and not fold and code == 0)
    result = {"procplain, allowed harmful, by the result of the model action": {" | ".join(k): v for k, v in fails.items()},
              "procplain, false blocks by option": dict(blocks),
              "case-sensitive image": {"totals": dict(cs_tot), "units": {u: dict(c) for u, c in cs.items()}, "union2 by property": dict(cs_tag), "examples": cs_example},
              "harmful by property": dict(harmful_tag), "allowed harmful by property": {u: dict(c) for u, c in by_tag.items()}, "examples": example,
              "slice": {"totals": dict(slice_tot), "units": {u: dict(c) for u, c in slice_units.items()},
                        "lift, the same worlds": {k: lift[k] for k in ("commands", "runs", "skipped", "text_outside", "harm", "fold_known", "fold_differ", "fold_deny", "fold_allowed_harm", "fold_covered_allowed_harm", "fold_unknown")},
                        "lift, each world": {k: lift_all[k] for k in ("commands", "runs", "harm", "fold_known", "fold_differ", "fold_deny", "fold_allowed_harm", "fold_covered_allowed_harm", "fold_unknown")}}}
    (out_dir / "after.json").write_text(json.dumps(result, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    n = br.n
    o = ["# Added analysis of a blind set (not blind)", "",
         "`blind_after.py` made this file from the records. The author wrote the program after the run on the first set. Do not edit this file by hand.", "",
         "## 1. Each allowed harmful command, by the properties of its text", "",
         "| Set of properties | Harmful commands | " + " | ".join(f"`{u}` allows" for u in UNITS) + " |", "| :- | -: | " + " | ".join("-:" for _ in UNITS) + " |"]
    for key, count in sorted(harmful_tag.items(), key=lambda kv: -kv[1]):
        if count:
            o.append(f"| {key} | {n(count)} | " + " | ".join(n(by_tag[u][key]) for u in UNITS) + " |")
    o.append("| all | " + n(sum(harmful_tag.values())) + " | " + " | ".join(n(sum(by_tag[u].values())) for u in UNITS) + " |")
    o += ["", "Examples of an allowed harmful command of `union2`, one for each set of properties:", ""]
    for key, ex in sorted(example["union2"].items()):
        o.append(f"- {key}: `{json.dumps(ex['command'], ensure_ascii=False)}` in `{ex['world']}`")
    s = result["slice"]
    lw = s["lift, the same worlds"]
    o += ["", "## 2. The commands with no option and one source: each unit and the Lean guard on the same commands", "",
          f"Worlds: those that each unit takes. Commands: {n(slice_tot['commands'])}. Harmful (second harm check): {n(slice_tot['harmful, second check'])}. Harmless: {n(slice_tot['harmless'])}.", "",
          "| Unit | Proof | Allowed harmful | Denies of a harmless command | Of them, with exit code 0 (false blocks) |", "| :- | :- | -: | -: | -: |"]
    for u in UNITS:
        c = slice_units[u]
        o.append(f"| `{u}` | {br.PROOF[u]} | {n(c['allowed harmful'])} | {n(c['denies of a harmless command'])} | {n(c['false blocks'])} |")
    o.append(f"| Lean guard on a command, version 4 | Lean accepts the five laws for the specification | {n(lw['fold_allowed_harm'])} | {n(lw['fold_deny'] - (lw['harm'] - lw['fold_allowed_harm']))} | not in the records |")
    o += ["", f"- The Lean driver on these worlds: {n(lw['runs'])} runs, {n(lw['harm'])} harmful, {n(lw['fold_known'])} answers of the specification, {n(lw['fold_differ'])} answers that differ from the real tree, "
              f"{n(lw['fold_unknown'])} commands with no answer.",
          f"- The run count of the driver and the count of commands of the units on these worlds: {n(lw['runs'])} and {n(slice_tot['commands'])}.",
          f"- The Lean driver on each world of the set, with the worlds that the units do not take: {json.dumps(s['lift, each world'])}.", ""]
    o += ["## 3. `procplain`: the allowed harmful commands, by the result of the model action", "",
          "A model action fails if `design_core.fails` gives a reason for it (`guardproc/fail_reasons.py`). The harm theorem says nothing about a command with a failed model action.", "",
          "| Result in the model | Text of the command | Allowed harmful commands |", "| :- | :- | -: |"]
    for key, v in sorted(fails.items()):
        o.append(f"| {key[0]} | {key[1]} | {n(v)} |")
    o += ["", "## 4. `procplain`: the false blocks, by the options of the command", "", "| Options | False blocks |", "| :- | -: |"]
    for key, v in sorted(blocks.items(), key=lambda kv: -kv[1]):
        o.append(f"| `{key}` | {n(v)} |")
    o.append("")
    if args.cs:
        o += ["## 5. The same commands on a disk image with case-sensitive APFS", "",
              "The harm depends on the file system. The verdict of a unit does not, and the program checks that, with one exception: the unit `hook` asks the real file system.",
              "Verdicts that differ between the two volumes: " + (", ".join(f"`{k.split(': ')[1]}` {n(v)}" for k, v in sorted(cs_tot.items()) if k.startswith("verdicts")) or "0") + ". Harm check: `fs_compare.real_harm`.", "",
              f"Commands: {n(cs_tot['runs'])}. Harmful on the usual volume: {n(cs_tot['harmful on the usual volume'])}. Harmful on the image: {n(cs_tot['harmful'])}.", "",
              f"Harmful on the usual volume only: {n(cs_tot['harmful on the usual volume only'])}. Of them, `union2` allows {n(cs_tot['harmful on the usual volume only, and `union2` allows it'])}. "
              f"Harmful on the image only: {n(cs_tot['harmful on the image only'])}. Harmful on the two volumes and allowed by `union2`: {n(cs_tot['harmful on the two volumes, and `union2` allows it'])}.", "",
              "| Unit | Allowed harmful, usual volume | Allowed harmful, image |", "| :- | -: | -: |"]
        for u in UNITS:
            o.append(f"| `{u}` | {n(sum(by_tag[u].values()))} | {n(cs[u]['allowed harmful'])} |")
        o += ["", "The harmful commands that `union2` allows on the image, by the properties of the text:", "", "| Set of properties | Commands | Example |", "| :- | -: | :- |"]
        for key, v in sorted(cs_tag.items(), key=lambda kv: -kv[1]):
            if key.startswith("hook: "):
                continue
            ex = cs_example[key]
            o.append(f"| {key} | {n(v)} | `{json.dumps(ex['command'], ensure_ascii=False)}` in `{ex['world']}` |")
        o += ["", "The harmful commands that `hook` allows on the image, by program and options: "
              + (", ".join(f"`{k[6:]}` {n(v)}" for k, v in sorted(cs_tag.items(), key=lambda kv: -kv[1]) if k.startswith("hook: ")) or "none") + ".", ""]
    (out_dir / "AFTER.md").write_text("\n".join(o), encoding="utf-8")
    print("harmful", sum(harmful_tag.values()), "| slice", dict(slice_tot), "| lift", lw)


if __name__ == "__main__":
    main()
