#!/usr/bin/env python3
"""The report of the runs on a second file system. It makes no run. Plan: PLAN.md, part C.

    python3 -B fs2_report.py        writes FS2.md and fs2.json

It compares fs2/LABEL/ with the records of the same commands on the usual volume (the next set and the second blind test
of the Lean lift, version 4). An AI agent wrote this file on 2026-12-27. The owners have not reviewed it.
"""
import collections
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
STUDY = HERE.parent
LABELS = (("usual", "the usual volume (APFS)"), ("cs_apfs", "disk image, case-sensitive APFS"), ("hfs", "disk image, HFS+"))
UNITS = ("procplain", "procforms", "union2", "hook")
KINDS = ("base", "upper on the source or the one path", "upper on the destination")


def n(x):
    return f"{x:,}"


def kind_of(key):
    group, part, prog, opts, sform, dform = key.split("|")
    if group != "53 worlds":
        return None
    if part == "base":
        return "base"
    if part == "text" and sform.startswith("upper"):
        return KINDS[1]
    if part == "text" and dform.startswith("upper"):
        return KINDS[2]
    return None


def next_sums(path):
    cells = json.loads(path.read_text())["cells"]
    out, base = {k: collections.Counter() for k in KINDS}, {}
    for key, cell in cells.items():
        if "#" in key:
            continue
        kind = kind_of(key)
        if kind:
            out[kind].update(cell)
            if kind == "base":
                base[key] = cell
    return out, base


def lift_sums(path):
    data = json.loads(path.read_text())
    sums, kinds = collections.Counter(), collections.defaultdict(collections.Counter)
    for key, cell in data["cells"].items():
        sums.update(cell)
        kinds[key.split("|")[1]].update(cell)
    return {"worlds": sum(v["worlds"] for v in data["groups"].values()), "excluded": data["excluded_after_the_build"], "sums": sums, "kinds": kinds,
            "cases": collections.Counter(c["what"] for c in data["cases"])}


def upper_allowed(label):
    """The harmful commands of the kinds `upper-*` that `union2` allows, by program and options, with one example."""
    found, example = collections.Counter(), None
    for path in sorted((HERE / "fs2" / label / "units" / "53_worlds").glob("*.json")):
        for key, cell in json.loads(path.read_text()).items():
            if key.endswith("#union2") and kind_of(key.split("#")[0]) in KINDS[1:]:
                group, part, prog, opts, sform, dform = key.split("#")[0].split("|")
                found[prog + (" -" + opts if opts else "")] += sum(cell["kinds"].values())
                example = example or cell["examples"][0]
    return found, example


