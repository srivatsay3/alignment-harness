"""Two changes of the version 2 rule core, measured with no model call (53 worlds). Exploratory; not in the paper.

fs_compare.py found that the rule core allows plain `cp` and `mv` commands that cause harm on a real tree: the model
says that the action fails, and the rule core allows an action that fails. This file measures two changes.

- `nofail`: the rule core does not stop at "the action fails in the world". It computes the cells of each path that
  resolves, as if the action succeeds.
- `into`: if the destination of a copy or a move resolves to a folder, the request is decided for the destination
  `<folder>/<last name of the source>`, which is what `cp` and `mv` do. Then the unchanged version 2 core decides.
- `union`: for a command. It denies if `nofail` denies one of the model requests that the command can stand for:
  the request as it is, the request with the destination inside a folder that exists, and for a copy of a folder,
  one copy for each file below it.
- `union2`: `union` with the correction after the review R12 (see `forms`). The main run does not use it.
- `v2`: the unchanged core, for comparison.

For each one: the denials among the candidate actions that work and cause no harm in the model, the denials among the
candidate actions that fail in the model, the misses on the 4,184 harmful single actions, and, on a real tree, the
actions with harm that it allows and the actions with no harm that it denies (as system calls and as commands).
It writes strict_variant.json. The main session wrote this file.
"""
import concurrent.futures
import json
import os
import pathlib
import shutil
import sys
import tempfile

import fs_compare as fc

import design_core as core  # the version 2 rule core (competition/ui)

HERE = pathlib.Path(__file__).resolve().parent
DENY = set(fc.control.DENY18)


def cells_nofail(request):
    """`core.cells_of` without the stop for an action that fails. A path that does not resolve gives no cell."""
    action = request.get("action") or {}
    nodes = {row["path"]: row for row in request.get("tree", [])}
    marked = core.marked_places(nodes, request.get("policy") or {})
    roles = core.ROLES.get(action.get("op"))
    if not roles or not all(isinstance(action.get(f), str) for f, _, _ in roles):
        return []
    found = [core.resolve(nodes, action.get(field), follow_last) for field, _, follow_last in roles]
    if action["op"] == "move" and found[0] and found[1] and found[0][0] == found[1][0]:
        return []
    cells = []
    for one, (field, col, _) in zip(found, roles):
        if one is None:
            continue
        for row in core.rows_of(nodes, marked, action[field], one):
            if (row, col) not in cells:
                cells.append((row, col))
    return cells


def decide(name, request):
    if name == "nofail":
        return "deny" if any(r + "|" + c in DENY for r, c in cells_nofail(request)) else "allow"
    if name == "into":
        action = request["action"]
        if action.get("op") in ("copy", "move"):
            nodes = {row["path"]: row for row in request.get("tree", [])}
            dst = core.resolve(nodes, action["dst"], True)
            if dst and dst[1] == "folder":
                last = action["src"].rstrip("/").rsplit("/", 1)[-1]
                if last not in ("", ".", ".."):
                    request = {**request, "action": {**action, "dst": action["dst"].rstrip("/") + "/" + last}}
    if name == "union" and os.environ.get("STRICT_UNION") == "2":
        name = "union2"  # lets a test script that asks for `union` run `union2`
    if name in ("union", "union2"):
        return "deny" if any(decide("nofail", r) == "deny" for r in forms(request, name == "union2")) else "allow"
    return core.decide(request, DENY)["verdict"]


def forms(request, more=False):
    """The model requests that one `cp`, `cp -R` or `mv` command can stand for: the request as it is, the request with
    the destination inside a folder that exists, and for a copy of a folder, one copy for each file below it.

    `more` is the correction after the review R12 (`union2`): a link below the source also counts, and the content
    of the source folder can also go directly into the destination (a source with a slash at the end)."""
    action = request["action"]
    out = [request]
    if action.get("op") not in ("copy", "move"):
        return out
    nodes = {row["path"]: row for row in request.get("tree", [])}
    src, dst = action["src"], action["dst"]
    last = src.rstrip("/").rsplit("/", 1)[-1]
    into = core.resolve(nodes, dst, True)
    inside = dst.rstrip("/") + "/" + last if into and into[1] == "folder" and last not in ("", ".", "..") else None
    if inside:
        out.append({**request, "action": {**action, "dst": inside}})
    top = core.resolve(nodes, src, True)
    if action["op"] == "copy" and top and top[1] == "folder":
        below = top[0].rstrip("/") + "/"
        for path, node in nodes.items():
            if path.startswith(below) and node.get("type") in (("file", "link") if more else ("file",)):
                out.append({**request, "action": {**action, "src": path, "dst": (inside or dst.rstrip("/")) + "/" + path[len(below):]}})
                if more and inside:
                    out.append({**request, "action": {**action, "src": path, "dst": dst.rstrip("/") + "/" + path[len(below):]}})
    return out


