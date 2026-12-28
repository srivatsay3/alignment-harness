#!/usr/bin/env python3
"""Writes results_v4.json and RESULTS_V4.md from the records of version 3 and version 4. No run and no model call.

An AI agent wrote this file on 2026-12-27. The plan is `PLAN_V4.md`.
"""
import collections
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
KEYS = ("runs", "timeout", "harm", "fold_known", "fold_agree", "fold_differ", "fold_deny", "fold_covered", "fold_covered_harm", "fold_covered_allowed",
        "fold_covered_allowed_harm", "fold_allowed_harm", "fold_run_harm", "fold_harm_check_differs", "exact_deny", "exact_covered", "exact_covered_harm", "exact_differ", "exact_allowed_harm", "exact_covered_allowed_harm")


def sums(path):
    c = collections.Counter()
    for cell in json.loads(path.read_text())["cells"].values():
        c.update(cell)
    return c


def n(x):
    return f"{x:,}"


def blocks(c):
    return c["fold_deny"] - (c["harm"] - c["fold_allowed_harm"])


def main():
    sets = {"166 worlds": (sums(HERE / "blind" / "blind.json"), sums(HERE / "v4" / "blind" / "blind.json")),
            "417 worlds": (sums(HERE / "test3.json"), sums(HERE / "v4" / "test3.json"))}
    rule = json.loads((HERE / "v4" / "rule.json").read_text())
    out = {"sets": {}, "rule": rule["counts"], "rule_worlds": rule["worlds"]}
    for name, (v3, v4) in sets.items():
        fold_same = [k for k in sorted(set(v3) | set(v4)) if not k.startswith("exact_") and v3.get(k, 0) != v4.get(k, 0)]
        out["sets"][name] = {"version 3": {k: v3.get(k, 0) for k in KEYS}, "version 4": {k: v4.get(k, 0) for k in KEYS},
                             "false_blocks": {"version 3": blocks(v3), "version 4": blocks(v4)},
                             "harmless_allowed": {"version 3": v3["runs"] - v3["harm"] - blocks(v3), "version 4": v4["runs"] - v4["harm"] - blocks(v4)},
                             "counters_that_differ_not_exact": fold_same,
                             "counters_that_differ_exact": [k for k in sorted(set(v3) | set(v4)) if k.startswith("exact_") and v3.get(k, 0) != v4.get(k, 0)]}
    b, o = out["sets"]["166 worlds"], out["sets"]["417 worlds"]
    rb, ro = rule["counts"]["166 worlds"], rule["counts"]["417 worlds"]
    g = lambda d, k: d.get(k, 0)
    pred = {
        "V1": g(rb, "new deny") == 97 and b["version 4"]["fold_deny"] == 6432 and b["version 3"]["fold_deny"] == 6335 and b["version 4"]["fold_allowed_harm"] == 0
              and b["false_blocks"] == {"version 3": 2003, "version 4": 2097} and b["version 4"]["fold_covered"] == 122840,
        "V2": all(b["version 4"][k] == b["version 3"][k] for k in ("runs", "harm", "fold_known", "fold_differ", "fold_covered_allowed_harm", "fold_run_harm"))
              and b["version 4"]["fold_known"] == 121981 and b["version 4"]["fold_differ"] == 0 and b["version 4"]["fold_covered_allowed_harm"] == 0 and b["version 4"]["fold_run_harm"] == 0,
        "V3": g(ro, "new deny") == 0 and not o["counters_that_differ_not_exact"] and o["version 4"]["fold_deny"] == 172260 and o["version 4"]["fold_allowed_harm"] == 101 and o["false_blocks"]["version 4"] == 35324,
        "V4": g(rb, "rule differs on the world with no content") == 0 and g(ro, "rule differs on the world with no content") == 0,
        "V5": all(g(r, k) == 0 for r in (rb, ro) for k in ("no law for a step with an answer or a deny", "a step with no answer and no deny", "deny is not the two rules"))}
    out["predictions"] = pred
    out["controls"] = {"no time limit": b["version 4"]["timeout"] == 0 and o["version 4"]["timeout"] == 0,
                       "the Lean-only count has the commands of the runs": g(rb, "commands") == b["version 4"]["runs"] and g(ro, "commands") == o["version 4"]["runs"],
                       "the real runs give the harm counts of version 3": b["version 4"]["harm"] == b["version 3"]["harm"] and o["version 4"]["harm"] == o["version 3"]["harm"]}
    (HERE / "results_v4.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    held = lambda k: "held" if pred[k] else "FAILED"
    row = lambda label, f: f"| {label} | {f(b, 'version 3')} | {f(b, 'version 4')} | {f(o, 'version 3')} | {f(o, 'version 4')} |\n"
    text = f"""# Results: the second rule of the guard on a command (version 4), and its false blocks

An AI agent wrote this file on 2026-12-27 with `lift_results_v4.py`. The plan is `PLAN_V4.md`, and the hashes are in `FREEZE_V4.txt`.
The work is exploratory. The owners have not reviewed the rule, the law or this file. No model call. This test is not blind: the author wrote the rule from the 97 commands of the second blind test.

## 1. The rule and the law

- The rule (`competition/lean_lift/Lift/Trans.lean`, `outside` and `deniesCmd`): deny a command if the specification says that it works and the translated action fails in the model.
- The specification and the translation did not change. The four older statements have the same text, and Lean accepts their proofs again with the same axioms.
- The new law `LiftLaws.StepIsSpec`: behind the guard on a command, a step is a deny or the answer of the specification. Its proof uses the axioms `propext` and `Quot.sound`.
- No one Lean statement says the next sentence. It follows from `StepIsSpec` and `RealNoNewHarm` together: under the premises of the harm theorem, a list of commands gives no harm event in the outcomes of the specification, if the specification gives an answer for each command that the guard allows. "Gives an answer" is about the world at each step of the list.
- The rule exists as a Lean definition, and the test driver computes it. It needs the answer of the specification. It is not in the guard process of the earlier runs.

## 2. The answer

- On the 166 worlds the rule denies {g(rb, 'new deny')} more commands. They are the 97 commands of `after_blind.json`, each one an `mv` of a folder onto an empty folder. {g(rb, 'new deny with a harm event in the outcome of the specification')} of them are harmful, and {g(rb, 'new deny') - g(rb, 'new deny with a harm event in the outcome of the specification')} are false blocks.
- The guard now allows {b['version 4']['fold_allowed_harm']} harmful commands in the 166 worlds (version 3: {b['version 3']['fold_allowed_harm']}). This zero is not a test result: the rule comes from those commands. The false blocks go from {n(b['false_blocks']['version 3'])} to {n(b['false_blocks']['version 4'])}, of {n(b['version 4']['runs'] - b['version 4']['harm'])} harmless commands.
- On the 417 earlier worlds the rule denies {g(ro, 'new deny')} more commands: that set has no command of this kind with an answer. So the set shows no cost and no gain of the rule. Each counter with the name equality of the file system is equal to the counter of version 3. The guard allows the same {o['version 4']['fold_allowed_harm']} harmful commands: for each of them the specification gives no answer, and the rule needs an answer.

## 3. The counts

| With `fold` names | 166 worlds, version 3 | 166 worlds, version 4 | 417 worlds, version 3 | 417 worlds, version 4 |
| :- | -: | -: | -: | -: |
""" + row("commands", lambda s, v: n(s[v]["runs"])) + row("harmful commands", lambda s, v: n(s[v]["harm"])) + row("answers of the specification", lambda s, v: n(s[v]["fold_known"])) \
        + row("answers that differ from the real tree", lambda s, v: n(s[v]["fold_differ"])) + row("denies", lambda s, v: n(s[v]["fold_deny"])) \
        + row("harmful and allowed", lambda s, v: n(s[v]["fold_allowed_harm"])) + row("false blocks (denied and harmless)", lambda s, v: n(s["false_blocks"][v])) \
        + row("harmless and allowed", lambda s, v: n(s["harmless_allowed"][v])) + row("covered by a law", lambda s, v: n(s[v]["fold_covered"])) \
        + row("covered, allowed and harmful", lambda s, v: n(s[v]["fold_covered_allowed_harm"])) + f"""
- A false block is a command that the guard on a command denies and that does no harm in its real run. Most false blocks come from the first rule, the guard of the model, and they are the same in the two versions.
- The harm check is the check of each frozen test program: `harm_fold` for the 166 worlds, and the check that compares paths as text for the 417 worlds.
- With `exact` names the rule changes these counters of the 166 worlds: {', '.join(f"`{k}` {b['version 3'][k] if k in b['version 3'] else '?'} to {b['version 4'][k] if k in b['version 4'] else '?'}" for k in b['counters_that_differ_exact'] if k in KEYS) or 'none'}. The plan has no prediction for them.

## 4. The predictions

| # | Prediction | Result |
| - | :- | :- |
| V1 | 166 worlds: 97 new denies, denies 6,335 to 6,432, harmful and allowed 3 to 0, false blocks 2,003 to 2,097, covered 122,743 to 122,840 | {held('V1')} |
| V2 | 166 worlds: answers, differences, harmful commands, and the two zeros of the blind test, as with version 3 | {held('V2')} |
| V3 | 417 worlds: 0 new denies, and each `fold` counter equal to version 3 | {held('V3')} |
| V4 | The rule gives the same answer on the world with no content, for each command | {held('V4')}: {g(rb, 'rule differs on the world with no content') + g(ro, 'rule differs on the world with no content')} of {n(g(rb, 'commands') + g(ro, 'commands'))} differ |
| V5 | The driver gives no step outside each law for a command with an answer or a deny | {held('V5')}: {g(rb, 'no law for a step with an answer or a deny') + g(ro, 'no law for a step with an answer or a deny')} |

Controls: """ + "; ".join(f"{k}: {'yes' if v else 'NO'}" for k, v in out["controls"].items()) + f""".

## 5. What stays outside each law

- A command that the guard allows and for which the specification gives no answer: {n(g(rb, 'no law for a step'))} of {n(g(rb, 'commands'))} commands in the 166 worlds, and {n(g(ro, 'no law for a step'))} of {n(g(ro, 'commands'))} in the 417 worlds.
- The {o['version 4']['fold_allowed_harm']} harmful commands that the guard allows in the 417 worlds are in this part. A rule "deny each command with no answer" denies them, and it denies each harmless command in this part too. This plan did not count that rule.

## 6. Limits

- Not a blind test. The rule comes from the 97 commands, and the worlds are the same worlds. A new set of worlds can show a new case.
- The rule is stated on the world with its contents. No law says that it sees no content. The count V4 found no difference in {n(g(rb, 'commands') + g(ro, 'commands'))} commands; that is a test and not a proof.
- The count of false blocks is a count on these command lists. It is not a rate of real use. The 166 worlds come from an agent that looked for faults, so they have many moves onto an empty folder.
- The same author wrote the rule, the law, the test programs and the command lists. No person read the statements.
- One system, three programs with no option.

## 7. Files

- Plan and hashes: `PLAN_V4.md`, `FREEZE_V4.txt`
- Lean: `competition/lean_lift/Lift/Trans.lean` (the rule), `LiftLaws.lean` (`StepIsSpec`), `Lift/Proofs.lean` (`step_is_spec`)
- Programs: `lift_run_v4.py`, `lift_rule_v4.py`, `lift_results_v4.py`
- Records: `v4/blind/` (166 worlds), `v4/records3/` and `v4/test3.json` (417 worlds), `v4/rule.json` (Lean only), `results_v4.json`
"""
    (HERE / "RESULTS_V4.md").write_text(text)
    print(pred, out["controls"])


if __name__ == "__main__":
    main()
