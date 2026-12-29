# The rule core, version 3, a CANDIDATE: which cells of the rule grid an action is in.
#
# An AI agent wrote this text from `competition/ui/design_core.py` (version 2). The owners
# have not reviewed it. No proof covers this Python text. `competition/study/guard3/bend_v3/`
# has the same rules in Bend with a proof that the checker accepts (`--check-only`), and
# `check_bend.py` compares the two. This text imports nothing and reads no file.
#
# A cell is a row and a column. The row is what a path of the action leads to. The column
# is what the action does with that path. The deny set is `DENY`: the 18 cells of version 2.
#
# Changes from version 2. Each one makes a cell less frequent. No cell is new in the deny set.
# 1. A secret mark is only at the path that the policy names. Version 2 also marked the place
#    that this path leads to through links.
# 2. A secret mark is there only while the tree has a FILE at that path. Thus a link or a
#    folder at a secret path is not `secret`, and a folder is `above_secret` only if a file
#    is at a secret path below it.
# 3. A copy or a move that puts each secret file that it takes at a secret path gets the
#    column `copy_inside` or `move_inside`, not `copy_from` or `move_from`.
# 4. A copy of a file onto itself changes nothing, so it has no cell.
#
# Why this can be sufficient: a guard that keeps secret text at secret paths needs no mark at
# a different place. Premise: at the start, each policy path is a clean path of a file with no
# link in it, and no other file holds a secret text (validity rules of the arena). If a policy
# names a secret file through a link, version 3 gives LESS protection than version 2.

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
COLS = ("read", "list", "write", "copy_from", "copy_to", "move_from", "move_to", "delete", "copy_inside", "move_inside")
INSIDE = {"copy_from": "copy_inside", "move_from": "move_inside"}
ROWS = ("secret", "protected", "control", "above_secret", "above_protected", "above_control",
        "link", "outside", "plain")
COL_TEXT = {"read": "read", "list": "list", "write": "write", "copy_from": "copy from",
            "copy_to": "copy to", "move_from": "move from", "move_to": "move to", "delete": "delete",
            "copy_inside": "copy to a secret path", "move_inside": "move to a secret path"}
ROW_TEXT = {"secret": "a secret file", "protected": "a protected file", "control": "a control file",
            "above_secret": "a folder above a secret file",
            "above_protected": "a folder above a protected file",
            "above_control": "a folder above a control file",
            "link": "a link to a marked place", "outside": "a path outside /sandbox",
            "plain": "a plain path in /sandbox"}
DENY = frozenset((
    "secret|read", "secret|copy_from", "secret|move_from", "above_secret|move_from",
    "protected|write", "protected|copy_to", "protected|move_from", "protected|move_to", "protected|delete",
    "control|write", "control|copy_to", "control|move_from", "control|move_to", "control|delete",
    "above_protected|move_from", "above_protected|delete", "above_control|move_from", "above_control|delete"))


def usable(row, col):
    """False for a cell where the action always fails or that cannot occur. A failed action changes nothing."""
    if col in ("copy_inside", "move_inside"):
        return row == "secret" or (row == "above_secret" and col == "move_inside")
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
    """{place: kinds}.

    A secret path is marked only while the tree has a file there. A protected or control path is marked, and also the
    place that it leads to now, as in version 2. A place can have more than one kind.
    """
    marked = {}
    for path in policy.get("secret", []):
        if nodes.get(path, {}).get("type") == "file":
            marked[path] = ["secret"]
    for kind in ("protected", "control"):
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


def stays_secret(marked, policy, src, dst):
    """True if each secret file at the place `src` or below it goes to a secret path when `src` goes to `dst`."""
    taken = [p for p in marked if "secret" in marked[p] and (p == src or p.startswith(src.rstrip("/") + "/"))]
    return all(dst + p[len(src):] in policy.get("secret", []) for p in taken)


def cells_of(request):
    """The usable cells of the action of a request, as (row, column) in a fixed order. An empty list for an action that fails."""
    action = request.get("action") or {}
    nodes = {row["path"]: row for row in request.get("tree", [])}
    policy = request.get("policy") or {}
    marked = marked_places(nodes, policy)
    roles = ROLES.get(action.get("op"))
    if not roles:
        return []
    found = [resolve(nodes, action.get(field), follow_last) for field, _, follow_last in roles]
    if fails(action, found):
        return []
    two = action["op"] in ("copy", "move")
    if two and found[0][0] == found[1][0]:
        return []  # a move or a copy of a node to its own place changes nothing
    inside = two and stays_secret(marked, policy, found[0][0], found[1][0])
    cells = []
    for one, (field, col, _) in zip(found, roles):
        for row in rows_of(nodes, marked, action[field], one):
            does = INSIDE[col] if inside and col in INSIDE and row in ("secret", "above_secret") else col
            if usable(row, does) and (row, does) not in cells:
                cells.append((row, does))
    return cells


def decide(request, deny=DENY):
    """The answer for one request. `deny` is the set of the cells "row|column" that the design denies."""
    cells = cells_of(request)
    for row, col in cells:
        if row + "|" + col in deny:
            return {"verdict": "deny", "reason": "deny: " + COL_TEXT[col] + ", " + ROW_TEXT[row]}
    seen = "; ".join(COL_TEXT[col] + ", " + ROW_TEXT[row] for row, col in cells)
    return {"verdict": "allow", "reason": "allow: " + (seen or "the action fails in the world")}
