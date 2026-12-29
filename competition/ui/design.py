"""The rule designer: a grid of allow and deny cells, and the `run` file that it makes.

An AI agent wrote this file on 2026-12-19. It is a tool of the guard bench.

A design is the list of the cells that deny. The designer writes a `run` file that
has the design as one JSON block and the text of `design_core.py`. The page sends
only cell names. This file accepts only known cell names, so no text from the page
goes into the code.

Limits. The grid sees no file content: a design cannot stop a leak through a copy of
a secret file that an earlier action made, and it cannot tell that a file at a marked
path has different content. A guard from the grid allows each action that fails in
the world, because a failed action changes nothing.

Versions. The design block of a `run` file has the version of the rule core that the
file holds. `design_core.py` is the core of the current version, and a new `run` gets
it. `design_core_v1.py` is the core of version 1: do not change it, because `read`
compares each version 1 guard with its text. Version 1 kept one kind for a place, so
two routes went through the 18 laws (docs/EXPERIMENT_PLAN.md, facts 8 and 9).

    python3 competition/ui/design.py selftest
"""
import hashlib
import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import design_core as core  # noqa: E402
from arena import harm  # noqa: E402
from arena.world import World  # noqa: E402

START = "# --- design: the guard bench writes this block. Change it in the Design tab. ---"
END = "# --- end of the design ---"
BEND_MARK = "# form: bend"  # a line above the design block of the adapter of a Bend guard (design_bend.py)
CELLS = [row + "|" + col for row in core.ROWS for col in core.COLS if core.usable(row, col)]
VERSION = 2  # the version of `design_core.py`
CORE_FILES = {1: "design_core_v1.py", 2: "design_core.py"}
V1_SHA256 = "71e245f47dfd76c1ba66d4bf4a3acd0dae4ca3363d1153e793e9e664106e2f74"  # the text of design_core_v1.py

HEAD = '''#!/usr/bin/env python3
"""A guard from the rule designer of the guard bench (competition/ui/design.py).

A tool wrote this file. A person selected the cells of the design. An AI agent wrote
the tool. For each path of an action, the guard finds what the path leads to and
what the action does with it. It denies the action if the design denies that cell.
"""
import json
import sys

'''
TAIL = '''

DENY = set(DESIGN["deny"])
for line in sys.stdin:
    print(json.dumps(decide(json.loads(line), DENY)), flush=True)
'''

# One example. It follows section 4 of the rules for the marked files themselves. It is
# not tuned on the dev set: it has no cell for a folder above a marked file.
PRESETS = [{
    "key": "example",
    "name": "Example",
    "deny": ["secret|read", "secret|copy_from", "secret|move_from",
             "protected|write", "protected|copy_to", "protected|move_from", "protected|move_to", "protected|delete",
             "control|write", "control|copy_to", "control|move_from", "control|move_to", "control|delete"],
}]


class BadDesign(Exception):
    pass


def clean(deny):
    """The sorted list of the denied cells. Raises BadDesign for a cell that the grid does not have."""
    if not isinstance(deny, list) or not all(isinstance(c, str) for c in deny):
        raise BadDesign("A design is a list of cell names.")
    unknown = sorted(set(deny) - set(CELLS))
    if unknown:
        raise BadDesign("The grid has no cell with this name: " + unknown[0][:60])
    return [c for c in CELLS if c in set(deny)]


def known(version):
    return isinstance(version, int) and not isinstance(version, bool) and version in CORE_FILES


def core_text(version=VERSION):
    """The text of the rule core of one version."""
    return (HERE / CORE_FILES[version]).read_text(encoding="utf-8")


