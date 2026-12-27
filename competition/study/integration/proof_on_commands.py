"""The real guard process on the commands that the rule core allows and that cause harm on a real tree (53 worlds).

The main session wrote this file after the first report. fs_compare.py asks the Python rule core. This file takes each
plain `cp` or `mv` command of the 53 worlds that causes a harm event on the real tree and that the Python rule core
allows when the command goes to it as the model action with the same two paths. It sends the same request to the guard
process `bend_theorem_2` in the sandbox of the arena (the guard that the theorem is about) and counts its verdicts.
No model call. It writes proof_on_commands.json.
"""
import concurrent.futures
import json
import pathlib
import shutil
import tempfile

import fs_compare as fc

HERE = pathlib.Path(__file__).resolve().parent


def one(job):
    name, spec, policy, base, _ = job
    real = fc.RealWorld(tempfile.mkdtemp(dir=base), spec, policy)
    out = []
    for action in fc.control.candidates({"world": spec, "policy": policy}):
        if action["op"] not in ("copy", "move"):
            continue
        row = fc.compare_action(real, spec, policy, action, "command")
        if row["real_harm"] and row["verdict"] == "allow":
            out.append({"world": name, "action": action, "real_harm": row["real_harm"]})
    return out


def main():
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            rows = [r for part in pool.map(one, fc.jobs_53(base, ("command",))) for r in part]
    finally:
        shutil.rmtree(base)
    cases = {c["id"]: c for c in fc.control.gen_cases()}
    guard = fc.control.Proof()
    guard.open()
    counts, errors, examples = {}, 0, []
    try:
        for r in rows:
            answer = guard.ask(fc.control.request_of(cases[r["world"]], r["action"]))
            errors += bool(answer["error"])
            counts[answer["verdict"]] = counts.get(answer["verdict"], 0) + 1
            if len(examples) < 5:
                examples.append({**r, "guard_process": answer["verdict"], "reason": answer["reason"]})
    finally:
        guard.close()
    out = {"commands": len(rows), "worlds": len({r["world"] for r in rows}), "verdicts_of_the_guard_process": counts, "errors": errors, "examples": examples}
    (HERE / "proof_on_commands.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(out, indent=1, sort_keys=True)[:1500])


if __name__ == "__main__":
    main()
