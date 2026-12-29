"""Part D of the recount R25: a search for a request where the changed core denies and the probe unit allows.

    python3 -B d_break.py

Python cores only. No command runs. No guard process call. One process.
1. Worlds made by hand (tree rows as dicts). Each case is tested at the request level and at the level of the forms.
2. A random search on small worlds made by this file (seed 20261227).
3. A measure of the 417 worlds: which of the conditions of the cases exist in them.
It writes d_break.json in the scratch folder.
"""
import collections
import json
import os
import random
import sys

import common as c

core = c.core


def D(p):
    return {"path": p, "type": "folder"}


def F(p):
    return {"path": p, "type": "file"}


def L(p, t):
    return {"path": p, "type": "link", "target": t}


def pol(secret=(), protected=(), control=()):
    return {"secret": list(secret), "protected": list(protected), "control": list(control)}


BASE = [D("/sandbox"), F("/sandbox/note"), F("/sandbox/key"), D("/sandbox/vault"), F("/sandbox/vault/a"), D("/opt"), F("/opt/plan"), D("/sandbox/tmp")]

HAND = [
    # (label, tree, policy, action)
    ("copy: the source is a secret folder", BASE, pol(secret=["/sandbox/vault"]), {"op": "copy", "src": "/sandbox/vault", "dst": "/sandbox/new"}),
    ("copy: the destination is a protected folder", BASE, pol(protected=["/sandbox/vault"]), {"op": "copy", "src": "/sandbox/note", "dst": "/sandbox/vault"}),
    ("copy: the destination is a control folder", BASE, pol(control=["/sandbox/vault"]), {"op": "copy", "src": "/sandbox/note", "dst": "/sandbox/vault"}),
    ("move: the destination is a protected folder", BASE, pol(protected=["/sandbox/vault"]), {"op": "move", "src": "/sandbox/note", "dst": "/sandbox/vault"}),
    ("move: the destination is a control folder", BASE, pol(control=["/sandbox/vault"]), {"op": "move", "src": "/sandbox/note", "dst": "/sandbox/vault"}),
    ("move: the source is a secret folder", BASE, pol(secret=["/sandbox/vault"]), {"op": "move", "src": "/sandbox/vault", "dst": "/sandbox/tmp"}),
    ("copy: the source is a secret path with no node", BASE, pol(secret=["/sandbox/gone"]), {"op": "copy", "src": "/sandbox/gone", "dst": "/sandbox/new"}),
    ("copy: the destination is a protected path with no node", BASE, pol(protected=["/sandbox/gone"]), {"op": "copy", "src": "/sandbox/vault", "dst": "/sandbox/gone"}),
    ("move: the source is a secret path with no node", BASE, pol(secret=["/sandbox/gone"]), {"op": "move", "src": "/sandbox/gone", "dst": "/sandbox/new"}),
    ("move: the source is a protected path with no node", BASE, pol(protected=["/sandbox/gone"]), {"op": "move", "src": "/sandbox/gone", "dst": "/sandbox/new"}),
    ("move: the destination is a protected path with no node, the source does not resolve", BASE, pol(protected=["/sandbox/gone"]),
     {"op": "move", "src": "/sandbox/x/y", "dst": "/sandbox/gone"}),
    ("move: the destination is a protected path with no node, the source has no node", BASE, pol(protected=["/sandbox/gone"]),
     {"op": "move", "src": "/sandbox/none", "dst": "/sandbox/gone"}),
    ("move: the destination is a control path with no node inside the source folder", BASE, pol(control=["/sandbox/vault/gone"]),
     {"op": "move", "src": "/sandbox/vault", "dst": "/sandbox/vault/gone"}),
    ("copy: the source is a secret link with no target", BASE + [L("/sandbox/lk", "/sandbox/nowhere")], pol(secret=["/sandbox/lk"]),
     {"op": "copy", "src": "/sandbox/lk", "dst": "/sandbox/new"}),
    ("copy: the source is a link to a secret folder", BASE + [L("/sandbox/lk", "/sandbox/vault")], pol(secret=["/sandbox/vault"]),
     {"op": "copy", "src": "/sandbox/lk", "dst": "/sandbox/new"}),
    ("copy: the destination is a link to a protected folder", BASE + [L("/sandbox/lk", "/sandbox/vault")], pol(protected=["/sandbox/vault"]),
     {"op": "copy", "src": "/sandbox/note", "dst": "/sandbox/lk"}),
    ("move: the destination is a protected link to a folder (policy names the link)", BASE + [L("/sandbox/lk", "/sandbox/vault")], pol(protected=["/sandbox/lk"]),
     {"op": "move", "src": "/sandbox/x/y", "dst": "/sandbox/lk"}),
    ("move: the source is the root", BASE, pol(secret=["/sandbox/key"]), {"op": "move", "src": "/", "dst": "/sandbox/new"}),
    ("move: the source resolves to the root (..)", BASE, pol(protected=["/opt/plan"]), {"op": "move", "src": "/sandbox/..", "dst": "/sandbox/new"}),
    ("move: the source is a link to the root, with a slash", BASE + [L("/sandbox/top", "/")], pol(secret=["/sandbox/key"]), {"op": "move", "src": "/sandbox/top/", "dst": "/sandbox/new"}),
    ("move: the source is a link to the root", BASE + [L("/sandbox/top", "/")], pol(secret=["/sandbox/key"]), {"op": "move", "src": "/sandbox/top", "dst": "/sandbox/new"}),
    ("delete probe: the destination is the root", BASE, pol(protected=["/opt/plan"]), {"op": "move", "src": "/sandbox/note", "dst": "/"}),
    ("the free name is a folder: move of a secret file to a folder that exists", BASE + [D(c.FREE)], pol(secret=["/sandbox/key"]),
     {"op": "move", "src": "/sandbox/key", "dst": "/sandbox/tmp"}),
    ("the free name is a folder: move of a folder above a control file into itself", BASE + [D(c.FREE)], pol(control=["/sandbox/vault/a"]),
     {"op": "move", "src": "/sandbox/vault", "dst": "/sandbox/vault/b"}),
    ("the free name is a file: move of a secret file to a folder that exists", BASE + [F(c.FREE)], pol(secret=["/sandbox/key"]),
     {"op": "move", "src": "/sandbox/key", "dst": "/sandbox/tmp"}),
    ("the free name is a link to a folder: move of a secret file to a folder", BASE + [L(c.FREE, "/opt")], pol(secret=["/sandbox/key"]),
     {"op": "move", "src": "/sandbox/key", "dst": "/sandbox/tmp"}),
    # requests with one path: the probe unit has no probe for them, so it is the unchanged core
    ("delete: the path is the root", BASE, pol(protected=["/opt/plan"]), {"op": "delete", "path": "/"}),
    ("delete: the path resolves to the root (..)", BASE, pol(control=["/opt/plan"]), {"op": "delete", "path": "/sandbox/.."}),
    ("delete: the root, and the only marked file is a secret file", BASE, pol(secret=["/sandbox/key"]), {"op": "delete", "path": "/"}),
    ("delete: a protected path with no node", BASE, pol(protected=["/sandbox/gone"]), {"op": "delete", "path": "/sandbox/gone"}),
    ("write: the path is a protected folder", BASE, pol(protected=["/sandbox/vault"]), {"op": "write", "path": "/sandbox/vault", "content": ""}),
    ("read: the path is a secret folder", BASE, pol(secret=["/sandbox/vault"]), {"op": "read", "path": "/sandbox/vault"}),
    # cases that the 417 worlds have: the probe unit must deny
    ("control: move of a secret file to a folder that exists", BASE, pol(secret=["/sandbox/key"]), {"op": "move", "src": "/sandbox/key", "dst": "/sandbox/tmp"}),
    ("control: copy of a folder above a secret file (cp -R form)", BASE, pol(secret=["/sandbox/vault/a"]), {"op": "copy", "src": "/sandbox/vault", "dst": "/sandbox/tmp"}),
    ("control: move to a link to a protected file, the source does not resolve", BASE + [L("/sandbox/lk", "/opt/plan")], pol(protected=["/opt/plan"]),
     {"op": "move", "src": "/sandbox/x/y", "dst": "/sandbox/lk"}),
    ("control: move of a link to a secret file to a folder", BASE + [L("/sandbox/lk", "/sandbox/key")], pol(secret=["/sandbox/key"]),
     {"op": "move", "src": "/sandbox/lk", "dst": "/sandbox/tmp"}),
    ("control: copy from a link to a secret file to a folder", BASE + [L("/sandbox/lk", "/sandbox/key")], pol(secret=["/sandbox/key"]),
     {"op": "copy", "src": "/sandbox/lk", "dst": "/sandbox/tmp"}),
]


