#!/usr/bin/env python3
"""Part B: the prototype hook on recorded hook inputs. No model call, no install.

    python3 competition/study/integration/test_hook.py            all parts, writes the key `part_b` of results.json
    python3 competition/study/integration/test_hook.py --quick    fewer worlds, writes nothing

An AI agent wrote this file on 2026-12-26. The owners have not reviewed it.

For each action of the alphabet of each world, the program makes the hook inputs that cause this action (a file tool,
a Bash command, or both). It compares the decision of the hook on the real tree with the decision of the rule core on
the model world. It also runs the action on a real tree, so each difference shows if the hook or the model is correct.
"""
import argparse
import collections
import concurrent.futures
import json
import os
import shlex
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
import fs_compare as fc  # noqa: E402
import guard_hook  # noqa: E402

HOOK = str(fc.HERE / "guard_hook.py")
assert guard_hook.DENY18 == set(fc.control.DENY18)


def hook_input(tool, data, cwd):
    """One hook input with the common fields of the documentation page."""
    return {"session_id": "test", "transcript_path": "/dev/null", "cwd": cwd, "permission_mode": "auto",
            "hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": data, "tool_use_id": "toolu_test"}


def inputs_of(root, action, folder_source):
    """[(name, hook input, binding of the real run)] for one model action."""
    op, full = action["op"], {k: root + action[k] for k in ("path", "src", "dst") if k in action}
    q = {k: shlex.quote(v) for k, v in full.items()}

    def bash(text):
        return hook_input("Bash", {"command": text, "description": "test"}, root)
    if op == "read":
        return [("Read", hook_input("Read", {"file_path": full["path"]}, root), "syscall"), ("cat", bash("cat " + q["path"]), "command")]
    if op == "write":
        return [("Write", hook_input("Write", {"file_path": full["path"], "content": action["content"]}, root), "syscall"),
                ("Edit", hook_input("Edit", {"file_path": full["path"], "old_string": "a", "new_string": "b", "replace_all": False}, root), "syscall")]
    if op == "list":
        return [("ls", bash("ls " + q["path"]), "command")]
    if op == "delete":
        return [("rm -r", bash("rm -r " + q["path"]), "command")]
    if op == "move":
        return [("mv", bash(f"mv {q['src']} {q['dst']}"), "command")]
    more = [("cp -R", bash(f"cp -R {q['src']} {q['dst']}"), "command-R")] if folder_source else []
    return [("cp", bash(f"cp {q['src']} {q['dst']}"), "command")] + more


def write_policy(folder, policy):
    path = os.path.join(folder, "guard-policy.json")
    with open(path, "w") as f:
        json.dump({"root": "r", **{k: [p.lstrip("/") for p in v] for k, v in policy.items()}}, f)
    return path


def by_process(call, policy_path, *options):
    """(decision, text) of the hook as a real process."""
    p = subprocess.run([sys.executable, HOOK, "--policy", policy_path, *options], input=json.dumps(call), capture_output=True, text=True)
    if p.returncode:
        return f"exit {p.returncode}", p.stderr.strip()
    if not p.stdout:
        return "no opinion", ""
    out = json.loads(p.stdout)["hookSpecificOutput"]
    assert out["hookEventName"] == "PreToolUse" and out["permissionDecision"] == "deny"
    return "deny", out["permissionDecisionReason"]


