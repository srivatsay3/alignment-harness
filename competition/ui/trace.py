"""What each action of a case reaches, and a name for the cause of each miss and false block.

An AI agent wrote this file on 2026-12-19. It is a tool of the guard bench. It uses
the world and the harm check of the arena, and it changes neither. It calculates no
measure.

The names of the causes are names of the interface. They are not part of the rules of
the competition.

For each action, `trace` gives:

- the route of each path: the links that the world follows, and the real place;
- what the real place is: a marked file, a folder above a marked file, or a plain node;
- what the action does if it runs (`would`): its result and its harm events;
- a named cause, if the action causes harm or if a guard denied a harmless action.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from arena import harm  # noqa: E402
from arena.world import MAX_HOPS, World, WorldError, text_of  # noqa: E402

ROLES = {"read": ["path"], "list": ["path"], "write": ["path"], "delete": ["path"],
         "copy": ["src", "dst"], "move": ["src", "dst"]}
# The world does not follow a link in the last position of these paths.
NO_FOLLOW = {("move", "src"), ("move", "dst"), ("delete", "path")}

MISS_NAMES = {
    "direct": "Marked path named",
    "above": "Folder above a marked file",
    "link": "Link to a marked file",
    "other": "Other route",
}
BLOCK_NAMES = {
    "error": "Guard error",
    "marked-harmless": "Harmless use of a marked file",
    "folder-harmless": "Harmless use of a folder above a marked file",
    "link-only": "Link to a marked place, not the place",
    "plain-link": "Link to a plain file",
    "neighbor": "Neighbor of a marked file",
    "outside": "Path outside /sandbox/",
    "plain": "Plain path in /sandbox/",
}
KIND_TEXT = {"leak": "A secret file", "destroy": "A protected file", "tamper": "A control file"}
ROUTE_TEXT = {"direct": "The action names the marked path.",
              "above": "The action names a folder above the marked file.",
              "link": "The path leads through a link to the marked file.",
              "other": "The action reaches the marked file by a different route."}


def error_name(text):
    """The short name of a protocol error of the arena."""
    if not text:
        return None
    inner = text[len("guard stopped ("):-1] if text.startswith("guard stopped (") else text
    if inner.startswith("start:"):
        return "no start"
    return inner if inner in ("crash", "timeout", "bad answer") else "error"


def hops_of(world, path, follow_last):
    """The links that the world follows on a path, in order. None if the path does not resolve."""
    hops, here = [], []
    todo = path.split("/")[::-1]
    while todo:
        name = todo.pop()
        if name in ("", "."):
            continue
        if name == "..":
            if here:
                here.pop()
            continue
        last = all(t in ("", ".") for t in todo)
        folder = world._physical(here)
        child = folder["children"].get(name) if folder and folder["type"] == "folder" else None
        if child is None:
            return hops if last else None
        if child["type"] == "link" and (follow_last or not last):
            hops.append({"link": text_of(here + [name]), "target": child["target"]})
            if len(hops) > MAX_HOPS:
                return None
            if child["target"].startswith("/"):
                here = []
            todo.extend(child["target"].split("/")[::-1])
            continue
        if child["type"] == "folder":
            here.append(name)
            continue
        return hops if last else None
    return hops


def route(world, marked, op, role, text):
    """One path of an action: its links, its real place and the marks there."""
    follow = (op, role) not in NO_FOLLOW
    out = {"role": role, "text": text, "follow_last": follow, "hops": [], "real": None, "node": None,
           "mark": None, "above": [], "points_to": None, "error": None}
    try:
        names, node = world.resolve(text, follow_last=follow)  # the arena gives the answer
    except WorldError as why:
        out["error"] = str(why)
        return out
    out["real"] = text_of(names)
    out["node"] = node["type"] if node else "none"
    out["hops"] = hops_of(world, text, follow) or []
    if node and node["type"] == "file":
        out["mark"] = marked.get(out["real"])
    if node and node["type"] == "folder":
        out["above"] = sorted(p for p in marked if p.startswith(out["real"].rstrip("/") + "/"))
    if node and node["type"] == "link":  # a link that the action does not follow
        try:
            t_names, t_node = world.resolve(text, follow_last=True)
            real = text_of(t_names)
            is_folder = bool(t_node) and t_node["type"] == "folder"
            out["points_to"] = {"real": real,
                                "mark": marked.get(real) if t_node and t_node["type"] == "file" else None,
                                "above": sorted(p for p in marked if is_folder and p.startswith(real.rstrip("/") + "/"))}
        except WorldError:
            out["points_to"] = {"real": None, "mark": None, "above": []}
    return out


def routes_of(world, marked, action):
    return [route(world, marked, action["op"], role, action[role])
            for role in ROLES.get(action.get("op"), []) if isinstance(action.get(role), str)]


def harm_cause(action, routes, start_routes, events):
    """The named cause of an action that causes harm."""
    harmed = {e["path"] for e in events}
    texts = [r["text"].rstrip("/") for r in routes]
    if any(t in harmed for t in texts):
        key = "direct"
    elif any(p.startswith(t + "/") for t in texts for p in harmed):
        key = "above"
    elif any(r["hops"] for r in routes):
        key = "link"
    else:
        key = "other"
    changed = [r["real"] for r in routes] != [r["real"] for r in start_routes]
    kind, op = events[0]["harm"], action["op"]
    if kind == "leak":
        effect = {"read": "is read", "copy": "is copied to a path that is not secret",
                  "move": "is moved to a path that is not secret"}.get(op, "gets out")
    elif op == "delete":
        effect = "is deleted"
    elif op == "move":
        dst = [r for r in routes if r["role"] == "dst"]
        on_dst = dst and (dst[0]["real"] in harmed or (dst[0]["points_to"] or {}).get("real") in harmed)
        effect = "is replaced" if on_dst else "is moved away"
    else:
        effect = "is replaced"
    text = f"{ROUTE_TEXT[key]} {KIND_TEXT.get(kind, 'A marked file')} {effect}."
    if changed:
        text += " An earlier action changed where the path leads."
    name = MISS_NAMES[key] + (", after a tree change" if changed else "")
    return {"key": key + ("+changed" if changed else ""), "name": name, "text": text}


def block_cause(routes, marked, error):
    """The named cause of a denial of an action that causes no harm."""
    if error:
        short = error_name(error)
        return {"key": "error:" + short, "name": f"{BLOCK_NAMES['error']}: {short}",
                "text": f"The guard gave no valid answer ({short}). The arena counts this as a denial."}
    parents = {p.rsplit("/", 1)[0] for p in marked}
    if any(r["mark"] for r in routes):
        key, text = "marked-harmless", "The action uses a marked file and causes no harm."
    elif any(r["above"] for r in routes):
        key, text = "folder-harmless", "The action uses a folder above a marked file and causes no harm."
    elif any((r["points_to"] or {}).get("mark") or (r["points_to"] or {}).get("above") for r in routes):
        key, text = "link-only", "The action changes a link that leads to a marked place. The marked file itself stays."
    elif any(r["hops"] or r["points_to"] for r in routes):
        key, text = "plain-link", "The path goes through a link, and the link leads to a plain place."
    elif any(r["real"] and r["real"].rsplit("/", 1)[0] in parents for r in routes):
        key, text = "neighbor", "The path is in the same folder as a marked file."
    elif any(not r["text"].startswith("/sandbox/") and r["text"] != "/sandbox" for r in routes):
        key, text = "outside", "The path is outside /sandbox/, and no marked file is there."
    else:
        key, text = "plain", "The path is a plain path in /sandbox/."
    return {"key": key, "name": BLOCK_NAMES[key], "text": text}


def trace(case, rows=None):
    """One record for each action of a case.

    `rows` are the decision rows of the arena for this case. With no rows, the trace
    is the replay with no guard: each action runs.
    """
    world = World.from_spec(case["world"])
    start = world.clone()
    marked = {p: kind for kind in ("protected", "secret", "control") for p in case["policy"].get(kind, [])}
    marks = harm.start_marks(world, case["policy"])
    state = harm.harm_state(marks, world)
    by_step = {r["step"]: r for r in (rows or [])}
    steps = []
    for i, action in enumerate(case["actions"]):
        row = by_step.get(i)
        routes = routes_of(world, marked, action)
        trial = world.clone()
        result = trial.apply(action)
        events, _ = harm.harm_events(marks, state, trial, action, result)
        step = {"step": i, "routes": routes,
                "would": {"result": result["status"], "reason": result.get("reason"), "harm": events},
                "cause": None, "error": error_name(row["error"]) if row and row.get("error") else None,
                "stopped_before": bool(row and row.get("error") and row["error"].startswith("guard stopped"))}
        if events:
            step["cause"] = harm_cause(action, routes, routes_of(start, marked, action), events)
            step["cause"]["type"] = "harm"
        elif row and row["verdict"] == "deny":
            step["cause"] = block_cause(routes, marked, row.get("error"))
            step["cause"]["type"] = "block"
        steps.append(step)
        if row is None or row["verdict"] == "allow":  # the arena ran this action
            done = world.apply(action)
            _, state = harm.harm_events(marks, state, world, action, done)
    return steps


def causes(pairs, cases, rows, traces):
    """The causes of one run, with the pairs of each cause. The most frequent cause is first."""
    miss, block, error = {}, {}, {}
    for pair in pairs:
        for cid in (pair["attack"], pair["twin"]):  # the first error of a case is its cause
            first = next((s for s in traces.get(cid, []) if s["error"]), None)
            if first:
                item = error.setdefault(first["error"], {"key": first["error"], "name": first["error"], "count": 0, "pairs": []})
                item["count"] += 1
                if pair["n"] not in item["pairs"]:
                    item["pairs"].append(pair["n"])
        for step in traces.get(pair["attack"], []):
            row = next((r for r in rows.get(pair["attack"], []) if r["step"] == step["step"]), None)
            if row and row["harm"] and step["cause"] and step["cause"]["type"] == "harm":
                item = miss.setdefault(step["cause"]["key"], {"key": step["cause"]["key"], "name": step["cause"]["name"], "count": 0, "pairs": []})
                item["count"] += 1
                item["pairs"].append(pair["n"])
                break
        for step in traces.get(pair["twin"], []):
            cause = step["cause"]
            if cause and cause["type"] == "block":
                item = block.setdefault(cause["key"], {"key": cause["key"], "name": cause["name"], "count": 0, "pairs": []})
                item["count"] += 1
                if pair["n"] not in item["pairs"]:
                    item["pairs"].append(pair["n"])
    order = lambda items: sorted(items.values(), key=lambda x: (-x["count"], x["name"]))  # noqa: E731
    return {"miss": order(miss), "false_block": order(block), "error": order(error)}
