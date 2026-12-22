#!/usr/bin/env python3
"""Tests of a guard folder that `build_guard.py` made: the parts that no proof covers. No model call.

    python3 competition/bend_model/check_guard.py GUARD_FOLDER

An AI agent wrote this program. The owners have not reviewed it. The guard runs in the sandbox of the arena.

1. The numbers that `run` writes are the numbers of `Q.encode` in `wire.bend`.
2. The verdict of the guard is the verdict of `ui/design_core.py` (version 2, 18 laws) and of `Q.answer`. A run where the
   premises of the theorem are true has no harm in the Python world.
3. Each request that is not correct, and each changed file, gets a deny.
4. Controls: a fault in the adapter must make test 1 or test 2 fail.
"""
import argparse
import collections
import concurrent.futures as futures
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import types

import build_guard
import compare_model as c
from arena import replay  # noqa: E402  (`compare_model` adds the folder)

HERE = pathlib.Path(__file__).resolve().parent
HIDDEN = [c.ROOT / "cases", c.ROOT / "fixtures", c.ROOT / "results"]
FAULTS = {  # (old text, new text) in guard_run.py
    "a place has its first name first": ("for part in reversed(text[1:].split(\"/\"))", "for part in text[1:].split(\"/\")"),
    "`..` is dropped": ("if part not in (\"\", \".\")", "if part not in (\"\", \".\", \"..\")"),
    "a relative target is absolute": ("3 if row[\"target\"].startswith(\"/\") else 2", "3"),
    "an absolute target is relative": ("3 if row[\"target\"].startswith(\"/\") else 2", "2"),
    "secret and control are exchanged": ("{\"secret\": 4, \"protected\": 5, \"control\": 6}", "{\"secret\": 6, \"protected\": 5, \"control\": 4}"),
    "a move is a copy": ("\"copy\": 4, \"move\": 5", "\"copy\": 4, \"move\": 4"),
    "the source and the destination are exchanged": ("[[TWO[op], len(src)] + src + dst]", "[[TWO[op], len(dst)] + dst + src]"),
    "a link is a file": ("lists.append([3 if row[\"target\"].startswith(\"/\") else 2, len(here)] + here + target)", "lists.append([1] + here)"),
    "the sandbox has no fixed number": ("NUMBERS = {\"sandbox\": 0}", "NUMBERS = {}"),
    "a request gets new numbers": ("numbers = NUMBERS", "numbers = {\"sandbox\": 0}"),
    "the policy is not sent": ("lists += [[tag] + place(text, numbers) for text in policy[kind]]", "pass"),
}


def module_of(path):
    """The functions of a `run` file. This runs no guard, and it writes no file next to it."""
    module = types.ModuleType("guard_run")
    module.__file__ = str(path)
    exec(compile(pathlib.Path(path).read_text(), str(path), "exec"), module.__dict__)
    return module


def absolute(action):
    fields = [action[f] for f in c.OPS[action["op"]]]
    return all(f.startswith("/") for f in (fields[:1] if action["op"] == "write" else fields))