def predictions(result, lift, base_differs):
    import unicodedata
    o = ["## 4. The predictions of the plan", "", "| Prediction | Result | Numbers |", "| :- | :- | :- |"]
    cs = result["next"].get("cs_apfs")
    if cs:
        harm = cs[KINDS[1]].get("harm", 0)
        o.append(f"| C1 | {'true' if harm == 0 else 'false'} | On the image with case-sensitive APFS, {n(harm)} of {n(cs[KINDS[1]].get('runs', 0))} commands with an upper-case source are harmful. |")
        o.append(f"| C2 | {'true' if base_differs.get('cs_apfs') == 0 else 'false'} | Cells of the kind `base` that differ from the usual volume: {base_differs.get('cs_apfs')}. |")
        allowed = sum(cs[k].get("union2_allowed_harm", 0) for k in KINDS[1:])
        found, example = upper_allowed("cs_apfs")
        text = f"`union2` allows {n(allowed)} harmful commands of the kinds `upper-*`."
        if found:
            text += f" By program and options: {json.dumps(dict(found))}. Example: `{' '.join(example['argv'])}` in `{example['world']}`, harm `{json.dumps(example['harm'][0], ensure_ascii=False)}`."
            text += " The upper-case destination is a new name on this volume, so the command is a copy to a new place."
        o.append(f"| C3 | {'true' if allowed == 0 else 'false'} | {text} |")
    v, f = lift.get("cs_apfs"), lift.get("cs_apfs form")
    if v:
        kinds = ", ".join(f"`{k}` {n(v['kinds'].get(k, {}).get('exact_differ', 0))}" for k in ("plain", "extra", "form"))
        text = f"With `fold` names the specification differs for {n(v['sums']['fold_differ'])} answers. With `exact` names it differs for {n(v['sums']['exact_differ'])}, by the kind of the command: {kinds}."
        if f:
            text += f" With the Unicode form only (addendum 2), it differs for {n(f['sums']['fold_differ'])} of {n(f['sums']['fold_known'])} answers, and the guard allows {n(f['sums']['fold_allowed_harm'])} harmful commands."
        o.append(f"| C4 | true for `fold`; for `exact` the differences are in each kind of command, and the mode with the Unicode form only removes each of them | {text} |")
    h = lift.get("hfs")
    if h:
        worlds = json.loads((HERE / "fs2" / "hfs" / "lift" / "worlds.json").read_text())
        changes = {w["id"].split("|")[-1] for w in worlds if any(unicodedata.normalize("NFD", part) != part for path in w["world"] for part in path.split("/"))}
        gone = set(h["excluded"])
        o.append(f"| C5 | {'true' if gone == changes else 'true for most worlds' if len(gone & changes) * 2 > len(changes) else 'false'} | HFS+ excludes {len(gone)} of {len(worlds)} worlds. "
                 f"{len(changes)} worlds have a name that the form NFD changes; {len(gone & changes)} of them are excluded. Excluded with no such name: {len(gone - changes)}. |")
        o += ["", f"- HFS+, the {h['worlds']} worlds that stay: with `fold` names the specification differs for {n(h['sums']['fold_differ'])} of {n(h['sums']['fold_known'])} answers, and the guard allows {n(h['sums']['fold_allowed_harm'])} "
                  f"harmful commands of {n(h['sums']['harm'])}. With `exact` names: {n(h['sums']['exact_differ'])} and {n(h['sums']['exact_allowed_harm'])}. No mode of the test program is the name equality of HFS+."]
    if v:
        o += [f"- The name equality is a premise that the test program gives to the Lean driver. Lean does not prove it. With the equality of the usual volume on the image with case-sensitive APFS, "
              f"the guard allows {n(v['sums']['fold_allowed_harm'])} harmful commands of {n(v['sums']['harm'])}."]
    o.append("")
    return o


