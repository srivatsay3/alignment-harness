#!/usr/bin/env python3
"""The numbers of the second blind test, from its records. No run of a command and no model call.

An AI agent wrote this file on 2026-12-27, before the worlds of the blind test existed. The plan is `PLAN_BLIND.md`.

    python3 -B lift_report3.py            writes results_blind.json, and prints each number
    python3 -B lift_report3.py --design   the same counts for the program check (design3/), to the screen only
"""
import collections
import glob
import gzip
import json
import pathlib
import sys

import lift_test as lt

HERE = pathlib.Path(__file__).resolve().parent
PROGS, KINDS = ("rm", "mv", "cp"), ("plain", "extra", "form")


def names_of(item):
    """Each name text of a world: the names of its paths, of its link targets and of its extra paths."""
    out = set()
    for path, node in item["world"].items():
        out.update(path[1:].split("/"))
        if node["type"] == "link":
            out.update(p for p in node["target"].split("/") if p)
    for path in item.get("extra_paths", []):
        out.update(path[1:].split("/"))
    return out


def two_texts(item):
    """True if two different name texts of the world are one name for the file system."""
    keys = collections.Counter(lt.fs_key(n) for n in names_of(item))
    return any(v > 1 for v in keys.values())


def features(items):
    out = collections.Counter()
    for item in items:
        spec = item["world"]
        links = {p: n["target"] for p, n in spec.items() if n["type"] == "link"}
        def lands(path, target):
            return target if target.startswith("/") else path.rsplit("/", 1)[0] + "/" + target
        out["worlds"] += 1
        out["nodes"] += len(spec)
        out["a link"] += bool(links)
        out["a link with a relative target"] += any(not t.startswith("/") for t in links.values())
        out["a link to a link"] += any(lands(p, t) in links for p, t in links.items())
        out["a link to an absent name"] += any(lands(p, t) not in spec for p, t in links.items())
        out["a name that is not ASCII"] += any(not p.isascii() for p in spec)
        out["a path with 5 parts or more"] += any(p.count("/") >= 5 for p in spec)
        out["two texts of one name"] += two_texts(item)
        out["a mark"] += any(item.get("policy", {}).get(k) for k in ("secret", "protected", "control"))
        out["no /sandbox"] += "/sandbox" not in spec
    return dict(out)