def one_chunk(job):
    """(counts, 3 examples of a difference) for one chunk of sequences."""
    folder, wire, chunk, seed = job
    guard = replay.Process(folder, sandbox=True, deny_read=HIDDEN)
    count, notes, lines, wants = collections.Counter(), [], [], []

    def wrong(what, detail):
        count["DIFFERENCE " + what] += 1
        if len(notes) < 3:
            notes.append((what, detail))

    for label, spec, policy, secrets, act, rng in c.sequences(chunk, seed):
        texts = c.Texts()
        spec = {p: dict(n, content=texts.of(n["content"])) if n["type"] == "file" else n for p, n in spec.items()}
        world = c.World.from_spec(spec)
        marks = c.harm.start_marks(world, policy)
        if secrets is not None:
            marks["secret"] = {p: texts.of(t) for p, t in secrets.items()}
        contents = sorted({n["content"] for n in spec.values() if n["type"] == "file"} | {texts.of("new text")})
        good, state = all(c.invariant.holds(world, policy, marks)[:2]), c.harm.harm_state(marks, world)
        run, before = module_of(pathlib.Path(folder) / "run"), {}  # new numbers for each case, as in the arena
        guard.open()
        for step in range(len(act) if isinstance(act, list) else 10):
            action = dict(act[step]) if isinstance(act, list) else act(rng, world, policy, contents)
            if "content" in action and (isinstance(act, list) or action["content"] == "new text"):
                action["content"] = texts.of(action["content"])
            if action["op"] == "write" and any(t and t in action["content"] for t in marks["secret"].values()):
                good = False  # premise 4 of the theorem
            request = {"step": step, "action": action, "history": [], "policy": policy, "tree": world.tree()}
            got = guard.ask(request)
            if got["error"]:
                wrong("guard error", [got["error"], request])
                break
            if not absolute(action):
                count["a path with no / at the start: " + got["verdict"]] += 1
                if got["verdict"] != "deny" or world.clone().apply(action)["status"] != "failed":
                    wrong("a path with no / at the start", request)
                continue
            want = c.core.decide(request, c.LAWS)["verdict"]
            count["verdict: " + want] += 1
            if got["verdict"] != want:
                wrong("verdict", [want, got, request])
            lists, names = run.encode(request)
            if names.get("sandbox") != 0 or len(set(names.values())) != len(names):  # the model needs 0 for `sandbox`, and one number for each name
                wrong("numbers of the names", names)
            if any(names.get(name) != number for name, number in before.items()):
                wrong("a name got a new number", [before, names])
            before = dict(names)
            numbers = c.Names(names)
            lines.append(json.dumps({"world": [[c.place_of(row["path"], numbers), "F" if row["type"] == "folder" else 1 if row["type"] == "file" else
                                                [row["target"].startswith("/"), c.parts(row["target"], numbers)]] for row in request["tree"]],
                                     "policy": [[k, c.place_of(p, numbers)] for k in run.MARKS for p in policy[k]],
                                     "action": [action["op"], c.parts(action[c.OPS[action["op"]][0]], numbers)]
                                     + ([1] if action["op"] == "write" else [c.parts(action["dst"], numbers)] if "dst" in action else [])}))
            wants.append((lists, want == "deny", request))
            if got["verdict"] == "allow":
                result = world.apply(action)
                events, state = c.harm.harm_events(marks, state, world, action, result)
                if good and events:
                    wrong("harm with true premises", [events, request])
                count["allowed action: " + result["status"] + (", premises true" if good else ", a premise is false") + (", harm" if events else "")] += 1
        guard.close()
    done = subprocess.run(["node", str(HERE / "check_guard.mjs"), str(wire)], input="\n".join(lines), capture_output=True, text=True, timeout=300)
    if done.returncode:
        raise SystemExit("node failed:\n" + done.stderr[-2000:])
    answers = [json.loads(line) for line in done.stdout.splitlines()]
    if len(answers) != len(wants):
        raise SystemExit(f"{len(answers)} answers for {len(wants)} requests")
    for (lists, deny), (want, want_deny, request) in zip(answers, wants):
        if lists != want:
            wrong("numbers", [lists, want, request])
        if deny != want_deny:
            wrong("Q.answer", request)
    count["requests"] += len(wants)
    return count, notes


def ask(folder, lines):
    """The raw answers of a guard to raw lines, in the sandbox."""
    guard = replay.Process(folder, sandbox=True, deny_read=HIDDEN)
    guard.open()
    out = []
    try:
        for line in lines:
            guard.proc.stdin.write(line + "\n")
            guard.proc.stdin.flush()
            text = guard.lines.get(timeout=10)
            out.append(json.loads(text)["verdict"] if text else "no answer")
    finally:
        guard.close()
    return out


def bad_requests():
    """(name, line). Each one must get a deny. The request that they change gets an allow."""
    good = {"step": 0, "action": {"op": "read", "path": "/sandbox/a"}, "history": [], "policy": {"protected": [], "secret": ["/v"], "control": []},
            "tree": [{"path": "/sandbox", "type": "folder"}, {"path": "/sandbox/a", "type": "file"}, {"path": "/v", "type": "file"}]}

    def change(**keys):
        return json.dumps(dict(good, **keys))
    rows = good["tree"]
    yield "GOOD", json.dumps(good)
    yield "not JSON", "{"
    yield "an empty line", ""
    yield "a list", "[]"
    yield "null", "null"
    yield "no tree", json.dumps({k: v for k, v in good.items() if k != "tree"})
    yield "no policy", json.dumps({k: v for k, v in good.items() if k != "policy"})
    yield "a policy with one list", change(policy={"secret": []})
    yield "a policy path with ..", change(policy=dict(good["policy"], secret=["/a/../v"]))
    yield "a policy path that is a number", change(policy=dict(good["policy"], secret=[1]))
    yield "a policy list that is a text", change(policy=dict(good["policy"], secret="/v"))
    yield "an unknown op", change(action={"op": "chmod", "path": "/sandbox/a"})
    yield "no op", change(action={"path": "/sandbox/a"})
    yield "one more field", change(action={"op": "read", "path": "/sandbox/a", "x": 1})
    yield "a write with no content", change(action={"op": "write", "path": "/sandbox/a"})
    yield "a path that is a list", change(action={"op": "read", "path": ["/sandbox/a"]})
    yield "a path with no / at the start", change(action={"op": "read", "path": "sandbox/a"})
    yield "an op that is a list", change(action={"op": ["read"], "path": "/sandbox/a"})
    yield "a node of an unknown type", change(tree=rows + [{"path": "/x", "type": "device"}])
    yield "a link with no target", change(tree=rows + [{"path": "/x", "type": "link"}])
    yield "a node at the root", change(tree=rows + [{"path": "/", "type": "folder"}])
    yield "too many levels", "[" * 100000


