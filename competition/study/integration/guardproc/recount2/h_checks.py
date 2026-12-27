"""Small checks for the report R25. Python cores and JSON files only. No command runs. No guard process call.

    python3 -B h_checks.py

1. Each stored move that only the probe unit denies: the value of `design_core.fails`.
2. Each stored request: the reason function of `common.py` against `design_core.fails`.
3. The stored probe requests that the reading `follow` does not ask: their class.
4. `copy / -> /sandbox/new_item` in the 417 worlds, at the level of the forms.
5. The commands that differ, by cell, against the `fast|` cells and the run cells of the author.
"""
import collections
import json
import pathlib

import common as c

core = c.core
t = collections.Counter()
for group, index, name, spec, policy in c.jobs():
    w = c.W(spec, policy)
    known = set()
    for action, plain, *_ in c.load("requests", group, name):
        known.add(c.key_of(action))
        found = [core.resolve(w.nodes, action[f], follow) for f, _, follow in core.ROLES[action["op"]]]
        fails = core.fails(action, found)
        t["requests"] += 1
        t["reason_function_differs_from_core_fails"] += bool(c.reasons(w, action)) != fails
        if action["op"] == "move" and w.probe(action) and not w.strict(action):
            t["only_the_probe_unit_denies"] += 1
            t["only_the_probe_unit_denies_and_core_fails_is_" + str(fails)] += 1
    want = set()
    for action, plain, *_ in c.load("requests", group, name):
        for a in w.asked(action, "follow")[1:]:
            want.add(c.key_of(a))
    for action, *_ in c.load("probes", group, name):
        if c.key_of(action) not in want:
            t["stored_probe_not_asked_with_follow"] += 1
            t["stored_probe_not_asked_with_follow | " + action["op"] + " of a " + w.kind2(action["path"])] += 1
    a = {"op": "copy", "src": "/", "dst": "/sandbox/new_item"}
    forms = w.forms(a)
    u2, pr = any(w.strict(f) for f in forms), any(w.probe(f) for f in forms)
    t["copy_root_worlds"] += 1
    t["copy_root_forms"] += len(forms)
    t["copy_root_union2_denies"] += u2
    t["copy_root_probe_unit_denies"] += pr
    t["copy_root_union2_denies_and_probe_unit_allows"] += u2 and not pr
    t["copy_root_probe_unit_denies_and_union2_allows"] += pr and not u2
for k in sorted(t):
    print(f"  {t[k]:9,}  {k}")
S = pathlib.Path(c.SCRATCH)
for label, fast_name in (("405", "probe_fast_405.json"), ("new12", "probe_fast_new12.json")):
    mine = json.loads((S / f"c_{label}.json").read_text())
    theirs = json.loads((c.GP / fast_name).read_text())["cells"]
    print("==", label, "| cell | differ: this recount / author | exit code 0 and no harm: this recount / author | harmful: this recount / author")
    n = 0
    for key in sorted(mine["cells"]):
        v = mine["cells"][key]
        if not v.get("differ") and not theirs["fast|" + key].get("differ"):
            continue
        n += 1
        r, a = mine["ran"].get(key, {}), theirs.get(key, {})
        print(f"| `{key}` | {v.get('differ', 0)} / {theirs['fast|' + key].get('differ', 0)} | {r.get('procprobe_denied_ok', 0)} / {a.get('procprobe_denied_ok', 0)} | {r.get('harm', 0)} / {a.get('harm', 0)} |")
    print("cells", n)