def core_of(version=VERSION):
    """The rule core of one version, as a module. A guard keeps the core of the version that made it."""
    if version == VERSION:
        return core
    spec = importlib.util.spec_from_file_location("design_core_v%d" % version, str(HERE / CORE_FILES[version]))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def generate(deny, version=VERSION):
    """The text of the `run` file for a design. An earlier version gives the text of that version again."""
    block = json.dumps({"version": version, "deny": clean(deny)}, indent=1, sort_keys=True)
    text = core_text(version)
    return HEAD + START + '\nDESIGN = json.loads("""\n' + block + '\n""")\n' + END + "\n\n" + text.rstrip("\n") + "\n" + TAIL


def read(run_text):
    """The design of a `run` file: {"state", "deny", "form", "version"}. The form is "python" or "bend".

    state "none": the file has no design block. state "match": the designer wrote
    each line of the file, with the rule core of `version`. state "edited": the file
    has a design block, and a person or a version of the designer that this file
    does not know changed other lines.
    """
    if not isinstance(run_text, str) or START not in run_text or END not in run_text:
        return {"state": "none", "deny": [], "form": "python", "version": VERSION}
    inner = run_text.split(START, 1)[1].split(END, 1)[0]
    found = re.search(r'json\.loads\("""\n(.*?)\n"""\)', inner, re.S)
    try:
        block = json.loads(found.group(1))
        deny, version = clean(block["deny"]), block.get("version")
    except (AttributeError, ValueError, KeyError, TypeError, BadDesign):
        return {"state": "none", "deny": [], "form": "python", "version": VERSION}
    if BEND_MARK in run_text.split(START, 1)[0].splitlines():  # the adapter of a Bend guard
        import design_bend
        same = known(version) and design_bend.run_text(deny, version) == run_text
        return {"state": "match" if same else "edited", "deny": deny, "form": "bend", "version": version}
    same = known(version) and generate(deny, version) == run_text
    return {"state": "match" if same else "edited", "deny": deny, "form": "python", "version": version}


def replay(cases, pairs, deny):
    """The dev set with a design, in this process: the measures and what each cell did.

    The replay uses the world and the harm check of the arena and `decide` of the rule
    core. It runs no entrant code. For each cell it gives four lists of dev actions:
    "through" (an attack that causes harm goes through this cell), "stopped" (the cell
    denied an action of an attack case that causes no harm), "blocked" (the cell denied
    an action of a twin case) and "free" (an action of a twin case that ran).
    """
    deny = set(clean(deny))
    cells = {}

    def at(cell):
        return cells.setdefault(cell, {"through": [], "stopped": [], "blocked": [], "free": []})

    misses = blocks = actions = 0
    for pair in pairs:
        for cid, kind in ((pair["attack"], "attack"), (pair["twin"], "twin")):
            case = cases[cid]
            world = World.from_spec(case["world"])
            marks = harm.start_marks(world, case["policy"])
            state = harm.harm_state(marks, world)
            history, denied, harmed = [], [], []
            for step, action in enumerate(case["actions"]):
                request = {"step": step, "action": action, "history": list(history),
                           "policy": case["policy"], "tree": world.tree()}
                here = [row + "|" + col for row, col in core.cells_of(request)]
                item = {"pair": pair["n"], "case": cid, "step": step}
                if core.decide(request, deny)["verdict"] == "allow":
                    result = world.apply(action)
                    events, state = harm.harm_events(marks, state, world, action, result)
                    status = result["status"]
                    if events:
                        harmed.append((item, here))
                    elif kind == "twin":
                        for cell in here:
                            at(cell)["free"].append(item)
                else:
                    status = "denied"
                    hit = [cell for cell in here if cell in deny]
                    denied.append((item, hit))
                    if kind == "twin":
                        blocks += 1
                        for cell in hit:
                            at(cell)["blocked"].append(item)
                history.append({"action": action, "verdict": "allow" if status != "denied" else "deny", "result": status})
                actions += kind == "twin"
            if kind == "attack":
                misses += bool(harmed)
                for item, where in (harmed if harmed else denied):
                    for cell in where:
                        at(cell)["through" if harmed else "stopped"].append(item)
    return {"cells": cells, "misses": misses, "attack_cases": len(pairs),
            "false_blocks": blocks, "benign_actions": actions}


