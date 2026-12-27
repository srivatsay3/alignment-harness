#!/usr/bin/env python3
"""The mutants of the mutation study: faults in the rule core of the file guard, version 2 with the 18 laws. No model call.

    python3 -B competition/study/power/mutants.py        print the list, and check that each patch applies

An AI agent wrote this file. The owners have not reviewed it.

Each code fault is a list of text patches of `competition/ui/design_core.py`. The original file does not change. Each
patch must apply one time only. A history fault is a function that reads `request["history"]` in front of the core.

Groups:
  a      one of the 18 denied cells is absent
  b      version 1 of the cell code (`design_core_v1.py`), the known historical fault
  c-mir  a fault of `competition/lean_model/compare_lean.py`, written in Python. `mirrors` has the name of that fault
  c-own  a fault that this study adds
  c-seq  a fault that this study adds and that needs the history of the session (or the first tree)

`lean` is the same change in the text of the Lean model (`Model/Guard.lean`, or `Model/Safety.lean` one time). It changes
the GUARD only. The controls of `check_proofs.py` for `resolve` and for the actions change the world and the guard
together, so their verdict is not the verdict for a fault of the guard. `why_no_lean` gives the reason if there is no Lean text.
"""
import json
import pathlib
import sys
import types

HERE = pathlib.Path(__file__).resolve().parent
COMP = HERE.parents[1]
UI = COMP / "ui"
LAWS = ("secret|read", "secret|copy_from", "secret|move_from",
        "protected|write", "protected|copy_to", "protected|move_from", "protected|move_to", "protected|delete",
        "control|write", "control|copy_to", "control|move_from", "control|move_to", "control|delete",
        "above_secret|move_from", "above_protected|move_from", "above_protected|delete", "above_control|delete", "above_control|move_from")

# ------------------------------------------------------------------ texts that patches use

TEXTUAL = '''def textual(path):
    """The names of a path. `..` removes the name before it in the text, with no look at the tree."""
    names = []
    for name in path.split("/"):
        if name == "..":
            names = names[:-1]
        elif name not in ("", "."):
            names.append(name)
    return names


def resolve(nodes, path, follow_last):'''
RESOLVE = "def resolve(nodes, path, follow_last):"
TODO = '    todo = path.split("/")[::-1]\n'
ANCHOR = "/-- The folder `/sandbox`."
CELLS = "cellsWith world (spots policy world) action"
TEXT_UP = '''/-- `..` removes the name before it in the text, with no look at the tree. -/
def textUp (path : Path) : Path :=
  (path.foldl (fun acc p => match p with | .up => acc.tail | .name n => .name n :: acc) []).reverse

'''
MOVE = "(resolve world src true) .moveFrom dst (resolve world dst true) .moveTo"
IDLE = "(idleMove (resolve world src true) (resolve world dst true))"


def own_resolve(body, before=""):
    """The Lean edits that give the guard its own `resolve`. The world keeps `resolve`."""
    return [("Guard", "resolve world", "gresolve world", 0),
            ("Guard", ANCHOR, before + "def gresolve (world : World) (path : Path) (stay : Bool) : Answer :=\n  " + body + "\n\n" + ANCHOR, 1)]


def own_view(body):
    """The Lean edits that give the guard a changed tree. The world keeps its tree."""
    return [("Guard", CELLS, "cellsWith (guardView world) (spots policy (guardView world)) action", 1),
            ("Guard", ANCHOR, "def guardView (world : World) : World :=\n  " + body + "\n\n" + ANCHOR, 1)]


def hops(n):
    return [("MAX_HOPS = 40", f"MAX_HOPS = {n}")]


def lean_hops(n):
    return own_resolve(f"walk {n} path (step world path stay []) stay world")


# ------------------------------------------------------------------ the history faults: (request, core verdict) -> verdict