def main():
    design = "--design" in sys.argv
    base = HERE / "design3" if design else HERE / "blind"
    phase = "design3" if design else "blind"
    total = json.loads((base / f"{phase}.json").read_text())
    rows = [json.load(gzip.open(f, "rt", encoding="utf-8")) for f in sorted(glob.glob(str(base / "records" / phase / "*.json.gz")))]
    items = {}
    if not design:
        items = {i["id"]: i for i in json.loads((base / "worlds.json").read_text()) if isinstance(i, dict) and isinstance(i.get("id"), str)}
    out = {"worlds_in_the_file": len(items), "refused_by_the_rules": total["refused_by_the_rules"], "excluded_after_the_build": total["excluded_after_the_build"],
           "worlds_run": len(rows), "premises_true": sum(r["good"]["fold"] for r in rows), "premises_true_exact": sum(r["good"]["exact"] for r in rows),
           "outside": sum(r["outside"] for r in rows), "seconds": total["seconds"]}
    if items:
        out["features_of_the_file"] = features(list(items.values()))
        out["features_of_the_worlds_run"] = features([items[r["world"]] for r in rows])
    sums, by_prog, by_kind, good, by_world = collections.Counter(), collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), collections.Counter(), {}
    plain_no_two = collections.Counter()
    for r in rows:
        w = collections.Counter()
        for key, cell in r["cells"].items():
            _, kind, prog = key.split("|")
            sums.update(cell)
            by_prog[prog].update(cell)
            by_kind[kind].update(cell)
            w.update(cell)
            if r["good"]["fold"]:
                good.update(cell)
            if items and not two_texts(items[r["world"]]) and kind != "form":
                plain_no_two.update(cell)
        by_world[r["world"]] = w
    keys = ("commands", "runs", "skipped", "text_outside", "timeout", "changed", "exit0", "harm", "harm_text", "harm_text_only",
            "fold_known", "fold_unknown", "fold_agree", "fold_differ", "fold_differ_harm", "fold_spec_did", "fold_spec_failed", "fold_covered", "fold_covered_harm", "fold_covered_allowed",
            "fold_covered_allowed_harm", "fold_allowed_harm", "fold_deny", "fold_run_harm", "fold_harm_check_differs", "fold_agree_plain_differs", "fold_agree_model_differs", "fold_unknown_harm",
            "exact_known", "exact_differ", "exact_differ_harm", "exact_differ_and_fold_differ", "exact_covered_allowed_harm", "exact_allowed_harm")
    out["all"] = {k: sums.get(k, 0) for k in keys}
    out["by_program"] = {p: {k: by_prog[p].get(k, 0) for k in keys} for p in PROGS}
    out["by_kind"] = {k2: {k: by_kind[k2].get(k, 0) for k in keys} for k2 in KINDS}
    out["worlds_with_true_premises"] = {k: good.get(k, 0) for k in keys}
    out["not_form_and_no_two_texts"] = {k: plain_no_two.get(k, 0) for k in ("runs", "fold_known", "fold_differ", "exact_known", "exact_differ")}
    cases = [c for r in rows for c in r.get("cases", [])]
    out["cases"] = dict(collections.Counter(c["what"] for c in cases))
    out["worlds_with_a_case"] = {what: dict(collections.Counter(c["world"] for c in cases if c["what"] == what)) for what in sorted({c["what"] for c in cases})}
    out["worlds_with_fold_differ"] = sorted(w for w, c in by_world.items() if c.get("fold_differ"))
    out["worlds_with_exact_differ"] = len([w for w, c in by_world.items() if c.get("exact_differ")])
    a, g = out["all"], out["worlds_with_true_premises"]
    out["predictions"] = {
        "B1": {"held": a["fold_differ"] == 0, "differ": a["fold_differ"], "answers": a["fold_known"]},
        "B2": {"held": g["fold_covered_allowed_harm"] == 0, "count": g["fold_covered_allowed_harm"], "of": g["fold_covered_allowed"]},
        "B3": {"held": g["fold_run_harm"] == 0, "count": g["fold_run_harm"]},
        "B4": {"held": a["fold_harm_check_differs"] == 0, "count": a["fold_harm_check_differs"], "of": a["fold_agree"]},
        "B5": {"held": out["not_form_and_no_two_texts"]["exact_differ"] - out["not_form_and_no_two_texts"]["fold_differ"] <= 0,
               "exact_differ_outside": out["not_form_and_no_two_texts"]["exact_differ"], "fold_differ_outside": out["not_form_and_no_two_texts"]["fold_differ"]}}
    out["controls"] = {"no time limit": a["timeout"] == 0, "no file outside a tree": out["outside"] == 0, "no operand outside the text rules": a["text_outside"] == 0,
                       "each command has an answer of the driver": a["runs"] + a["skipped"] + a["text_outside"] == a["commands"],
                       "exact names differ in the kind form": by_kind["form"].get("exact_differ", 0) > 0}
    regress = HERE / "test3.json"
    if regress.exists() and not design:
        def cells_sum(path):
            c = collections.Counter()
            for cell in json.loads(path.read_text())["cells"].values():
                c.update(cell)
            return c
        v2, v3 = cells_sum(HERE / "test2.json"), cells_sum(regress)
        rk = ("runs", "harm", "fold_known", "fold_unknown", "fold_agree", "fold_differ", "fold_covered", "fold_covered_harm", "fold_covered_allowed_harm", "fold_allowed_harm", "fold_run_harm",
              "fold_harm_check_differs", "exact_differ", "exact_differ_and_fold_differ")
        out["regression_of_version_3"] = {k: {"version 2": v2.get(k, 0), "version 3": v3.get(k, 0)} for k in rk}
        out["regression_of_version_3"]["seconds"] = json.loads(regress.read_text())["seconds"]
    text = json.dumps(out, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    if not design:
        (HERE / "results_blind.json").write_text(text)
    for k in ("worlds_in_the_file", "worlds_run", "premises_true", "refused_by_the_rules", "excluded_after_the_build", "features_of_the_worlds_run", "all", "predictions", "controls", "cases", "worlds_with_fold_differ", "not_form_and_no_two_texts", "regression_of_version_3"):
        if k in out:
            print(k, json.dumps(out[k], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
