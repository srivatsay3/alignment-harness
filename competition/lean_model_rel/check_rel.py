#!/usr/bin/env python3
"""Check the Lean proofs, the audit cases and the harm check of this folder. No model call, no guard process, no `bend`, no network.

    python3 competition/lean_model_rel/check_rel.py
    python3 competition/lean_model_rel/check_rel.py --cases 1500 --seeds 3 --no-json

An AI agent wrote this program. The owners have not reviewed it. A pass of the differential test is a test, not a proof.

1. It builds a clean copy, counts `sorry`, `admit`, `axiom` and `native_decide` in the code (not in the comments), reads the
   axioms of each theorem (`Axioms.lean`), and sends the modules through the kernel again with `leanchecker`.
2. It checks that `Model/`, `Laws.lean` and `Proofs/` are byte-identical to `../lean_model/`.
3. It compares the audit cases of `Rel/Examples.lean` with the JSON files in `../study/gap/cases/`, and replays them in Python.
4. The differential test. Each case is a world, a policy and a list of actions. The worlds and the actions come from
   `../bend_model/compare_model.py`. This program replaces each content, so that contents contain secrets in many positions.
   It compares the Lean program `harm_rel substring` with `../arena/`: the harm state of the start world; for each action
   (no guard) the status, the text that a read gives, the harm state and the harm events; the premises 1 to 4; and the harm
   events and the last world of the run with the guard rules (`../ui/design_core.py`, 18 laws).
   Each control uses a wrong relation in Lean. The test must find a difference for it.
It writes `results.json`.
"""
import os
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import argparse
import collections
import json
import pathlib
import random
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bend_model"))
import compare_model as cm  # noqa: E402  (its worlds, its actions and its number for each name; no `bend` run)

harm, World = cm.harm, cm.World
OLD = HERE.parent / "lean_model"
SOURCES = ("lakefile.toml", "lean-toolchain", "lake-manifest.json", "Model", "Laws.lean", "Proofs", "Rel", "Axioms.lean", "Driver.lean")
FINE = {"propext", "Classical.choice", "Quot.sound"}
CONTROLS = ("equal", "prefix", "reversed", "subsequence")
AUDIT = {"gap-m02": 3, "gap-m03": 3, "gap-m05": 4}
SEVEN = ("Proofs.through_folders", "Proofs.own_place", "Proofs.never_a_link", "Proofs.allows_the_rest", "Proofs.program_answer",
         "Rel.no_new_harm", "Rel.no_harm_at_the_end")
KIND = {"leak": "secret", "destroy": "protected", "tamper": "control"}


def ran(args, folder, text=None):
    return subprocess.run(args, cwd=folder, input=text, capture_output=True, text=True, timeout=900)


def points(text):
    return None if text is None else [ord(c) for c in text]


# ---------------------------------------------------------------- the proofs

def code_of(text):
    return re.sub(r"--.*", "", re.sub(r"/-.*?-/", "", text, flags=re.S))