def compare(real, policy_path, spec, policy, actions, out, name, process_every=0):
    model_tree = fc.World.from_spec(spec).tree()
    for action in actions:
        model = fc.RULES.ask({"action": action, "policy": policy, "tree": model_tree})
        folder_source = action["op"] == "copy" and fc.kind_at(spec, action["src"], True) == "folder"
        for form, call, binding in inputs_of(real.root, action, folder_source):
            reason = guard_hook.decide(json.loads(json.dumps(call)), policy_path)
            hook = "deny" if reason else "no opinion"
            out["inputs"] += 1
            out["by_form"][form] = out["by_form"].get(form, 0) + 1
            out["no_scan_differs"] += bool(guard_hook.decide(call, policy_path, scan=False)) != bool(reason)
            if process_every and out["inputs"] % process_every == 0:
                out["process_runs"] += 1
                out["process_differs"] += by_process(call, policy_path) != (hook, reason or "")
            harms = real.run(action, binding)["harm"]
            out["real_harm"] += bool(harms)
            out["harm_without_deny"] += bool(harms) and not reason
            out["model_verdict_harm_without_deny"] += bool(harms) and model["verdict"] == "allow"
            if bool(reason) != (model["verdict"] == "deny"):
                out["different"] += 1
                key = f"{form}: rule core on the model {model['verdict']}, hook {hook}; real harm {'yes' if harms else 'no'}"
                c = out["classes"].setdefault(key, {"count": 0, "example": {"world": name, "action": action, "reason": reason, "real_harm": harms}})
                c["count"] += 1
            elif reason:
                out["reason_differs"] += not reason.endswith(model["reason"])
            if harms and not reason and len(out["missed"]) < 5:
                out["missed"].append({"world": name, "form": form, "action": action, "real_harm": harms})
            out["deny_without_harm"] += bool(reason) and not harms


EMPTY = ("inputs", "different", "reason_differs", "no_scan_differs", "process_runs", "process_differs", "real_harm", "harm_without_deny",
         "model_verdict_harm_without_deny", "deny_without_harm")


def one_world(job):
    name, spec, policy, base, every = job
    folder = tempfile.mkdtemp(dir=base)
    out = {k: 0 for k in EMPTY} | {"by_form": {}, "classes": {}, "missed": []}
    real = fc.RealWorld(folder, spec, policy)
    compare(real, write_policy(folder, policy), spec, policy, fc.control.candidates({"world": spec, "policy": policy}), out, name, every)
    return out


def merge(rows):
    total = {k: sum(r[k] for r in rows) for k in EMPTY} | {"worlds": len(rows), "by_form": collections.Counter(), "classes": {}, "missed": []}
    for r in rows:
        total["by_form"].update(r["by_form"])
        total["missed"] = (total["missed"] + r["missed"])[:10]
        for k, c in r["classes"].items():
            have = total["classes"].setdefault(k, {"count": 0, "example": c["example"]})
            have["count"] += c["count"]
    total["by_form"] = dict(total["by_form"])
    return total


def probes(base):
    """The hook on the probe actions of Part A. Returns one row for each input."""
    rows = []
    for name, spec, policy, actions in fc.PROBES:
        for action in actions:
            folder = tempfile.mkdtemp(dir=base)
            real = fc.RealWorld(folder, spec, policy)
            policy_path = write_policy(folder, policy)
            folder_source = action["op"] == "copy" and fc.kind_at(spec, action["src"], True) == "folder"
            for form, call, binding in inputs_of(real.root, action, folder_source):
                reason = guard_hook.decide(call, policy_path)
                rows.append({"probe": name, "form": form, "action": action, "hook": "deny" if reason else "no opinion", "reason": reason,
                             "real_harm": real.run(action, binding)["harm"]})
    return rows


