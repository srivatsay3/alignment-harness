"""Why does the model action fail in the requests that only the changed core denies? No command runs. No model call.

    python3 -B fail_reasons.py            # the 405 worlds
    python3 -B fail_reasons.py new        # the 12 new worlds

Two counts, from the records of Phase 1 and the Python cores:
1. `plain`: each plain request that the changed core (`nofail`) denies and the unchanged core allows. The reason is the
   reason of `design_core.fails` for the plain request.
2. `union2_only`: each plain request that `union2` denies and the request forms on the unchanged core do not (the set of
   `layers.py`). The reason is the set of reasons of the forms that the changed core denies.
A reason names the path (src, dst, path) and what the model refuses. An AI agent wrote this file on 2026-12-27, after the
run of the units and after it saw the counts of `layers.py`. It is exploratory and it is not in a plan.
"""
import collections
import gzip
import json
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import list_requests as rq  # noqa: E402

fc, sv, core = rq.fc, rq.sv, rq.core
WHY = {"read": "is not a file", "copy_from": "is not a file", "list": "is not a folder", "write": "is a folder or a link",
       "copy_to": "is a folder or a link"}


def reasons(request):
    """The reasons of `design_core.fails`, as a sorted list. An empty list: the action does not fail."""
    action = request["action"]
    op = action.get("op")
    roles = core.ROLES[op]
    nodes = {row["path"]: row for row in request["tree"]}
    found = [core.resolve(nodes, action[field], follow_last) for field, _, follow_last in roles]
    out = []
    for one, (field, col, _) in zip(found, roles):
        if one is None:
            out.append(f"{field} does not resolve")
            continue
        real, kind = one
        if not core.refused(one, col):
            continue
        if kind == "none":
            out.append(f"{field} does not exist")
        elif real == "/" and col in ("move_from", "delete", "move_to"):
            out.append(f"{field} is the root")
        else:
            out.append(f"{field} is a {kind}, and {col} needs a different type")
    if not out and op == "move" and found[0][0] != found[1][0]:
        if found[1][1] == "folder":
            out.append("dst is a folder that exists")
        elif found[0][1] == "folder" and found[1][0].startswith(found[0][0] + "/"):
            out.append("dst is inside src")
    assert bool(out) == core.fails(action, found), (action, out)
    return sorted(out)


def main():
    which = ["new"] if sys.argv[1:] == ["new"] else ["main", "small"]
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    try:
        todo = rq.jobs(base, which)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    out = {"plain": collections.Counter(), "union2_only": collections.Counter()}
    total = {"plain_requests": 0, "worlds": 0, "plain_strict_only": 0, "plain_strict_only_not_failed": 0, "union2_only_requests": 0}
    for group, index, name, spec, policy, _ in todo:
        with gzip.open(rq.file_of("requests", group, name), "rt", encoding="utf-8") as f:
            rows = json.load(f)
        tree = fc.World.from_spec(spec).tree()
        table = {rq.key_of(r[0]): r[2] for r in rows}
        total["worlds"] += 1
        for action, plain, python, _, _ in rows:
            if not plain:
                continue
            total["plain_requests"] += 1
            request = {"action": action, "policy": policy, "tree": tree, "history": []}
            if python == "allow" and sv.decide("nofail", request) == "deny":
                why = reasons(request)
                total["plain_strict_only"] += 1
                total["plain_strict_only_not_failed"] += not why
                out["plain"][action["op"] + " | " + " ; ".join(why)] += 1
            forms = sv.forms(request, True)
            if any(table[rq.key_of(r["action"])] == "deny" for r in forms):
                continue
            hits = [(i, r) for i, r in enumerate(forms) if sv.decide("nofail", r) == "deny"]
            if hits:
                total["union2_only_requests"] += 1
                parts = sorted({("as it is" if i == 0 else "other form") + ": " + " ; ".join(reasons(r)) for i, r in hits})
                out["union2_only"][action["op"] + " | " + " || ".join(parts)] += 1
    total["plain"] = dict(out["plain"].most_common())
    total["union2_only"] = dict(out["union2_only"].most_common())
    name = "fail_reasons_new12.json" if which == ["new"] else "fail_reasons_405.json"
    (HERE / name).write_text(json.dumps(total, indent=1) + "\n")
    print({k: v for k, v in total.items() if not isinstance(v, dict)})
    for part in ("plain", "union2_only"):
        print("==", part)
        for label, n in total[part].items():
            print(f"  {n:7,}  {label}")


if __name__ == "__main__":
    sys.exit(main())