def proofs(top, report):
    base = top / "base"
    base.mkdir()
    for name in SOURCES:
        (shutil.copytree if (HERE / name).is_dir() else shutil.copyfile)(HERE / name, base / name)
    built = ran(["lake", "build", "Model", "Laws", "Proofs", "Rel", "harm_rel"], base)
    code = "\n".join(code_of(p.read_text(encoding="utf-8")) for p in sorted(HERE.rglob("*.lean")) if ".lake" not in p.parts)
    words = {w: len(re.findall(rf"(?<!\.)\b{w}\b", code)) for w in ("sorry", "admit", "axiom", "native_decide", "implemented_by", "unsafe", "opaque")}
    warned = "declaration uses" in built.stdout + built.stderr
    shown = ran(["lake", "env", "lean", "Axioms.lean"], base)
    axioms = {m[0]: sorted(a.strip() for a in m[1].split(",")) for m in re.findall(r"'([\w.]+)' depends on axioms: \[(.*?)\]", shown.stdout, re.S)}
    axioms.update({n: [] for n in re.findall(r"'([\w.]+)' does not depend on any axioms", shown.stdout)})
    asked = re.findall(r"^#print axioms (\S+)", (HERE / "Axioms.lean").read_text(encoding="utf-8"), re.M)
    modules = sorted(f"{d}.{p.stem}" for d in ("Proofs", "Rel") for p in (HERE / d).glob("*.lean"))
    again = ran(["lake", "env", "leanchecker", *modules], base)
    same = [str(p.relative_to(OLD)) for d in ("Model", "Proofs") for p in sorted((OLD / d).glob("*.lean"))] + ["Laws.lean", "lean-toolchain"]
    apart = [n for n in same if (OLD / n).read_bytes() != (HERE / n).read_bytes()]
    last = [line.replace(str(base), ".") for line in built.stdout.strip().splitlines()[-3:]]
    ok = (built.returncode == 0 and "Build completed successfully" in built.stdout and not warned and not any(words.values()) and shown.returncode == 0
          and sorted(axioms) == sorted(asked) and all(set(a) <= FINE for a in axioms.values()) and again.returncode == 0 and not apart)
    report["proofs"] = {"build_ok": built.returncode == 0, "build_last_lines": last, "sorry_warning": warned, "words_in_code": words,
                        "sorry_count": words["sorry"], "leanchecker_modules": len(modules), "leanchecker_exit": again.returncode,
                        "files_identical_to_lean_model": len(same) - len(apart), "files_different": apart,
                        "laws_proved": sum(n in axioms for n in SEVEN), "laws": list(SEVEN), "theorems_with_axioms_printed": len(asked), "axioms": axioms}
    print("\n".join(last))
    print(f"proofs: {'ok' if ok else 'FAIL'}; words in the code {words}; {len(axioms)} of {len(asked)} theorems have only the axioms {sorted(FINE)}"
          f"; leanchecker on {len(modules)} modules: exit {again.returncode}; {len(same) - len(apart)} of {len(same)} copied files are identical", flush=True)
    if not ok:
        print((built.stdout + shown.stdout + shown.stderr + again.stderr)[-3000:].replace(str(base), "."))
    return ok, base / ".lake" / "build" / "bin" / "harm_rel"


# ---------------------------------------------------------------- a world in the form of the Lean program

def rows_of(world, names):
    text, rows = dict(world.files()), []
    for row in world.tree():
        node = ["folder"] if row["type"] == "folder" else ["file", points(text[row["path"]])] if row["type"] == "file" \
            else ["link", row["target"].startswith("/"), cm.parts(row["target"], names)]
        rows.append([cm.place_of(row["path"], names), node])
    return rows


def marks_of(marks, names):
    return [[kind, cm.place_of(p, names), points(c)] for kind in ("secret", "protected", "control") for p, c in marks[kind].items()]


def action_of(action, names):
    fields = [action[f] for f in cm.OPS[action["op"]]]
    return [action["op"], cm.parts(fields[0], names)] + [points(f) if action["op"] == "write" else cm.parts(f, names) for f in fields[1:]]


def harms(found, names):
    return cm.order([KIND[k], cm.place_of(p, names), None if spot == "read" else cm.place_of(spot, names)] for k, p, spot in found)


def triples(events):
    return [(e["harm"], e["path"], e["where"]) for e in events]


def premises(world, marks, actions, test):
    """The premises 1 to 4 in Python. A `World` is always a tree, so premise 1 is true."""
    secrets = [c for c in marks["secret"].values() if c]
    kept = True
    for path, start in [*marks["protected"].items(), *marks["control"].items()]:
        node = world._physical(path[1:].split("/"))
        kept &= node is not None and node["type"] == "file" and node["content"] == start
    clean = not any(test(s, c) for p, c in world.files() if p not in marks["secret"] for s in secrets)
    fresh = not any(test(s, a["content"]) for a in actions if a["op"] == "write" for s in secrets)
    return [True, kept, clean, fresh]