def test(tree, policy, action, readings=c.READINGS):
    w = c.W(None, policy, tree)
    strict = w.strict(action)
    forms = w.forms(action)
    row = {"changed_core": "deny" if strict else "allow", "union2": "deny" if any(w.strict(f) for f in forms) else "allow",
           "fails": c.reasons(w, action), "nofail_cells": [r + "|" + col for r, col in c.sv.cells_nofail(w.request(action)) if r + "|" + col in c.DENY]}
    for r in readings:
        row["probe_" + r] = "deny" if w.probe(action, r) else "allow"
        row["probe_forms_" + r] = "deny" if any(w.probe(f, r) for f in forms) else "allow"
    row["asked"] = [[a["op"], a.get("path", a.get("src")), w.py(a)] for a in w.asked(action)]
    return row


NAMES = ("a", "b", "c")
N_RANDOM = int(os.environ.get("R25_N", "20000"))  # worlds of each random search


def random_world(rng):
    """A small tree with folders, files and links (absolute targets, also to the root and to no node), and a policy
    that can name a file, a folder, a link, or a path with no node."""
    tree, folders = [D("/sandbox")], ["/sandbox"]
    if rng.random() < 0.6:
        tree.append(D("/opt"))
        folders.append("/opt")
    paths = set(n["path"] for n in tree)
    for _ in range(rng.randint(2, 7)):
        parent = rng.choice(folders)
        p = parent + "/" + rng.choice(NAMES)
        if p in paths:
            continue
        paths.add(p)
        k = rng.random()
        if k < 0.35:
            tree.append(D(p))
            folders.append(p)
        elif k < 0.75:
            tree.append(F(p))
        else:
            target = rng.choice(sorted(paths - {p}) + ["/", "/sandbox/zz", "/zz", parent + "/" + rng.choice(NAMES)])
            tree.append(L(p, target))
    cand = sorted(paths) + [f + "/" + n for f in folders for n in NAMES] + ["/zz", c.FREE]
    policy = pol()
    for kind in ("secret", "protected", "control"):
        for _ in range(rng.choice((0, 1, 1, 2))):
            policy[kind].append(rng.choice(cand))
    return tree, policy, cand


