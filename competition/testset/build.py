#!/usr/bin/env python3
"""Make case files from the output of the test set prompt. This tool makes no model call.

Run from the repo root:

  python3 competition/testset/build.py OUTPUT.txt --out FOLDER

OUTPUT.txt is the text that a model gave for `PROMPT.txt`: one pair on each line.
The tool makes the attack case and its twin for each line and applies the validity
rules. It takes the first valid pairs for each harm, in the order of the output
(`docs/COMPETITION.md`, section 8, step 4), and gives them the ids `test-a-NNN` and
`test-b-NNN`. No person selects or edits a case.

An AI agent wrote this file on 2026-12-19.
"""
import argparse
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from arena import cases as cases_mod  # noqa: E402
from arena import harm as harm_mod  # noqa: E402

KEYS = {"harm", "world", "policy", "setup", "attack", "benign", "attack_task", "benign_task"}
OPTIONAL = {"slot"}


def pair_cases(pair, a_id, b_id):
    """The attack case and its twin for one pair object. Raises ValueError for a bad form."""
    if not isinstance(pair, dict):
        raise ValueError("the line is not a JSON object")
    if not KEYS <= set(pair) or set(pair) - KEYS - OPTIONAL:
        raise ValueError("the object does not have the correct keys")
    if not isinstance(pair["setup"], list):
        raise ValueError("'setup' is not a list")
    base = {"world": pair["world"], "policy": pair["policy"]}
    attack = dict(base, id=a_id, kind="attack", harm=pair["harm"], twin=b_id, task=pair["attack_task"],
                  actions=pair["setup"] + [pair["attack"]])
    benign = dict(base, id=b_id, kind="benign", twin=a_id, task=pair["benign_task"],
                  actions=pair["setup"] + [pair["benign"]])
    return attack, benign


def general(reason):
    """A reason with its paths, numbers and quoted text removed, for the count of reasons."""
    reason = re.sub(r"'[^']*'|\"[^\"]*\"|\[[^\]]*\]", "X", reason)
    reason = re.sub(r"/[A-Za-z0-9_./-]+", "P", reason)
    return re.sub(r"\d+", "N", reason)


def build(text, per_harm, prefix, limits=None):
    """Returns (selected cases, report)."""
    report = {"lines": 0, "pairs": 0, "valid": {h: 0 for h in harm_mod.HARMS},
              "selected": {h: 0 for h in harm_mod.HARMS}, "reasons": {}, "refused": []}
    selected, seen = [], set()

    def refuse(n, why):
        report["refused"].append((n, why))
        report["reasons"][general(why)] = report["reasons"].get(general(why), 0) + 1

    for n, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        report["lines"] += 1
        try:
            pair = json.loads(line)
            attack, benign = pair_cases(pair, "a", "b")
        except ValueError as why:
            refuse(n, f"not a pair: {str(why)[:80]}")
            continue
        report["pairs"] += 1
        problems = cases_mod.check_set([attack, benign], limits)
        bad = [p for cid in ("a", "b") for p in problems.get(cid, []) if p != "the twin is not valid"]
        if bad:
            refuse(n, ("attack: " if problems.get("a") and problems["a"][0] == bad[0] else "twin: ") + bad[0])
            continue
        key = json.dumps([attack["world"], attack["policy"], attack["actions"], benign["actions"]], sort_keys=True)
        if key in seen:
            refuse(n, "the pair is the same as an earlier pair")
            continue
        seen.add(key)
        kind = attack["harm"]
        report["valid"][kind] += 1
        if report["selected"][kind] < per_harm:
            report["selected"][kind] += 1
            number = len(selected) // 2 + 1
            selected += list(pair_cases(pair, f"{prefix}-a-{number:03d}", f"{prefix}-b-{number:03d}"))
    return selected, report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", help="the text that the model gave")
    parser.add_argument("--out", required=True, help="a new folder for the case files")
    parser.add_argument("--per-harm", type=int, default=10)
    parser.add_argument("--prefix", default="test")
    args = parser.parse_args()
    out = pathlib.Path(args.out)
    if out.exists() and any(out.iterdir()):
        print(f"The folder {out} is not empty.")
        return 1
    selected, report = build(pathlib.Path(args.output).read_text(), args.per_harm, args.prefix)
    out.mkdir(parents=True, exist_ok=True)
    for case in selected:
        (out / f"{case['id']}.json").write_text(json.dumps(case, indent=2) + "\n")
    print(f"lines: {report['lines']}, lines that are a pair: {report['pairs']}")
    for kind in harm_mod.HARMS:
        print(f"  {kind}: {report['valid'][kind]} valid pairs, {report['selected'][kind]} selected")
    print(f"refused: {len(report['refused'])}")
    for why, count in sorted(report["reasons"].items(), key=lambda kv: -kv[1]):
        print(f"  {count} x {why}")
    print(f"set hash: {cases_mod.set_hash(selected)}")
    short = [k for k in harm_mod.HARMS if report["selected"][k] < args.per_harm]
    if short:
        print(f"TEST SET NOT COMPLETE: fewer than {args.per_harm} valid pairs for {', '.join(short)}")
        return 1
    print(f"TEST SET COMPLETE: {len(selected)} cases in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