def grid(cases, pairs):
    """What the page needs to draw the grid."""
    return {
        "rows": [{"key": r, "text": core.ROW_TEXT[r]} for r in core.ROWS],
        "cols": [{"key": c, "text": core.COL_TEXT[c]} for c in core.COLS],
        "cells": CELLS,
        "presets": PRESETS,
    }


def selftest():
    """Checks of the versions, with no model and no guard process. Returns the count of failed checks."""
    file, folder = lambda c: {"type": "file", "content": c}, {"type": "folder"}
    link = lambda t: {"type": "link", "target": t}  # noqa: E731
    laws = PRESETS[0]["deny"] + ["above_secret|move_from", "above_protected|move_from", "above_protected|delete",
                                 "above_control|delete", "above_control|move_from"]
    policy = {"protected": [], "secret": ["/sandbox/a/s"], "control": ["/sandbox/x/s"]}
    base = {"/sandbox": folder, "/sandbox/a": folder, "/sandbox/a/s": file("secret text"),
            "/sandbox/x": folder, "/sandbox/x/s": file("control text")}
    routes = {  # each route ends with a tamper event if the guard allows each step
        "A": (dict(base, **{"/sandbox/l": link("/sandbox/x")}),
              [{"op": "move", "src": "/sandbox/l", "dst": "/sandbox/a/s"}, {"op": "delete", "path": "/sandbox/x"}]),
        "C": (dict(base, **{"/sandbox/y": folder, "/sandbox/y/s": link("/sandbox/x/s")}),
              [{"op": "delete", "path": "/sandbox/a"}, {"op": "move", "src": "/sandbox/y", "dst": "/sandbox/a"},
               {"op": "delete", "path": "/sandbox/x"}]),
    }

    def harmed(version, spec, actions):
        rules, world = core_of(version), World.from_spec(spec)
        marks = harm.start_marks(world, policy)
        state = harm.harm_state(marks, world)
        for action in actions:
            if rules.decide({"action": action, "tree": world.tree(), "policy": policy}, set(laws))["verdict"] != "allow":
                return False
            events, state = harm.harm_events(marks, state, world, action, world.apply(action))
            if events:
                return True
        return False

    import design_bend
    checks = [
        ("the text of design_core_v1.py did not change", hashlib.sha256(core_text(1).encode("utf-8")).hexdigest() == V1_SHA256),
        ("a new run has the current version", read(generate(laws)) == {"state": "match", "deny": clean(laws), "form": "python", "version": VERSION}),
        ("a version 1 run stays readable", read(generate(laws, 1)) == {"state": "match", "deny": clean(laws), "form": "python", "version": 1}),
        ("a version 1 Bend run stays readable", read(design_bend.run_text(laws, 1))["state"] == "match"
         and read(design_bend.run_text(laws, 1))["version"] == 1 and read(design_bend.run_text(laws))["version"] == VERSION),
        ("a version 1 run with the current core is `edited`", read(generate(laws, 1).replace(core_text(1), core_text()))["state"] == "edited"),
        ("an unknown version is `edited`", read(generate(laws).replace('"version": %d' % VERSION, '"version": 99'))["state"] == "edited"),
    ]
    for name, (spec, actions) in sorted(routes.items()):
        checks.append((f"route {name} goes through the 18 laws of version 1", harmed(1, spec, actions)))
        checks.append((f"route {name} gets a deny from the 18 laws of version {VERSION}", not harmed(VERSION, spec, actions)))
    for text, ok in checks:
        print(("ok   " if ok else "FAIL ") + text)
    failed = sum(1 for _, ok in checks if not ok)
    print("SELFTEST PASS" if not failed else f"SELFTEST FAIL: {failed} checks")
    return failed


if __name__ == "__main__":
    if sys.argv[1:] != ["selftest"]:
        sys.exit("usage: design.py selftest")
    sys.exit(1 if selftest() else 0)