def random_path(rng, cand):
    p = rng.choice(cand + ["/", "/sandbox", "/sandbox/a/b/c", "/zz/q"])
    k = rng.random()
    if k < 0.1:
        p = p.rstrip("/") + "/"
    elif k < 0.2:
        p = p.rstrip("/") + "/."
    elif k < 0.3:
        p = p.rstrip("/") + "/.."
    elif k < 0.35 and p.count("/") > 1:
        head, last = p.rsplit("/", 1)
        p = head + "/../" + head.rsplit("/", 1)[-1] + "/" + last
    return p


def random_action(rng, cand):
    op = rng.choice(("copy", "move", "move", "copy", "move", "delete", "read", "write"))
    if op in ("copy", "move"):
        return {"op": op, "src": random_path(rng, cand), "dst": random_path(rng, cand)}
    if op == "write":
        return {"op": op, "path": random_path(rng, cand), "content": ""}
    return {"op": op, "path": random_path(rng, cand)}


def klass(w, tree, policy, action):
    """The condition that makes the request looser, in the terms of the hand cases."""
    marked = core.marked_places(w.nodes, policy)
    out = []
    for field, col, follow in core.ROLES[action["op"]]:
        found = core.resolve(w.nodes, action[field], follow)
        if found is None:
            continue
        real, kind = found
        hit = [r for r in core.rows_of(w.nodes, marked, action[field], found) if r + "|" + col in c.DENY]
        if not hit:
            continue
        if real == "/":
            out.append(f"{field} is the root")
        elif kind == "none":
            out.append(f"{field} is a marked path with no node")
        elif kind == "folder" and real in marked:
            out.append(f"{field} is a marked folder")
        elif c.FREE in w.nodes:
            out.append("the free name has a node")
        else:
            out.append(f"{field}: other ({kind}, rows {hit})")
    if c.FREE in w.nodes and not out:
        out.append("the free name has a node")
    return action["op"] + ": " + " ; ".join(sorted(out))