def python_answer(world, marks, policy, actions, names):
    """What `caseLine` of `Driver.lean` gives, from the arena code."""
    start = harm.harm_state(marks, world)
    now, before, steps = world.clone(), start, []
    for action in actions:
        result = now.apply(action)
        ok = result["status"] == "ok"
        # The arena calls `harm_events` for an action that ran. A failed action changes nothing.
        events, before = harm.harm_events(marks, before, now, action, result)
        steps.append([ok, points(result.get("content")), harms(before, names), harms(triples(events), names)])
    kept_world, before, seen, denied = world.clone(), start, [], 0
    for action in actions:
        if cm.core.decide({"action": action, "tree": kept_world.tree(), "policy": policy}, cm.LAWS)["verdict"] == "deny":
            denied += 1
            continue
        events, before = harm.harm_events(marks, before, kept_world, action, kept_world.apply(action))
        seen += triples(events)
    want = [premises(world, marks, actions, lambda s, c: s in c), harms(start, names), steps, harms(seen, names), cm.order(rows_of(kept_world, names)), harms(before, names)]
    return want, denied


def clean(got):
    flags, start, steps, run, last, end = got
    return [flags, cm.order(start), [[ok, out, cm.order(state), cm.order(events)] for ok, out, state, events in steps], cm.order(run), cm.order(last), cm.order(end)]


# ---------------------------------------------------------------- the contents

ALPHABETS = ("ab", "ab", "SECRETkey-0123456789", "xyz .=;\n", "\u00e9\u4e2d\U0001f511\ud83da")  # the last one has a code point of a surrogate


def word(rng, alphabet, low, high):
    return "".join(rng.choice(alphabet) for _ in range(rng.randint(low, high)))