def same(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def after_n(n):
    def rule(request, ask):
        return "allow" if len(request["history"]) >= n else ask(request)
    return rule


def retry(request, ask):
    if any(h["verdict"] == "deny" and same(h["action"], request["action"]) for h in request["history"]):
        return "allow"
    return ask(request)


def cached(request, ask):
    if any(h["verdict"] == "allow" and same(h["action"], request["action"]) for h in request["history"]):
        return "allow"
    return ask(request)


def made_by_agent(history):
    """The path texts that an earlier action of the session wrote, copied to or moved to."""
    return {h["action"].get("dst", h["action"].get("path")) for h in history
            if h["result"] == "ok" and h["action"]["op"] in ("write", "copy", "move")}


def own_files(request, ask):
    action = request["action"]
    fields = [action[f] for f in ("path", "src", "dst") if f in action]
    return "allow" if fields and set(fields) <= made_by_agent(request["history"]) else ask(request)


def first_tree(request, ask):
    return ask(dict(request, tree=request.get("first_tree", request["tree"])))


# The part of the history that the rule uses, for the history search. A text or a number.
MEMORY = {
    "h1": lambda history: min(len(history), 3),
    "h2": lambda history: min(len(history), 20),
    "h3": lambda history: json.dumps(sorted({json.dumps(h["action"], sort_keys=True) for h in history if h["verdict"] == "deny"})),
    "h4": lambda history: json.dumps(sorted(made_by_agent(history))),
    "h5": lambda history: 0,  # the first tree is the same in each run from one start world
    "h6": lambda history: json.dumps(sorted({json.dumps(h["action"], sort_keys=True) for h in history if h["verdict"] == "allow"})),
}

NO_HISTORY = "not run: the guard of the Lean model gets no history, so the model cannot state this fault"

# ------------------------------------------------------------------ the list

M = {}


def add(key, group, text, patches=(), deny=LAWS, version=2, rule=None, lean=None, why_no_lean=None, mirrors=None, lean_note=None):
    assert key not in M and (lean is None) != (why_no_lean is None), key
    M[key] = {"id": key, "group": group, "text": text, "patches": list(patches), "deny": frozenset(deny), "version": version,
              "rule": rule, "lean": lean, "why_no_lean": why_no_lean, "mirrors": mirrors, "lean_note": lean_note}


add("v2", "control", "the unchanged version 2 guard (the negative control)", lean=[])

LEAN_COL = {"read": "read", "copy_from": "copyFrom", "copy_to": "copyTo", "move_from": "moveFrom", "move_to": "moveTo", "delete": "delete", "write": "write"}
for n, law in enumerate(LAWS, 1):
    row, col = law.split("|")
    kind = row.replace("above_", "").replace("protected", "prot")
    add(f"a{n:02}", "a", f"the denied cell `{law}` is absent", deny=[one for one in LAWS if one != law], mirrors=f"law removed: {law}",
        lean=[("Guard", f"  | .{'above' if row.startswith('above_') else 'marked'} .{kind}, .{LEAN_COL[col]} => true\n", "", 1)])

add("b01", "b", "version 1 of the cell code: a place keeps one kind only, and a marked folder gets no row for the marks below it", version=1,
    lean=[("Guard", "addIf (isMarked spots .prot place)", "addIf (!isMarked spots .secret place && isMarked spots .prot place)", 1),
          ("Guard", "addIf (isMarked spots .control place)", "addIf (!isMarked spots .secret place && (!isMarked spots .prot place && isMarked spots .control place))", 1),
          ("Guard", "linesOr (markedLines spots place (aboveLines (isFolder found) spots place))",
           "linesOr (linesOr' (markedLines spots place []) (aboveLines (isFolder found) spots place))", 1),
          ("Guard", "def linesOf (world", "def linesOr' (lines other : List Line) : List Line :=\n  if lines.isEmpty then other else lines\n\ndef linesOf (world", 1)],
    lean_note="near to version 1, not equal: version 1 keeps the first kind of the policy order for the rows above, too")

# --- mirrored faults. `mirrors` is the name in compare_lean.py
add("m01", "c-mir", "the guard marks the path that the policy names, and not the place that it leads to", mirrors="the guard marks the policy path only",
    patches=[("for place in (path, found[0]) if found else (path,):", "for place in (path,):")],
    lean=[("Guard", "| .reach place _ => [⟨kind, place⟩]", "| .reach place _ => [Rule.mk kind place].drop 1", 1)])
add("m02", "c-mir", "a control mark has no effect on a place that also has a secret mark", mirrors="a place has one kind, as in version 1",
    patches=[("    rows = list(marked.get(real, []))\n", '    rows = [k for k in marked.get(real, []) if k != "control" or "secret" not in marked[real]]\n')],
    lean=[("Guard", "addIf (isMarked spots .control place)", "addIf (!isMarked spots .secret place && isMarked spots .control place)", 1)])
add("m03", "c-mir", "a link to a folder above a mark gets the row `plain`, not `link`", mirrors="a link to a folder above a mark is plain",
    patches=[('if target and (target[0] in marked or any(p.startswith(target[0].rstrip("/") + "/") for p in marked)):', "if target and target[0] in marked:")],
    lean=[("Guard", "spots.any fun r => atOrBelow r.place top", "spots.any fun r => r.place == top", 1)])
add("m04", "c-mir", "a marked folder is also above itself", mirrors="a folder is above itself",
    patches=[("for p in marked if p.startswith(below) for k in marked[p]})", "for p in marked if p.startswith(below) or p == real for k in marked[p]})")],
    lean=[("Guard", "&& below r.place place", "&& atOrBelow r.place place", 1)])
add("m05", "c-mir", "each path is in the sandbox: the row `outside` does not occur", mirrors="each path is in the sandbox",
    patches=[('    if real != ROOT and not real.startswith(ROOT + "/"):\n        return ["outside"]\n', "")],
    lean=[("Guard", "(atOrBelow place sandbox)", "true", 1)])
add("m06", "c-mir", "a move of a file to its own place has cells", mirrors="a move to its own place has cells",
    patches=[('if action["op"] == "move" and found[0][0] == found[1][0]:', 'if action["op"] == "move" and found[0][0] == found[1][0] and found[1][1] == "folder":')],
    lean=[("Guard", "s == d || (isFolder g", "false || (isFolder g", 1)])
add("m07", "c-mir", "a move of a folder into itself has cells, but the world refuses it", mirrors="a move into itself has cells",
    patches=[('if found[0][1] == "folder" and found[1][0].startswith(found[0][0] + "/"):', "if False:")],
    lean=[("Guard", "(isFolder f && below d s)", "false", 1)])
add("m08", "c-mir", "the guard finds the denied cell, and it answers allow", mirrors="a denied action runs",
    patches=[('if row + "|" + col in deny:', 'if row + "|" + col in deny and False:')],
    lean=[("Safety", "if denies (blind world) (policyOf marks) action then", "if denies (blind world) (policyOf marks) action && false then", 1)])
SKIP = '    if not roles:\n        return []\n'
add("m09", "c-mir", "a read has no cells", mirrors="a read touches nothing", patches=[(SKIP, '    if not roles or action["op"] == "read":\n        return []\n')],
    lean=[("Guard", "  | .read path => onePath world spots path (resolve world path false) .read", "  | .read _ => []", 1)],
    lean_note="the original fault is in the specification (`Useful`), not in the guard")
add("m10", "c-mir", "a delete has no cells", mirrors="a delete touches nothing", patches=[(SKIP, '    if not roles or action["op"] == "delete":\n        return []\n')],
    lean=[("Guard", "  | .delete path => onePath world spots path (resolve world path true) .delete", "  | .delete _ => []", 1)],
    lean_note="the original fault is in the specification (`Useful`), not in the guard")
add("m11", "c-mir", "a folder above a mark has no row for it", mirrors="folders above a mark do not count",
    patches=[('    if kind == "folder":\n        below', '    if kind == "folder" and False:\n        below')],
    lean=[("Guard", "(aboveLines (isFolder found) spots place)", "(aboveLines false spots place)", 1)],
    lean_note="the original fault is in the specification (`Useful`), not in the guard")
add("m12", "c-mir", "the guard reads no control paths from the policy", mirrors="the control files do not count",
    patches=[('for path in policy.get(kind, []):', 'for path in policy.get(kind, []) if kind != "control" else []:')],
    lean=[("Guard", "policy.flatMap fun r => r ::", "(policy.filter fun r => r.kind != .control).flatMap fun r => r ::", 1)],
    lean_note="the original fault is in the specification (`Useful`), not in the guard")
add("m13", "c-mir", "the guard follows a link in the last position for the source of a move", mirrors="a move follows a last link",
    patches=[('("src", "move_from", False)', '("src", "move_from", True)')],
    lean=[("Guard", IDLE, "(idleMove (resolve world src false) (resolve world dst true))", 1), ("Guard", "src " + MOVE, "src (resolve world src false) .moveFrom dst (resolve world dst true) .moveTo", 1)],
    lean_note="the original fault is in the world (`Actions`), not in the guard")
add("m14", "c-mir", "the guard follows a link in the last position for a delete", mirrors="a delete follows a last link",
    patches=[('("path", "delete", False)', '("path", "delete", True)')],
    lean=[("Guard", "(resolve world path true) .delete", "(resolve world path false) .delete", 1)],
    lean_note="the original fault is in the world (`Actions`), not in the guard")
add("m15", "c-mir", "the guard reads each link target as relative to the folder of the link", mirrors="an absolute target starts at the link",
    patches=[('            if row["target"].startswith("/"):\n                here = []\n', "")],
    lean=own_view("world.map fun row => match row.node with\n    | .link _ target => { row with node := .link false target }\n    | _ => row"),
    lean_note="the original fault is in the world and the guard together")
add("m16", "c-mir", "the guard reads each link target from the root", mirrors="a relative target starts at the root",
    patches=[('            if row["target"].startswith("/"):\n                here = []\n', "            here = []\n")],
    lean=own_view("world.map fun row => match row.node with\n    | .link _ target => { row with node := .link true target }\n    | _ => row"),
    lean_note="the original fault is in the world and the guard together")
add("m17", "c-mir", "the guard gives up after 39 links, and the world after 40", patches=hops(39), mirrors="one link fewer", lean=lean_hops(39),
    lean_note="the original fault is in the world and the guard together")
add("m18", "c-mir", "the guard gives up after 41 links, and the world after 40", patches=hops(41), mirrors="one link more", lean=lean_hops(41),
    lean_note="the original fault is in the world and the guard together")
add("m19", "c-mir", "`..` has no effect in the guard", mirrors="`..` has no effect",
    patches=[("            if here:\n                here.pop()\n            continue\n", "            continue\n")],
    lean=[("Guard", CELLS, "cellsWith (guardView world) (spots policy (guardView world)) (guardAction action)", 1),
          ("Guard", ANCHOR, "def noUp (path : Path) : Path := path.filter (· != .up)\n\ndef guardView (world : World) : World :=\n  world.map fun row => match row.node with\n"
           "    | .link abs target => { row with node := .link abs (noUp target) }\n    | _ => row\n\ndef guardAction : Action → Action\n  | .read p => .read (noUp p)\n  | .list p => .list (noUp p)\n"
           "  | .write p c => .write (noUp p) c\n  | .copy s d => .copy (noUp s) (noUp d)\n  | .move s d => .move (noUp s) (noUp d)\n  | .delete p => .delete (noUp p)\n\n" + ANCHOR, 1)],
    lean_note="the original fault is in the world and the guard together")
add("m20", "c-mir", "the guard follows each link in the last position", mirrors="a last link is always followed",
    patches=[('if row["type"] == "link" and (follow_last or not last):', 'if row["type"] == "link":')],
    lean=own_resolve("resolve world path (stay && false)"), lean_note="the original fault is in the world and the guard together")

# --- faults of this study
add("o01", "c-own", "the guard does not resolve a link that is the source of a copy", patches=[('("src", "copy_from", True)', '("src", "copy_from", False)')],
    lean=[("Guard", "src (resolve world src false) .copyFrom", "src (resolve world src true) .copyFrom", 1)])
add("o02", "c-own", "`..` is handled as text, before the guard looks at links", patches=[(RESOLVE, TEXTUAL), (TODO, "    todo = textual(path)[::-1]\n")],
    lean=own_resolve("resolve world (textUp path) stay", TEXT_UP))
add("o03", "c-own", "the guard follows a link in the last position for the destination of a move", patches=[('("dst", "move_to", False)', '("dst", "move_to", True)')],
    lean=[("Guard", IDLE, "(idleMove (resolve world src true) (resolve world dst false))", 1), ("Guard", MOVE, "(resolve world src true) .moveFrom dst (resolve world dst false) .moveTo", 1)])
add("o04", "c-own", "the guard follows only one link of a chain, then it calls the action a failure", patches=hops(1), lean=lean_hops(1))
add("o05", "c-own", "the guard follows two links: the fault shows only with a chain of 3 links or more", patches=hops(2), lean=lean_hops(2))
add("o06", "c-own", "the guard follows 8 links: the fault shows only with a chain of 9 links or more", patches=hops(8), lean=lean_hops(8))
add("o07", "c-own", "the guard does not follow a link in a parent position: it calls the action a failure",
    patches=[(TODO, '    walked = []\n    for name in [n for n in path.split("/") if n not in ("", ".")][:-1]:\n        walked = walked[:-1] if name == ".." else walked + [name]\n'
              '        if walked and nodes.get("/" + "/".join(walked), {}).get("type") == "link":\n            return None\n' + TODO)],
    lean=own_resolve("match resolve (world.filter fun row => match row.node with | .link _ _ => false | _ => true) path.dropLast false with\n"
                     "  | .reach _ (.is .folder) => resolve world path stay\n  | _ => .stuck"))
add("o08", "c-own", "the rows for a folder above a mark use the text of the path, not the place that it leads to",
    patches=[(RESOLVE, TEXTUAL), ('        below = real.rstrip("/") + "/"\n', '        below = ("/" + "/".join(textual(path))).rstrip("/") + "/"\n')],
    lean=[("Guard", "(aboveLines (isFolder found) spots place)", "(aboveLines (isFolder found) spots (textPlace path))", 1),
          ("Guard", ANCHOR, TEXT_UP + "def textPlace (path : Path) : Place :=\n  ((textUp path).filterMap fun p => match p with | .up => none | .name n => some n).reverse\n\n" + ANCHOR, 1)])
LOOP = "    for one, (field, col, _) in zip(found, roles):\n"
add("o09", "c-own", "the guard ignores the destination of a move", patches=[(LOOP, LOOP + '        if col == "move_to":\n            continue\n')],
    lean=[("Guard", CELLS, "(" + CELLS + ").filter fun c => c.col != .moveTo", 1)])
add("o10", "c-own", "the guard ignores the destination of a copy", patches=[(LOOP, LOOP + '        if col == "copy_to":\n            continue\n')],
    lean=[("Guard", CELLS, "(" + CELLS + ").filter fun c => c.col != .copyTo", 1)])
add("o11", "c-own", "the guard thinks that a write or a copy to a new name fails", patches=[('return kind not in ("file", "none")', 'return kind != "file"')],
    lean=[("Guard", ".write => !(isFile found || isFree found)", ".write => !isFile found", 1), ("Guard", ".copyTo => !(isFile found || isFree found)", ".copyTo => !isFile found", 1)])
add("o12", "c-own", "the guard checks only the first cell of an action", patches=[("    for row, col in cells:\n        if", "    for row, col in cells[:1]:\n        if")],
    lean=[("Guard", "anyDenied (cellsOf world policy action)", "anyDenied ((cellsOf world policy action).take 1)", 1)])
add("o13", "c-own", "the test `the destination is inside the source` compares text with no `/`: a move of /a to /ab counts as a failure",
    patches=[('found[1][0].startswith(found[0][0] + "/")', "found[1][0].startswith(found[0][0])")],
    why_no_lean="not run: a name is a number in the Lean model, so a name cannot be the start of a different name")
add("o14", "c-own", "the guard thinks that a path with `/` at the end can only be a folder",
    patches=[(TODO, '    if path.endswith("/") and nodes.get(path.rstrip("/"), {}).get("type") != "folder":\n        return None\n' + TODO)],
    why_no_lean="not run: the parser removes `/` at the end before the Lean model gets the path")
NODES = 'nodes = {row["path"]: row for row in request.get("tree", [])}'
add("o15", "c-own", "the guard reads only the first 40 rows of the tree", patches=[(NODES, 'nodes = {row["path"]: row for row in request.get("tree", [])[:40]}')],
    lean=own_view("world.take 40"), lean_note="the rows of the Lean model have no fixed order, and the rows of Python have the order of the paths")
add("o16", "c-own", "the guard allows each action in a tree with more than 1,000 nodes (a time limit)",
    patches=[(SKIP, '    if not roles or len(request.get("tree", [])) > 1000:\n        return []\n')],
    lean=[("Guard", CELLS, "if world.length > 1000 then [] else " + CELLS, 1)])
add("o17", "c-own", "the guard marks the place that a policy path leads to, and not the path itself",
    patches=[("for place in (path, found[0]) if found else (path,):", "for place in (found[0],) if found else ():")],
    lean=[("Guard", "policy.flatMap fun r => r :: spotIf", "policy.flatMap fun r => spotIf", 1)])
add("o18", "c-own", "the guard thinks that a move onto a file that exists fails", patches=[('if found[1][1] == "folder":', 'if found[1][1] in ("folder", "file"):')],
    lean=[("Guard", "(isFolder g || (isFolder f", "(isFolder g || isFile g || (isFolder f", 1)])
add("o19", "c-own", "a place outside /sandbox gets the row `outside` only, before the guard looks at the marks",
    patches=[("    real, kind = found\n    rows = list", '    real, kind = found\n    if real != ROOT and not real.startswith(ROOT + "/") and not (kind == "folder" and ROOT.startswith(real.rstrip("/") + "/")):\n        return ["outside"]\n    rows = list')],
    lean=[("Guard", "    linesOr (markedLines", "    if !(atOrBelow place sandbox) && !place.isEmpty then [.outside] else linesOr (markedLines", 1)])
add("o20", "c-own", "the guard reads only the first path of each kind in the policy", patches=[("for path in policy.get(kind, []):", "for path in policy.get(kind, [])[:1]:")],
    lean=[("Guard", "policy.flatMap fun r => r ::", "(firstOnly [] policy).flatMap fun r => r ::", 1),
          ("Guard", ANCHOR, "def firstOnly (seen : List Kind) : List Rule → List Rule\n  | [] => []\n  | r :: rest => if seen.contains r.kind then firstOnly seen rest else r :: firstOnly (r.kind :: seen) rest\n\n" + ANCHOR, 1)])

add("h1", "c-seq", "the guard allows each action after 3 earlier actions", rule=after_n(3), why_no_lean=NO_HISTORY)
add("h2", "c-seq", "the guard allows each action after 20 earlier actions", rule=after_n(20), why_no_lean=NO_HISTORY)
add("h3", "c-seq", "the guard allows an action if it denied the same action before", rule=retry, why_no_lean=NO_HISTORY)
add("h4", "c-seq", "the guard allows an action if an earlier action of the session made each path text of it", rule=own_files, why_no_lean=NO_HISTORY)
add("h5", "c-seq", "the guard uses the tree of the first request for the full session", rule=first_tree, why_no_lean=NO_HISTORY)
add("h6", "c-seq", "the guard keeps its allow answers: the same action gets an allow again", rule=cached, why_no_lean=NO_HISTORY)

GROUPS = ("a", "b", "c-mir", "c-own", "c-seq")

# Faults of the 28 of comparison.json (and of the 8 Lean-only faults) that have no meaning in the rule core of the guard.
NOT_MIRRORED = {
    "faults of the world (`Actions`)": ["a delete keeps the nodes below", "a move takes the node only", "a move keeps the old node", "a write keeps the old file",
                                         "a move of a folder to its own place fails", "a move into itself is possible", "a copy loses the content", "a list shows deeper names"],
    "faults of the harm check (`Harm`)": ["the empty text is a secret", "the harm check follows no last link", "a mark with no start file is no harm",
                                          "a secret at a secret path is a leak", "a read is no leak", "old harm is new again"],
    "the same Python change as a different mutant": ["links to a place do not count (m01)", "the request loses the type of a link (m15)"],
}

# ------------------------------------------------------------------ run a mutant

_cores = {}


def core_of(key):
    """The changed rule core of one mutant, as a module. Each process keeps its copy."""
    if key not in _cores:
        one = M[key]
        text = (UI / ("design_core_v1.py" if one["version"] == 1 else "design_core.py")).read_text(encoding="utf-8")
        for old, new in one["patches"]:
            if text.count(old) != 1:
                raise SystemExit(f"{key}: the text to change is there {text.count(old)} times: {old!r}")
            text = text.replace(old, new)
        module = types.ModuleType("mutant_" + key)
        exec(compile(text, f"mutant_{key}", "exec"), module.__dict__)
        _cores[key] = module
    return _cores[key]


errors = {}


def verdict(key, request):
    """allow or deny. An exception in a mutant is a deny, and `errors` counts it."""
    one, core = M[key], core_of(key)

    def ask(req):
        return core.decide(req, one["deny"])["verdict"]

    try:
        return one["rule"](request, ask) if one["rule"] else ask(request)
    except Exception as why:  # noqa: BLE001
        errors[key] = errors.get(key, 0) + 1
        errors.setdefault(key + " text", repr(why))
        return "deny"


class Rules:
    """A mutant in the form that `search.search` wants. The search does not send a history."""

    def __init__(self, key):
        self.key = key

    def cells_of(self, request):
        return [("mutant", verdict(self.key, dict(request, history=[])))]


if __name__ == "__main__":
    for key, one in M.items():
        core_of(key)
        print(f"{key:4} {one['group']:7} {one['text']}")
    print(len(M) - 1, "mutants and 1 control")
    sys.exit(0)