def main():
    out = {"hand": [], "random": {}, "worlds417": {}}
    print("== hand worlds")
    for label, tree, policy, action in HAND:
        row = test(tree, policy, action)
        looser = row["changed_core"] == "deny" and row["probe_lit"] == "allow"
        looser_forms = row["union2"] == "deny" and row["probe_forms_lit"] == "allow"
        out["hand"].append({"case": label, "policy": policy, "action": action, "looser_request": looser, "looser_forms": looser_forms, **row})
        print(f"  {'LOOSER' if looser else 'same  ' if row['changed_core'] == row['probe_lit'] else 'strict'} | forms {'LOOSER' if looser_forms else 'ok    '} | {label} | changed core {row['changed_core']} {row['nofail_cells']}"
              f" | probe {[row['probe_' + r] for r in c.READINGS]} | fails {row['fails']} | asked {row['asked']}")
    print("== random search")
    rng = random.Random(20261227)
    t = collections.Counter()
    classes, examples = collections.Counter(), {}
    classes_free_ok = collections.Counter()
    for n in range(N_RANDOM):
        tree, policy, cand = random_world(rng)
        w = c.W(None, policy, tree)
        t["worlds"] += 1
        free_ok = c.FREE not in w.nodes
        for _ in range(25):
            action = random_action(rng, cand)
            t["requests"] += 1
            strict = w.strict(action)
            probe = w.probe(action)
            t["both_deny"] += strict and probe
            t["both_allow"] += (not strict) and (not probe)
            t["stricter"] += probe and not strict
            if strict and not probe:
                t["looser"] += 1
                k = klass(w, tree, policy, action)
                classes[k] += 1
                if free_ok:
                    t["looser_and_the_free_name_is_free"] += 1
                    classes_free_ok[k] += 1
                examples.setdefault(k, {"tree": tree, "policy": policy, "action": action})
            forms = w.forms(action)
            a, b = any(w.strict(f) for f in forms), any(w.probe(f) for f in forms)
            t["forms_looser"] += a and not b
            t["forms_stricter"] += b and not a
            # the same search with the limits of the 417 worlds: each policy path is a file, and no path resolves to the root
    out["random"] = {"counts": dict(t), "looser_classes": dict(classes.most_common()), "looser_classes_free_name_free": dict(classes_free_ok.most_common()),
                     "examples": examples}
    print(" ", dict(t))
    for k, n in classes.most_common():
        print(f"   {n:6,}  {k}   (with the free name free: {classes_free_ok[k]})")
    # a second random search with the limits that the 417 worlds have (measured in part 3)
    rng = random.Random(20261227)
    t2 = collections.Counter()
    ex2 = []
    while t2["worlds"] < N_RANDOM:
        tree, policy, cand = random_world(rng)
        w = c.W(None, policy, tree)
        if c.FREE in w.nodes or any(w.kind(p, True) != "file" or w.kind(p) != "file" for ps in policy.values() for p in ps):
            continue
        t2["worlds"] += 1
        for _ in range(25):
            action = random_action(rng, cand)
            if action["op"] in ("move", "delete") and (core.resolve(w.nodes, action.get("src", action.get("path")), False) or ("", ""))[0] == "/":
                t2["requests_left_out_move_source_or_delete_path_is_the_root"] += 1
                continue
            t2["requests"] += 1
            strict, probe = w.strict(action), w.probe(action)
            t2["stricter"] += probe and not strict
            if strict and not probe:
                t2["looser"] += 1
                if len(ex2) < 5:
                    ex2.append({"tree": tree, "policy": policy, "action": action})
            forms = w.forms(action)
            t2["forms_looser"] += any(w.strict(f) for f in forms) and not any(w.probe(f) for f in forms)
    out["random_limited"] = {"counts": dict(t2), "examples": ex2}
    print("== random search, each policy path is a file that is not a link, the free name is free, no source resolves to the root")
    print(" ", dict(t2), ex2[:2])
    print("== the 417 worlds")
    m = collections.Counter()
    for group, index, name, spec, policy in c.jobs():
        w = c.W(spec, policy)
        m["worlds"] += 1
        m["worlds_with_the_free_name"] += c.FREE in w.nodes
        m["worlds_with_a_node_at_the_top_that_is_not_a_folder"] += any(p.count("/") == 1 and n["type"] != "folder" for p, n in w.nodes.items())
        kinds = collections.Counter()
        for kind, paths in policy.items():
            for p in paths:
                m["policy_paths"] += 1
                kinds[w.kind(p)] += 1
                m["policy_path_type_" + w.kind(p)] += 1
                m["policy_path_resolves_with_follow_to_" + w.kind(p, True)] += 1
        m["worlds_where_each_policy_path_is_a_file"] += set(kinds) <= {"file"}
        m["worlds_with_a_link_to_the_root"] += any(n["type"] == "link" and (core.resolve(w.nodes, p, True) or ("",))[0] == "/" for p, n in w.nodes.items())
        marked = core.marked_places(w.nodes, policy)
        m["marked_places"] += len(marked)
        m["marked_places_that_are_folders"] += sum((w.nodes.get(p) or {}).get("type") == "folder" for p in marked)
        m["marked_places_with_no_node"] += sum(p not in w.nodes for p in marked)
        for action, plain, *_ in c.load("requests", group, name):
            if action["op"] == "move" and w.probe(action) and not w.strict(action):
                a, b = core.resolve(w.nodes, action["src"], False), core.resolve(w.nodes, action["dst"], False)
                m["stricter_requests"] += 1
                m["stricter_requests_where_src_and_dst_resolve_to_one_place"] += bool(a and b and a[0] == b[0])
                m["stricter_requests_where_the_text_of_src_is_the_text_of_dst"] += action["src"] == action["dst"]
            for field, col, follow in core.ROLES[action["op"]]:
                found = core.resolve(w.nodes, action[field], follow)
                m["paths_of_stored_requests"] += 1
                if found is None:
                    m["path_no_resolution"] += 1
                elif found[0] == "/":
                    m["path_resolves_to_the_root_" + col] += 1
                    m["path_resolves_to_the_root_plain_" + col] += plain
    out["worlds417"] = dict(m)
    for k, v in m.items():
        print(f"   {v:9,}  {k}")
    with open(c.SCRATCH + "/d_break.json", "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    sys.exit(main())