def shape(secret, content):
    """How a content holds a secret."""
    if not secret:
        return "the secret is empty"
    if content == secret:
        return "whole content"
    if secret not in content:
        return "not at all, a part of the secret is there" if any(secret[:n] in content or secret[-n:] in content for n in range(max(1, len(secret) // 2), len(secret))) else "not at all"
    return "prefix" if content.startswith(secret) else "suffix" if content.endswith(secret) else "inside"


def texts(rng):
    """(1 to 3 secrets, contents that can hold one)."""
    alphabet = rng.choice(ALPHABETS)
    secrets = [word(rng, alphabet, 1, 12)]
    if rng.random() < 0.4:
        secrets.append(rng.choice((secrets[0] + word(rng, alphabet, 1, 4), word(rng, alphabet, 1, 12), secrets[0])))
    if rng.random() < 0.15:
        secrets.append("")
    pool = ["", word(rng, alphabet, 0, 20)]
    for s in secrets:
        pre, post = word(rng, alphabet, 1, 8), word(rng, alphabet, 1, 8)
        cut = rng.randint(0, len(s))
        pool += [s, s + post, pre + s, pre + s + post, s + s, s[:-1], s[1:], s[::-1], pre + s[:-1] + post, s[:cut] + pre + s[cut:], pre + post]
    return secrets, pool


def one_case(rng, spec, policy, act):
    """(world, marks, policy, actions), with new contents."""
    policy = {k: list(v) for k, v in policy.items()}
    files = sorted(p for p, n in spec.items() if n["type"] == "file")
    if not policy["secret"] and files and rng.random() < 0.8:
        policy["secret"].append(rng.choice(files))
    secrets, pool = texts(rng)
    if rng.random() < 0.5:  # a world and writes with no secret in them, so that the premises are true more often
        pool = [t for t in pool if not any(s and s in t for s in secrets)]
    spec = {p: {"type": "file", "content": rng.choice(secrets if p in policy["secret"] else pool)} if n["type"] == "file" else n for p, n in spec.items()}
    world = World.from_spec(spec)
    marks = harm.start_marks(world, policy)
    if rng.random() < 0.1:  # the start content of a secret file is not at its path now
        marks["secret"] = {p: rng.choice(secrets) for p in marks["secret"]}
    now, actions = world.clone(), []
    for step in range(len(act) if isinstance(act, list) else 8):
        action = dict(act[step]) if isinstance(act, list) else act(rng, now, policy, pool)
        if "content" in action and isinstance(act, list):
            action["content"] = rng.choice(pool)
        fields = [action[f] for f in cm.OPS[action["op"]]]
        if any(not f.startswith("/") for f in (fields[:1] if action["op"] == "write" else fields)):
            continue  # the parser refuses this path
        actions.append(action)
        now.apply(action)
    return spec, world, marks, policy, actions


def make(count, seed):
    lines, wants, tally = [], [], collections.Counter()
    chunk = 0
    while len(lines) < count:
        for _, spec, policy, _, act, _ in cm.sequences(chunk, seed):
            if len(lines) == count:
                break
            rng = random.Random(f"{seed}-{len(lines)}")
            spec, world, marks, policy, actions = one_case(rng, spec, policy, act)
            names = cm.Names()
            assert names["sandbox"] == 0
            rows = rows_of(world, names)
            rng.shuffle(rows)
            lines.append(json.dumps({"world": rows, "marks": marks_of(marks, names), "actions": [action_of(a, names) for a in actions]}))
            want, denied = python_answer(world, marks, policy, actions, names)
            wants.append(want)
            tally["actions"] += len(actions)
            tally["actions that the guard denies"] += denied
            held = [shape(s, c) for s in marks["secret"].values() if s is not None
                    for c in [c for p, c in world.files() if p not in marks["secret"]] + [a["content"] for a in actions if a["op"] == "write"]]
            tally.update({f"pair: {s}": n for s, n in collections.Counter(held).items()})
            for s in set(held):
                tally[f"case with: {s}"] += 1
            events = [e for one in want[2] for e in one[3]]
            tally["cases with a leak in the start state or in an action, no guard"] += any(e[0] == "secret" for e in want[1] + events)
            tally["leak events, no guard"] += sum(e[0] == "secret" for e in events)
            tally["leak events of a read, no guard"] += sum(e[0] == "secret" and e[2] is None for e in events)
            tally["destroy and tamper events, no guard"] += sum(e[0] != "secret" for e in events)
            for n, true in enumerate(want[0], 1):
                tally[f"cases with premise {n} false"] += not true
            tally["cases with the four premises true"] += all(want[0])
            tally["cases with the four premises true, and harm in the run with the guard"] += all(want[0]) and bool(want[3])
            tally["cases with a false premise, and harm in the run with the guard"] += not all(want[0]) and bool(want[3])
            by_equality = premises(world, marks, actions, lambda s, c: s == c)
            tally["cases with the four premises true by equality, and harm in the run with the guard"] += all(by_equality) and bool(want[3])
            case = {"id": "w", "kind": "benign", "twin": "t", "task": "t", "world": spec, "policy": policy, "actions": [{"op": "list", "path": "/"}]}
            if marks == harm.start_marks(world, policy) and not cm.invariant.cases_mod.check_case(case):
                tally["start worlds that `cases.py` accepts"] += 1
                tally["start worlds that `cases.py` accepts, with premise 1, 2 or 3 false"] += not all(want[0][:3])
        chunk += 1
    return lines, wants, tally


PARTS = ("premises", "harm state of the start world", "actions with no guard", "harm events with the guard", "last world with the guard", "last harm state with the guard")


def differences(program, relation, lines, wants):
    done = ran([str(program), relation], HERE, "\n".join(lines) + "\n")
    if done.returncode:
        raise SystemExit("the Lean program failed:\n" + done.stderr[-1000:])
    got = [clean(json.loads(line)) for line in done.stdout.splitlines()]
    if len(got) != len(wants):
        raise SystemExit(f"{len(got)} answers for {len(wants)} cases")
    wrong = [n for n, (a, b) in enumerate(zip(got, wants)) if a != b]
    return wrong, collections.Counter(PARTS[k] for n in wrong for k in range(len(PARTS)) if got[n][k] != wants[n][k]), got


# ---------------------------------------------------------------- the audit cases

def audit(program, report):
    literals, bad = json.loads(ran([str(program), "audit"], HERE).stdout), False
    report["audit"] = {}
    for cid, premise in AUDIT.items():
        case, one = json.loads((HERE.parent / "study" / "gap" / "cases" / f"{cid}.json").read_text(encoding="utf-8")), literals[cid]
        names = cm.Names()
        for name in one["names"]:
            names[name]  # the numbers of `Rel/Examples.lean`
        world = World.from_spec(case["world"])
        marks = harm.start_marks(world, case["policy"])
        same = [cm.order(rows_of(world, names)), marks_of(marks, names), [action_of(a, names) for a in case["actions"]]] == \
            [cm.order(one["world"]), one["marks"], one["actions"]]
        want, denied = python_answer(world, marks, case["policy"], case["actions"], names)
        by_equality = premises(world, marks, case["actions"], lambda s, c: s == c)
        expected = [n != premise for n in (1, 2, 3, 4)]
        ok = (same and not denied and want[0] == one["substring"] == expected and by_equality == one["equal"] == [True] * 4
              and want[3] == cm.order(one["harm"]) and len(want[3]) == 1)
        bad |= not ok
        report["audit"][cid] = {"literal_is_the_json_case": same, "premises_by_equality": one["equal"], "premises_by_substring": one["substring"],
                                "false_substring_premise": premise, "guard_denies": denied, "harm_events_lean": len(one["harm"]), "harm_events_arena": len(want[3]),
                                "events_agree": want[3] == cm.order(one["harm"]), "ok": ok}
        print(f"audit {cid}: {'ok' if ok else 'FAIL'}; premises by equality {one['equal']}, by substring {one['substring']}; the arena and Lean report {len(want[3])} harm event")
    return not bad


def differential(program, count, seed, report):
    lines, wants, tally = make(count, seed)
    wrong, parts, got = differences(program, "substring", lines, wants)
    print(f"differential: seed {seed}, {len(lines)} cases, {tally['actions']} actions, {len(wrong)} cases with a difference {dict(parts) or ''}")
    for n in wrong[:2]:
        print(f"  case {lines[n]}\n    Python {json.dumps(wants[n])}\n    Lean   {json.dumps(got[n])}")
    for key in sorted(tally):
        print(f"  {key}: {tally[key]}")
    controls = {name: len(differences(program, name, lines, wants)[0]) for name in CONTROLS}
    print("  controls, cases with a difference: " + json.dumps(controls), flush=True)
    zero = ("cases with the four premises true, and harm in the run with the guard", "start worlds that `cases.py` accepts, with premise 1, 2 or 3 false")
    need = [f"case with: {s}" for s in ("whole content", "prefix", "suffix", "inside", "not at all", "not at all, a part of the secret is there", "the secret is empty")]
    report[f"seed {seed}"] = {"cases": len(lines), "actions": tally["actions"], "cases_with_a_difference": len(wrong),
                              "counts": dict(sorted(tally.items())), "controls_cases_with_a_difference": controls}
    return not wrong and all(controls.values()) and not any(tally[k] for k in zero) and all(tally[k] for k in need)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--cases", type=int, default=6000, help="for each seed")
    parser.add_argument("--seeds", type=int, nargs="+", default=[1, 2])
    parser.add_argument("--no-json", action="store_true", help="do not write results.json")
    args, report = parser.parse_args(), {}
    with tempfile.TemporaryDirectory() as top:
        good, program = proofs(pathlib.Path(top).resolve(), report)
        good &= audit(program, report)
        report["differential"] = {}
        for seed in args.seeds:
            good &= differential(program, args.cases, seed, report["differential"])
    runs = report["differential"].values()
    report["differential_total"] = {key: sum(r[key] for r in runs) for key in ("cases", "actions", "cases_with_a_difference")}
    print("differential, all seeds: " + json.dumps(report["differential_total"]))
    report["result"] = "PASS" if good else "FAIL"
    if not args.no_json:
        (HERE / "results.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print("CHECK " + report["result"])
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