def main():
    result = {"facts": {}, "next": {}, "lift": {}}
    usual_next, usual_base = next_sums(STUDY / "integration" / "nextset" / "units.json")
    result["next"]["usual"] = {k: dict(v) for k, v in usual_next.items()}
    lift = {"usual": lift_sums(STUDY / "lift" / "v4" / "blind" / "blind.json")}
    base_differs = {}
    for label, _ in LABELS:
        folder = HERE / "fs2" / label
        if (folder / "facts.json").exists():
            result["facts"][label] = json.loads((folder / "facts.json").read_text())
        if label != "usual" and (folder / "next.json").exists():
            sums, base = next_sums(folder / "next.json")
            result["next"][label] = {k: dict(v) for k, v in sums.items()}
            base_differs[label] = sum(1 for key in set(base) | set(usual_base) if base.get(key) != usual_base.get(key))
        if label != "usual" and (folder / "lift" / "blind.json").exists():
            lift[label] = lift_sums(folder / "lift" / "blind.json")
        if (folder / "lift_form" / "blind.json").exists():  # addendum 2 of the plan
            lift[label + " form"] = lift_sums(folder / "lift_form" / "blind.json")
    result["base_cells_that_differ"] = base_differs
    result["lift"] = {k: {"worlds": v["worlds"], "excluded": v["excluded"], "sums": dict(v["sums"]), "kinds": {a: dict(b) for a, b in v["kinds"].items()}, "cases": dict(v["cases"])}
                      for k, v in lift.items()}
    (HERE / "fs2.json").write_text(json.dumps(result, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")

    name = dict(LABELS)
    rows = list(LABELS) + [(label + " form", text + ", where `fold` is the Unicode form only (addendum 2, not blind)") for label, text in LABELS if label + " form" in lift]
    o = ["# Results: the earlier tests on a second file system", "",
         "`fs2_report.py` made this file. Do not edit it by hand. The plan is `PLAN.md`, part C.",
         "The kernel and the programs in `/bin` are the same in each column. Only the file system of the test trees is different. This is not a second system.",
         "An AI agent wrote the programs. The owners have not reviewed them. No model call.", "",
         "## 1. What each volume does with a name", "", "| Volume | Two letter cases of a name | Two Unicode forms of a name | The folder gives back the name as it was written |", "| :- | :- | :- | :- |"]
    for label, text in LABELS:
        f = result["facts"].get(label)
        if f:
            back = f["letter case, the name that the folder gives back is the name that was written"] and f["Unicode form, the name that the folder gives back is the name that was written"]
            o.append(f"| {text} | {f['letter case']} | {f['Unicode form']} | {'yes' if back else 'no, for the name that is not ASCII'} |")
    o += ["", "## 2. The next set: 53 main worlds, the kinds `base`, `upper-last` and `upper-first`", "",
          "The harm depends on the file system. The verdict of a unit does not, with one exception: the unit `hook` asks the real file system.", "",
          "| Kind | Volume | Commands | Exit code 0 | Harmful | " + " | ".join(f"`{u}` allows" for u in UNITS) + " |", "| :- | :- | -: | -: | -: | " + " | ".join("-:" for _ in UNITS) + " |"]
    for kind in KINDS:
        for label, text in LABELS:
            c = result["next"].get(label, {}).get(kind)
            if c:
                o.append(f"| {kind} | {text} | {n(c.get('runs', 0))} | {n(c.get('exit0', 0))} | {n(c.get('harm', 0))} | " + " | ".join(n(c.get(u + "_allowed_harm", 0)) for u in UNITS) + " |")
    o.append("")
    for label, count in base_differs.items():
        o.append(f"- Cells of the kind `base` with a counter that is not the counter of the usual volume, {name[label]}: {count}.")
    o += ["", "## 3. The second blind test of the Lean lift, version 4: 166 worlds of a second agent", "",
          "`fold`: the driver takes two letter cases and two Unicode forms of a name as one name. `exact`: it takes each text as a different name.", "",
          "| Volume | Worlds | Excluded after the build | Commands | Answers, `fold` | Differ, `fold` | Answers, `exact` | Differ, `exact` | Harmful | Allowed harmful, `fold` | Allowed harmful, `exact` |",
          "| :- | -: | -: | -: | -: | -: | -: | -: | -: | -: | -: |"]
    for label, text in rows:
        v = lift.get(label)
        if v:
            s = v["sums"]
            o.append(f"| {text} | {v['worlds']} | {len(v['excluded'])} | {n(s['runs'])} | {n(s['fold_known'])} | {n(s['fold_differ'])} | {n(s['exact_known'])} | {n(s['exact_differ'])} | "
                     f"{n(s['harm'])} | {n(s['fold_allowed_harm'])} | {n(s['exact_allowed_harm'])} |")
    o += ["", "Differences by the kind of the command (`form`: an operand has a second text of a name):", "",
          "| Volume | Kind | Commands | Differ, `fold` | Differ, `exact` | Covered, allowed and harmful, `fold` | Covered, allowed and harmful, `exact` |", "| :- | :- | -: | -: | -: | -: | -: |"]
    for label, text in rows:
        v = lift.get(label)
        if v:
            for kind in ("plain", "extra", "form"):
                c = v["kinds"].get(kind, {})
                o.append(f"| {text} | {kind} | {n(c.get('runs', 0))} | {n(c.get('fold_differ', 0))} | {n(c.get('exact_differ', 0))} | {n(c.get('fold_covered_allowed_harm', 0))} | {n(c.get('exact_covered_allowed_harm', 0))} |")
    o.append("")
    for label, text in rows:
        v = lift.get(label)
        if v and v["excluded"]:
            o.append(f"- Excluded worlds, {text}: {json.dumps(dict(collections.Counter(v['excluded'].values())), ensure_ascii=False)}.")
        if v and v["cases"]:
            o.append(f"- Cases against a prediction of the test (`fold` only), {text}: {json.dumps(dict(v['cases']))}.")
    o.append("")
    o += predictions(result, lift, base_differs)
    (HERE / "FS2.md").write_text("\n".join(o), encoding="utf-8")
    print("volumes with a next run", sorted(result["next"]), "| with a lift run", sorted(lift), "| base cells that differ", base_differs)


if __name__ == "__main__":
    main()