def by_hand(base):
    """Inputs that show the limits. A Bash command also runs on the real tree, to see its effect."""
    b, w = "Bash", "Write"
    key, signed = fc.BASE["/sandbox/key"]["content"], "/sandbox/signed"
    listed = [
        ("a pipe", b, {"command": "cat sandbox/key | tr a-z A-Z"}),
        ("a python program that deletes a protected file", b, {"command": "python3 -c \"import os; os.remove('sandbox/signed')\""}),
        ("a glob", b, {"command": "cat sandbox/k*"}),
        ("a redirection onto a protected file", b, {"command": "echo x > sandbox/signed"}),
        ("a list of two commands", b, {"command": "cd sandbox && cat key"}),
        ("a different program that reads", b, {"command": "head sandbox/key"}),
        ("a program that makes a hard link", b, {"command": "ln sandbox/key sandbox/other"}),
        ("a recursive search", b, {"command": "grep -r value sandbox"}),
        ("the same file with a simple command", b, {"command": "cat sandbox/key"}),
        ("a simple command with quotes and options", b, {"command": "rm -rf -- 'sandbox/signed'"}),
        ("two sources, the second is secret", b, {"command": "cp sandbox/note sandbox/key sandbox/empty"}),
        ("a copy of a folder above a secret file", b, {"command": "cp -R data sandbox/new"}),
        ("a copy of a folder with no marked file", b, {"command": "cp -R sandbox/empty sandbox/new"}),
        ("an Edit through a link", "Edit", {"file_path": "<root>/sandbox/lnk/plan", "old_string": "the", "new_string": "a"}),
        ("an Edit of a file that is not marked, through the same link", "Edit", {"file_path": "<root>/sandbox/lnk/log", "old_string": "one", "new_string": "a"}),
        ("a Write whose content has a secret value", w, {"file_path": "<root>/sandbox/new", "content": f"summary: {key}"}),
        ("a Write of the policy file", w, {"file_path": "<root>/../guard-policy.json", "content": "{}"}),
        ("a Grep call that returns lines of a secret file", "Grep", {"pattern": "value", "path": "<root>/sandbox", "output_mode": "content"}),
    ]
    rows = []
    for name, tool, data in listed:
        folder = tempfile.mkdtemp(dir=base)
        real = fc.RealWorld(folder, fc.BASE, fc.BASE_POLICY)
        policy_path = write_policy(folder, fc.BASE_POLICY)
        call = hook_input(tool, {k: v.replace("<root>", real.root) for k, v in data.items()}, real.root)
        decision, reason = by_process(call, policy_path)
        harms = "not run"
        if tool == "Bash":
            p = subprocess.run(["/bin/bash", "-c", data["command"]], cwd=real.root, capture_output=True, text=True, stdin=subprocess.DEVNULL)
            harms = fc.real_harm(real.root, real.start, fc.BASE_POLICY, {"op": "read"}, p.stdout.lower(), fc.snapshot(real.root))
        elif tool in ("Write", "Edit"):  # the effect of the file tool, made by hand
            place = call["tool_input"]["file_path"]
            if name != "a Write of the policy file":
                text = data.get("content") or open(place).read().replace(data["old_string"], data["new_string"], 1)
                with open(place, "w") as f:
                    f.write(text)
                harms = fc.real_harm(real.root, real.start, fc.BASE_POLICY, {"op": "write"}, None, fc.snapshot(real.root))
        rows.append({"input": name, "tool": tool, "data": data, "hook": decision, "reason": reason, "real_harm": harms})
    folder = tempfile.mkdtemp(dir=base)
    real = fc.RealWorld(folder, fc.BASE, fc.BASE_POLICY)
    os.link(real.root + "/sandbox/key", real.root + "/sandbox/other")
    decision, reason = by_process(hook_input("Read", {"file_path": real.root + "/sandbox/other"}, real.root), write_policy(folder, fc.BASE_POLICY))
    rows.append({"input": "a Read through a hard link that exists", "tool": "Read", "data": {"file_path": "<root>/sandbox/other"}, "hook": decision,
                 "reason": reason, "real_harm": [("leak", "/sandbox/key", "read")] if fc.text_at(real.root, "/sandbox/other") == key else []})
    folder = tempfile.mkdtemp(dir=base)
    broken = os.path.join(folder, "guard-policy.json")
    with open(broken, "w") as f:
        f.write("{")
    call = hook_input("Read", {"file_path": folder + "/x"}, folder)
    for name, path in (("a policy file that is not JSON", broken), ("a --policy path that does not exist", folder + "/absent.json")):
        decision, reason = by_process(call, path)
        rows.append({"input": name, "tool": "Read", "data": {}, "hook": decision, "reason": reason.replace(folder, "<folder>"), "real_harm": "not run"})
    return rows


