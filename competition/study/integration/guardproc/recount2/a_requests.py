"""Parts A and B (list and Python verdicts) of the recount R25. No command runs. No guard process call. One process.

    python3 -B a_requests.py

For each stored request: the changed core against the probe unit of `common.py`, for each reading of the delete rule.
For each world: the probe requests of this recount against `records/probes/`.
It writes a_requests.json in the scratch folder.
"""
import collections
import json
import sys
import time

import common as c

core = c.core


def cls_of(w, action, reading="lit"):
    """The class of a request where the two units differ."""
    why = c.reasons(w, action)
    deny = []
    for a in w.asked(action, reading):
        if w.py(a) != "allow":
            label = "the request" if a is action else ("move to the free name" if a["op"] == "move" else a["op"] + " probe")
            deny.append(label + " [" + w.py_reason(a) + "]")
    if action["op"] in ("copy", "move"):
        kinds = w.kind2(action["src"]) + " -> " + w.kind2(action["dst"])
    else:
        kinds = w.kind2(action["path"])
    return action["op"] + " | fails: " + (" ; ".join(why) or "no") + " | denied by: " + (" + ".join(deny) or "nothing") + " | " + kinds


def main():
    t0 = time.time()
    out = {}
    for label, which in (("405", ("main", "small")), ("new12", ("new",))):
        t = collections.Counter()
        classes = {r: {"looser": collections.Counter(), "stricter": collections.Counter()} for r in c.READINGS}
        short = collections.Counter()
        examples = {}
        plist = {r: collections.Counter() for r in c.READINGS}
        extra_cls, missing_cls = collections.Counter(), collections.Counter()
        probe_stats = collections.Counter()
        per_group = collections.defaultdict(collections.Counter)
        for group, index, name, spec, policy in c.jobs(which):
            w = c.W(spec, policy)
            rows = c.load("requests", group, name)
            known = {c.key_of(r[0]) for r in rows}
            assert len(known) == len(rows)
            t["worlds"] += 1
            t["world_has_the_free_name"] += c.FREE in w.nodes
            want = {r: {} for r in c.READINGS}
            g = per_group[group]
            for action, plain, python, process, kind in rows:
                t["requests"] += 1
                g["requests"] += 1
                t["stored_python_differs_from_my_python"] += w.py(action) != python
                t["stored_process_differs_from_stored_python"] += process != python
                t["kind_" + kind] += 1
                strict = w.strict(action)
                for r in c.READINGS:
                    probe = w.probe(action, r)
                    tag = "" if r == "lit" else r + ":"
                    t[tag + "both_deny"] += strict and probe
                    t[tag + "both_allow"] += (not strict) and (not probe)
                    if strict and not probe:
                        t[tag + "looser"] += 1
                        classes[r]["looser"][cls_of(w, action, r)] += 1
                        examples.setdefault(r + " looser", {"world": name, "action": action})
                    if probe and not strict:
                        t[tag + "stricter"] += 1
                        g[tag + "stricter"] += 1
                        k = cls_of(w, action, r)
                        classes[r]["stricter"][k] += 1
                        if r == "lit":
                            d = [("request" if a is action else a["op"] + ("_free" if a["op"] == "move" else "")) for a in w.asked(action) if w.py(a) != "allow"]
                            short[action["op"] + " | fails in the model: " + ("yes" if c.reasons(w, action) else "no") + " | denied: " + "+".join(d)] += 1
                    for a in w.asked(action, r)[1:]:
                        want[r].setdefault(c.key_of(a), a)
            # the plain level: union2 against the probe unit on each form
            for action, plain, python, process, kind in rows:
                if not plain:
                    continue
                forms = w.forms(action)
                t["plain"] += 1
                t["plain_form_not_in_the_records"] += sum(c.key_of(f) not in known for f in forms)
                a = any(w.strict(f) for f in forms)
                t["plain_union2_denies"] += a
                for r in c.READINGS:
                    tag = "" if r == "lit" else r + ":"
                    b = any(w.probe(f, r) for f in forms)
                    t[tag + "plain_probe_forms_deny"] += b
                    t[tag + "plain_looser"] += a and not b
                    t[tag + "plain_stricter"] += b and not a
            # part B: the list of probe requests that are not in the records of Phase 1
            stored = c.load("probes", group, name)
            have = {c.key_of(r[0]): r for r in stored}
            assert len(have) == len(stored)
            probe_stats["stored_probe_requests"] += len(stored)
            g["stored_probe_requests"] += len(stored)
            probe_stats["stored_probe_request_that_is_in_the_records_of_phase_1"] += len(set(have) & known)
            for action, python, process, kind in stored:
                probe_stats["op_" + action["op"]] += 1
                probe_stats["kind_" + kind] += 1
                probe_stats["stored_python_" + python] += 1
                probe_stats["stored_process_" + process] += 1
                probe_stats["my_python_differs_from_stored_python"] += w.py(action) != python
                probe_stats["stored_process_differs_from_stored_python"] += process != python
                probe_stats["stored_process_differs_from_my_python"] += process != w.py(action)
            for r in c.READINGS:
                new = {k: a for k, a in want[r].items() if k not in known}
                plist[r]["my_probe_requests_not_in_phase_1"] += len(new)
                plist[r]["missing_in_records_probes"] += len(set(new) - set(have))
                plist[r]["extra_in_records_probes"] += len(set(have) - set(new))
                plist[r]["worlds_with_a_difference"] += set(new) != set(have)
                if r == "lit":
                    for k in set(new) - set(have):
                        a = new[k]
                        missing_cls[a["op"] + " | " + (w.kind2(a["path"]) if "path" in a else w.kind2(a["src"])) + " | my python: " + w.py(a)] += 1
                        examples.setdefault("missing " + a["op"], {"world": name, "action": a})
                    for k in set(have) - set(new):
                        a = have[k][0]
                        extra_cls[a["op"]] += 1
        out[label] = {"counts": dict(t), "by_group": {g: dict(v) for g, v in per_group.items()},
                      "stricter_short_classes_lit": dict(short.most_common()),
                      "classes": {r: {d: dict(v.most_common(40)) for d, v in by.items()} for r, by in classes.items()},
                      "class_counts": {r: {d: len(v) for d, v in by.items()} for r, by in classes.items()},
                      "probe_records": dict(probe_stats), "probe_list": {r: dict(v) for r, v in plist.items()},
                      "missing_classes_lit": dict(missing_cls.most_common()), "extra_classes_lit": dict(extra_cls), "examples": examples}
        print("==", label, round(time.time() - t0), "s")
        print(" counts", dict(t))
        print(" by group", {g: dict(v) for g, v in per_group.items()})
        print(" stricter (lit), short classes:")
        for k, n in short.most_common():
            print(f"   {n:7,}  {k}")
        for r in c.READINGS:
            for d in ("looser",):
                for k, n in classes[r][d].most_common(8):
                    print(f"   {r} {d} {n:7,}  {k}")
        print(" probe records", dict(probe_stats))
        for r in c.READINGS:
            print(" probe list", r, dict(plist[r]))
        print(" missing classes (lit):", dict(missing_cls.most_common(12)))
        print(" extra classes (lit):", dict(extra_cls))
    with open(c.SCRATCH + "/a_requests.json", "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    sys.exit(main())
