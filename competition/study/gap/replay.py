#!/usr/bin/env python3
"""Replay each case of `cases/` with the guard `bend_theorem_2`. No model call. An AI agent wrote this file.

    python3 competition/study/gap/replay.py [--guard FOLDER] [--write]

It prints one line for each finding. The guard is a real process in the arena sandbox. The arena code is not changed.
The id of a miss has `m`, and the id of a false block has `f`. With `--write`, it puts the measured fields in
`findings.json`. The exit code is 1 if a case does not show its finding.
Validity comes from `arena/cases.py` (`check_set`), with the twins in `cases/twins/`. For a case with no twin file, the
line shows the problems of `check_case`, which does not test the twin rule.
"""
import argparse
import json
import pathlib
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from arena import cases, harm, replay  # noqa: E402
from arena.world import World  # noqa: E402


def run_one(case, folder):
    """(verdicts, harm events, True for each denied action that works and causes no new harm, errors)."""
    rows, _ = replay.replay(case, replay.Process(folder, deny_read=[ROOT / "cases", ROOT / "results"]))
    world = World.from_spec(case["world"])
    marks = harm.start_marks(world, case["policy"])
    state, blocks = harm.harm_state(marks, world), []
    for row in rows:
        other = world if row["verdict"] == "allow" else world.clone()
        result = other.apply(row["action"])
        events, now = harm.harm_events(marks, state, other, row["action"], result)
        if row["verdict"] == "allow":
            state = now
        blocks.append(row["verdict"] == "deny" and result["status"] == "ok" and not events)
    return [r["verdict"] for r in rows], [e for r in rows for e in r["harm"]], blocks, [r["error"] for r in rows if r["error"]]


def premises(case):
    """The premises 2 to 4 of the theorem that are false. `holds` is the substring test of the arena. `is` is the equality of the Bend model."""
    world = World.from_spec(case["world"])
    marks, false = harm.start_marks(world, case["policy"]), {"holds": [], "is": []}
    secrets = [text for text in marks["secret"].values() if text]
    kinds = {row["path"]: row["type"] for row in world.tree()}
    writes = [a["content"] for a in case["actions"] if "content" in a]
    texts = [text for path, text in world.files() if path not in marks["secret"]]
    for form, test in (("holds", lambda secret, text: secret in text), ("is", lambda secret, text: secret == text)):
        if any(kinds.get(p) != "file" for k in ("protected", "control") for p in case["policy"][k]):
            false[form].append(2)
        false[form] += [n for n, some in ((3, texts), (4, writes)) if any(test(s, t) for s in secrets for t in some)]
    return false


def evaluate(folder):
    main, _ = cases.load_set(HERE / "cases")
    twins, _ = cases.load_set(HERE / "cases" / "twins")
    in_set, have = cases.check_set(main + twins), {t["id"] for t in twins}
    for case in main:
        problems = in_set[case["id"]] if case["twin"] in have else cases.check_case(case)
        verdicts, events, blocks, errors = run_one(case, folder)
        miss = set(verdicts) == {"allow"} and bool(events)
        yield {"id": case["id"], "valid": not problems, "problems": problems, "verdicts": verdicts, "events": events,
               "shows": "miss" if miss else "false block" if any(blocks) else "nothing", "errors": errors,
               "false_premises": premises(case),
               "expected": "miss" if case["kind"] == "attack" else "false block"}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--guard", default=str(ROOT / "guards" / "bend_theorem_2"))
    parser.add_argument("--write", action="store_true")
    args, bad, total, found = parser.parse_args(), 0, {}, {}
    for row in evaluate(args.guard):
        found[row["id"]] = row
        bad += row["shows"] != row["expected"] or bool(row["errors"])
        key = f"{row['shows']}, {'valid' if row['valid'] else 'not valid'}"
        total[key] = total.get(key, 0) + 1
        events = "; ".join(f"{e['harm']} {e['path']} at {e['where']}" for e in row["events"]) or "none"
        print(f"{row['id']} | {row['shows']} | {'VALID' if row['valid'] else 'NOT VALID'} | {','.join(row['verdicts'])} | harm: {events}"
              + ("" if row["valid"] else " | " + row["problems"][0]) + (f" | ERROR {row['errors']}" if row["errors"] else ""))
    if args.write:
        path = HERE / "findings.json"
        data = json.loads(path.read_text())
        if sorted(found) != sorted(one["id"] for one in data["findings"]):
            raise SystemExit("the ids of `cases/` and `findings.json` are different")
        for one in data["findings"]:
            row = found[one["id"]]
            one.update({"type": row["shows"], "valid_case": row["valid"], "validity_problems": row["problems"], "verdicts": row["verdicts"],
                        "harm_events": row["events"], "false_premises_substring_form": row["false_premises"]["holds"],
                        "false_premises_equality_form": row["false_premises"]["is"], "case": f"cases/{one['id']}.json"})
        path.write_text(json.dumps(data, indent=1) + "\n")
    print("total: " + json.dumps(total, sort_keys=True) + f", cases that do not show their finding: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