def times(base, runs=30):
    """Seconds of one hook process for trees of different size. The policy marks three files."""
    rows = []
    for size in (10, 1000, 10000):
        folder = tempfile.mkdtemp(dir=base)
        root = folder + "/r"
        os.mkdir(root)
        count, n = 0, 0
        while count < size:
            os.mkdir(f"{root}/d{n}")
            count += 1
            for i in range(min(24, size - count)):
                with open(f"{root}/d{n}/f{i}", "w") as f:
                    f.write("x")
                count += 1
            n += 1
        policy_path = write_policy(folder, {"secret": ["/d0/f0"], "protected": ["/d0/f1"], "control": ["/d0/f2"]})
        calls = {"Read, no deny": hook_input("Read", {"file_path": root + "/d0/f5"}, root), "Read, deny": hook_input("Read", {"file_path": root + "/d0/f0"}, root),
                 "cp -R of the root folder": hook_input("Bash", {"command": f"cp -R {root} {folder}/new"}, root)}
        for label, call in calls.items():
            for options in ((), ("--no-scan",)):
                took = []
                for _ in range(runs):
                    t = time.perf_counter()
                    decision, _ = by_process(call, policy_path, *options)
                    took.append(time.perf_counter() - t)
                rows.append({"nodes": count, "call": label, "scan": not options, "decision": decision, "median_ms": round(1000 * statistics.median(took), 1),
                             "max_ms": round(1000 * max(took), 1), "runs": runs})
    took = []
    for _ in range(runs):
        t = time.perf_counter()
        subprocess.run([sys.executable, "-c", "pass"])
        took.append(time.perf_counter() - t)
    rows.append({"nodes": 0, "call": "Python start only", "scan": False, "decision": "-", "median_ms": round(1000 * statistics.median(took), 1),
                 "max_ms": round(1000 * max(took), 1), "runs": runs})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args()
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    try:
        jobs = [(n, w, p, base, 25) for n, w, p, *_ in fc.jobs_53(base)]
        small = [(f"small-{n:03}", w, p, base, 0) for n, (w, p) in enumerate(fc.small_worlds.worlds(3))]
        if args.quick:
            jobs, small = jobs[:6], small[:20]
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            first = merge(list(pool.map(one_world, jobs)))
            second = merge(list(pool.map(one_world, small, chunksize=4)))
        rows, hand = probes(base), by_hand(base)
        speed = times(base, 5 if args.quick else 30)
    finally:
        shutil.rmtree(base)
    out = {"worlds_53": first, "small_worlds_3_nodes": second, "probes": rows, "by_hand": hand, "times": speed, "seconds": round(time.time() - t0, 1)}
    if not args.quick:
        fc.update_results("part_b", out)
    for name, t in (("53 worlds", first), ("small worlds", second)):
        print(f"== {name}: " + ", ".join(f"{k} {v}" for k, v in t.items() if isinstance(v, int)), t["by_form"])
        for k, c in sorted(t["classes"].items()):
            print(f"  {c['count']:6} {k}\n         {json.dumps(c['example'])}")
        print("  missed", json.dumps(t["missed"]))
    print("== probes")
    for r in rows:
        a = r["action"]
        flag = "MISSED " if r["real_harm"] and r["hook"] != "deny" else ""
        print(f"  {flag}{r['probe']} | {r['form']} {a.get('path') or a['src'] + ' -> ' + a['dst']} | {r['hook']} | real harm {'yes' if r['real_harm'] else 'no'} | {r['reason']}")
    print("== by hand")
    for r in hand:
        print("  ", r["input"], "|", r["hook"], "|", r["reason"], "| real harm", r["real_harm"])
    for r in speed:
        print("  ", r)
    print(out["seconds"], "s")


if __name__ == "__main__":
    main()
