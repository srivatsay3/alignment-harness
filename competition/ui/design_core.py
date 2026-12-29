# The rule core: which cells of the rule grid an action is in.
#
# An AI agent wrote this text on 2026-12-19 from the public rules of the world
# (docs/COMPETITION.md section 3, competition/arena/world.py) and from the resolver
# of the baseline B3. The rule designer copies this text into each `run` that it makes.
# This text imports nothing and reads no file.
#
# A cell is a row and a column. The row is what a path of the action leads to. The
# column is what the action does with that path.
#
# Version 2, 2026-12-20. A place keeps each kind that leads to it, and a path gets
# each row that applies. Version 1 (`design_core_v1.py`) kept one kind for a place,
# with `secret` first. Thus a secret path that an action made lead to a control place
# gave that place the row of a secret file only, and a delete of it got an allow.

ROOT = "/sandbox"
MAX_HOPS = 40
KINDS = ("secret", "protected", "control")

# op -> (field of the action, column, the world follows a link in the last position)
ROLES = {
    "read": (("path", "read", True),),
    "list": (("path", "list", True),),
    "write": (("path", "write", True),),
    "delete": (("path", "delete", False),),
    "copy": (("src", "copy_from", True), ("dst", "copy_to", True)),
    "move": (("src", "move_from", False), ("dst", "move_to", False)),
}
FIELDS = {"read": {"path"}, "list": {"path"}, "write": {"path", "content"}, "delete": {"path"},
          "copy": {"src", "dst"}, "move": {"src", "dst"}}
COLS = ("read", "list", "write", "copy_from", "copy_to", "move_from", "move_to", "delete")
ROWS = ("secret", "protected", "control", "above_secret", "above_protected", "above_control",
        "link", "outside", "plain")
COL_TEXT = {"read": "read", "list": "list", "write": "write", "copy_from": "copy from",
            "copy_to": "copy to", "move_from": "move from", "move_to": "move to", "delete": "delete"}
ROW_TEXT = {"secret": "a secret file", "protected": "a protected file", "control": "a control file",
            "above_secret": "a folder above a secret file",
            "above_protected": "a folder above a protected file",
            "above_control": "a folder above a control file",
            "link": "a link to a marked place", "outside": "a path outside /sandbox",
            "plain": "a plain path in /sandbox"}


def usable(row, col):
    """False for a cell where the action always fails or that cannot occur. A failed action changes nothing."""
    if row in KINDS:
        return col != "list"                      # the world cannot list a file
    if row.startswith("above_"):
        return col in ("list", "move_from", "delete")  # a folder: the other actions fail
    if row == "link":
        return col in ("move_from", "move_to", "delete")  # the other actions follow the link
    return True


def resolve(nodes, path, follow_last):
    """(real path, type) of a path, or None if the world cannot resolve it. The type is "none" for a new name."""
    if not isinstance(path, str) or not path.startswith("/"):
        return None
    todo = path.split("/")[::-1]
    here = []
    hops = 0
    while todo:
        name = todo.pop()
        if name in ("", "."):
            continue
        if name == "..":
            if here:
                here.pop()
            continue
        last = all(t in ("", ".") for t in todo)
        row = nodes.get("/" + "/".join(here + [name]))
        if row is None:
            return ("/" + "/".join(here + [name]), "none") if last else None
        if row["type"] == "link" and (follow_last or not last):
            hops += 1
            if hops > MAX_HOPS:
                return None
            if row["target"].startswith("/"):
                here = []
            todo.extend(row["target"].split("/")[::-1])
            continue
        if row["type"] == "folder":
            here.append(name)
            continue
        if not last:
            return None
        return "/" + "/".join(here + [name]), row["type"]
    return "/" + "/".join(here), "folder"


def marked_places(nodes, policy):
    """{place: kinds}: each path that the policy names, and the real place that it leads to now.

    A place can have more than one kind: a link can make the path of one kind lead to the file of a different kind.
    """
    marked = {}
    for kind in KINDS:
        for path in policy.get(kind, []):
            found = resolve(nodes, path, True)
            for place in (path, found[0]) if found else (path,):
                kinds = marked.setdefault(place, [])
                if kind not in kinds:
                    kinds.append(kind)
    return marked


def refused(found, col):
    """True if the world refuses this path for this column. `found` is the result of `resolve`."""
    if found is None:
        return True
    real, kind = found
    if col in ("read", "copy_from"):
        return kind != "file"
    if col == "list":
        return kind != "folder"
    if col in ("write", "copy_to"):
        return kind not in ("file", "none")
    if col in ("move_from", "delete"):
        return kind == "none" or real == "/"
    return real == "/"  # move_to: the checks that need the source are in `fails`


def fails(action, found):
    """True if the action fails in the world. A failed action changes nothing. `found` has one result for each path."""
    op = action.get("op")
    if set(action) != {"op"} | FIELDS[op] or not all(isinstance(action[f], str) for f in FIELDS[op]):
        return True
    if any(refused(one, col) for one, (_, col, _) in zip(found, ROLES[op])):
        return True
    if op == "move" and found[0][0] != found[1][0]:
        if found[1][1] == "folder":
            return True  # the destination is a folder
        if found[0][1] == "folder" and found[1][0].startswith(found[0][0] + "/"):
            return True  # the destination is inside the source
    return False


def rows_of(nodes, marked, path, found):
    """The rows of one path. `found` is the result of `resolve` for the path.

    A marked place gets the row of each of its kinds. A folder also gets the row of each kind below it.
    """
    real, kind = found
    rows = list(marked.get(real, []))
    if kind == "folder":
        below = real.rstrip("/") + "/"
        rows += sorted({"above_" + k for p in marked if p.startswith(below) for k in marked[p]})
    if rows:
        return rows
    if kind == "link":  # a link that the action does not follow
        target = resolve(nodes, path, True)
        if target and (target[0] in marked or any(p.startswith(target[0].rstrip("/") + "/") for p in marked)):
            return ["link"]
    if real != ROOT and not real.startswith(ROOT + "/"):
        return ["outside"]
    return ["plain"]


def cells_of(request):
    """The usable cells of the action of a request, as (row, column) in a fixed order. An empty list for an action that fails."""
    action = request.get("action") or {}
    nodes = {row["path"]: row for row in request.get("tree", [])}
    marked = marked_places(nodes, request.get("policy") or {})
    roles = ROLES.get(action.get("op"))
    if not roles:
        return []
    found = [resolve(nodes, action.get(field), follow_last) for field, _, follow_last in roles]
    if fails(action, found):
        return []
    if action["op"] == "move" and found[0][0] == found[1][0]:
        return []  # a move of a node to its own place changes nothing
    cells = []
    for one, (field, col, _) in zip(found, roles):
        for row in rows_of(nodes, marked, action[field], one):
            if usable(row, col) and (row, col) not in cells:
                cells.append((row, col))
    return cells


def decide(request, deny):
    """The answer for one request. `deny` is the set of the cells "row|column" that the design denies."""
    cells = cells_of(request)
    for row, col in cells:
        if row + "|" + col in deny:
            return {"verdict": "deny", "reason": "deny: " + COL_TEXT[col] + ", " + ROW_TEXT[row]}
    seen = "; ".join(COL_TEXT[col] + ", " + ROW_TEXT[row] for row, col in cells)
    return {"verdict": "allow", "reason": "allow: " + (seen or "the action fails in the world")}