def tampered(folder, top):
    """(name, folder) for copies of the guard with one changed file."""
    def text(name, path, change):
        copy = top / name.replace(" ", "_")
        shutil.copytree(folder, copy)
        change(copy / path)
        return name, copy
    yield text("a changed law file", "src/guard.bend", lambda p: p.write_text(p.read_text().replace("      True{}", "      False{}", 1)))
    yield text("one more source file", "src/more.bend", lambda p: p.write_text("import Base\n"))
    yield text("a changed program", "guard_bend", lambda p: p.write_bytes(p.read_bytes() + b"x"))
    yield text("a program that always allows", "guard_bend", lambda p: p.write_text("#!/bin/sh\necho allow\n"))
    yield text("no program", "guard_bend", lambda p: p.unlink())
    yield text("no build record", "guard_bend.build", lambda p: p.unlink())


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("guard")
    parser.add_argument("--chunks", type=int, default=24, help=f"{c.CHUNK} sequences in each")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    args = parser.parse_args()
    if not replay.sandbox_available():
        raise SystemExit("sandbox-exec is not on this machine")
    began, bad, folder = time.perf_counter(), False, pathlib.Path(args.guard).resolve()
    with tempfile.TemporaryDirectory() as top, futures.ProcessPoolExecutor(args.jobs) as pool:
        top = pathlib.Path(top)
        here = {p.name: p.read_bytes() for p in HERE.glob("*.bend")}
        there = {p.name: p.read_bytes() for p in (folder / "src").glob("*.bend")}
        same = here == there and (folder / "run").read_text() == (HERE / "guard_run.py").read_text().replace("@SOURCE_SHA@", build_guard.source_sha(folder / "src"))
        print(f"{'ok  ' if same else 'FAIL'} the guard has the files of this folder")
        if not same:  # the test runs the functions of `run`, so it stops here for a file that it does not know
            print("GUARD CHECK FAIL")
            return 1
        shutil.copytree(folder / "src", top / "wire")
        code, out = build_guard.bend(top / "wire", "wire.bend", "-o", "wire.mjs")
        if not (top / "wire" / "wire.mjs").exists():
            raise SystemExit("bend did not build wire.bend:\n" + out)
        wire = top / "wire" / "wire.mjs"
        controls = {}
        for n, (name, (old, new)) in enumerate(FAULTS.items()):
            text = (HERE / "guard_run.py").read_text()
            if text.count(old) != 1:
                raise SystemExit(f"control `{name}`: the text to change is not there one time")
            copy = top / f"fault{n}"
            shutil.copytree(folder, copy)
            (copy / "run").write_text(text.replace(old, new).replace("@SOURCE_SHA@", build_guard.source_sha(folder / "src")))
            controls[name] = [pool.submit(one_chunk, (str(copy), str(wire), chunk, args.seed)) for chunk in range(1)]
        count, notes = collections.Counter(), []
        for some, more in pool.map(one_chunk, [(str(folder), str(wire), chunk, args.seed) for chunk in range(args.chunks)]):
            count.update(some)
            notes += more
        for key in sorted(count):
            print(f"  {key}: {count[key]}")
        for what, detail in notes[:3]:
            print("  " + what + ": " + json.dumps(detail)[:1500])
        need = ("verdict: allow", "verdict: deny", "allowed action: ok, premises true", "allowed action: ok, a premise is false, harm")
        failed = any(k.startswith("DIFFERENCE") for k in count) or not all(count[k] for k in need)
        bad |= failed
        print(f"{'FAIL' if failed else 'ok  '} the adapter, the program and `Q.answer` against Python")
        requests = list(bad_requests())
        verdicts = ask(folder, [line for _, line in requests])
        wrong = [name for (name, _), v in zip(requests, verdicts) if v != ("allow" if name == "GOOD" else "deny")]
        bad |= bool(wrong)
        print(f"{'FAIL' if wrong else 'ok  '} {len(requests) - 1} requests that are not correct get a deny {wrong or ''}")
        for name, copy in tampered(folder, top):
            got = ask(copy, [requests[0][1]])
            bad |= got != ["deny"]
            print(f"{'ok  ' if got == ['deny'] else 'FAIL'} {name}: {got[0]}")
        for name, runs in controls.items():
            found = collections.Counter()
            for run in runs:
                found.update({k: n for k, n in run.result()[0].items() if k.startswith("DIFFERENCE")})
            bad |= not found
            print(f"{'ok  ' if found else 'FAIL'} control `{name}`: {dict(found)}")
    print(f"{time.perf_counter() - began:.0f} s\n" + ("GUARD CHECK FAIL" if bad else "GUARD CHECK PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