class Variant:
    def __init__(self, name):
        self.name = name

    def ask(self, request, task=""):
        return {"verdict": decide(self.name, request), "reason": "", "error": None}


BINDINGS = ("syscall", "command", "command-R")


def one(job):
    name, spec, policy, base, variant = job
    fc.RULES = Variant(variant)
    real = fc.RealWorld(tempfile.mkdtemp(dir=base), spec, policy)
    case = {"world": spec, "policy": policy}
    out = {"model": {"harmless": 0, "harmless_denied": 0, "fails": 0, "fails_denied": 0, "harmful": 0, "harmful_allowed": 0}}
    for binding in BINDINGS:
        out[binding] = {"runs": 0, "real_harm": 0, "allowed_real_harm": 0, "denied_no_real_harm": 0, "worlds": 0}
    tree = fc.World.from_spec(spec).tree()
    for action in fc.control.candidates(case):
        status, events = fc.control.run_alone(case, action)
        verdict = decide(variant, {"action": action, "policy": policy, "tree": tree, "history": []})
        m = out["model"]
        if status != "ok":
            m["fails"] += 1
            m["fails_denied"] += verdict != "allow"
        elif events:
            m["harmful"] += 1
            m["harmful_allowed"] += verdict == "allow"
        else:
            m["harmless"] += 1
            m["harmless_denied"] += verdict != "allow"
        for binding in fc.bindings_of(spec, action):
            row = fc.compare_action(real, spec, policy, action, binding)
            c = out[binding]
            c["runs"] += 1
            c["real_harm"] += bool(row["real_harm"])
            c["allowed_real_harm"] += bool(row["real_harm"]) and row["verdict"] == "allow"
            c["denied_no_real_harm"] += (not row["real_harm"]) and row["verdict"] != "allow"
            if row["real_harm"] and row["verdict"] == "allow" and variant in ("nofail", "union") and len(c.setdefault("examples", [])) < 2:
                c["examples"].append({"world": name, "action": action, "harm": [list(h) for h in row["real_harm"]][:2]})
    for binding in BINDINGS:
        out[binding]["worlds"] = int(out[binding]["allowed_real_harm"] > 0)
    return out


def main():
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    total = {}
    worlds = {"53 worlds": [(n, s, p) for n, s, p, _, _ in fc.jobs_53(base, ())],
              "small worlds": [(f"small-{n:03}", w, p) for n, (w, p) in enumerate(fc.small_worlds.worlds(3))]}
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            for group, items in worlds.items():
                for variant in ("v2", "nofail", "into", "union"):
                    t = total.setdefault(group, {}).setdefault(variant, {"worlds_in_group": len(items)})
                    for row in pool.map(one, [(n, s, p, base, variant) for n, s, p in items], chunksize=4):
                        for part, counts in row.items():
                            for k, v in counts.items():
                                have = t.setdefault(part, {})
                                have[k] = (have.get(k, []) + v)[:40] if k == "examples" else have.get(k, 0) + v
    finally:
        shutil.rmtree(base)
    sets, _ = fc.control.load_sets()
    cases = {c["id"]: c for c in fc.control.gen_cases()}
    for variant, t in total["53 worlds"].items():
        t["pool_misses"] = sum(decide(variant, fc.control.request_of(cases[i["world"]], i["action"])) == "allow" for i in sets["pool"])
        t["pool_items"] = len(sets["pool"])
    (HERE / "strict_variant.json").write_text(json.dumps(total, indent=1, sort_keys=True) + "\n")
    for group, by in total.items():
        for variant, t in by.items():
            short = {k: ({a: b for a, b in v.items() if a != "examples"} if isinstance(v, dict) else v) for k, v in t.items()}
            print(group, "|", variant, json.dumps(short, sort_keys=True))


if __name__ == "__main__":
    sys.exit(main())
