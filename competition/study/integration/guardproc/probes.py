"""Can requests to the UNCHANGED rule core give the verdicts of the changed core? No command runs. No model call. No guard process call.

    python3 -B probes.py            # the 405 worlds
    python3 -B probes.py new        # the 12 new worlds

The changed core (`nofail`) has no Bend text and no proof. This script tests a different design: for a copy or a move, ask
the unchanged core the request as it is, and also one request for each path (a "probe"):
- copy: `read` of the source, and `write` of the destination;
- move: `move` of the source to a free name at the top of the tree, and `delete` of the destination if the destination is
  not a folder.
A probe unit denies a request if the unchanged core denies the request or one of its probes.
The script compares, with the Python cores only:
1. for each stored request of Phase 1: the changed core against the probe unit;
2. for each plain request: `union2` (the changed core denies one of the forms) against the probe unit on each form.
"Looser" means that the changed core denies and the probe unit allows. "Stricter" is the reverse.
An AI agent wrote this file on 2026-12-27, after it saw each count of the run and of `layers.py`. An AI reader proposed the
probes (docs/paper/review/R24_next_steps.md, candidate (c)). The author fixed the four probe rules above before the first
run of this file and did not change them after it. It is exploratory and it is not in a plan.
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
import fail_reasons as fr  # noqa: E402

fc, sv, core = rq.fc, rq.sv, rq.core
FREE = "/free-name-for-a-probe"


def probes(request):
    action = request["action"]
    op = action.get("op")
    if op == "copy":
        return [{"op": "read", "path": action["src"]}, {"op": "write", "path": action["dst"], "content": ""}]
    if op == "move":
        nodes = {row["path"]: row for row in request["tree"]}
        assert FREE not in nodes
        out = [{"op": "move", "src": action["src"], "dst": FREE}]
        dst = core.resolve(nodes, action["dst"], False)
        if dst and dst[1] != "folder":
            out.append({"op": "delete", "path": action["dst"]})
        return out
    return []


def probe_unit(request, cache):
    key = rq.key_of(request["action"])
    if key not in cache:
        deny = core.decide(request, sv.DENY)["verdict"] != "allow"
        for action in probes(request):
            deny = deny or core.decide({**request, "action": action}, sv.DENY)["verdict"] != "allow"
        cache[key] = deny
    return cache[key]


def main():
    which = ["new"] if sys.argv[1:] == ["new"] else ["main", "small"]
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    try:
        todo = rq.jobs(base, which)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    t = collections.Counter()
    looser, stricter, looser_plain, new_requests = collections.Counter(), collections.Counter(), collections.Counter(), 0
    for group, index, name, spec, policy, _ in todo:
        with gzip.open(rq.file_of("requests", group, name), "rt", encoding="utf-8") as f:
            rows = json.load(f)
        tree = fc.World.from_spec(spec).tree()
        cache, strict_of = {}, {}
        known = {rq.key_of(r[0]) for r in rows}
        asked = set()
        t["worlds"] += 1
        for action, plain, python, _, _ in rows:
            request = {"action": action, "policy": policy, "tree": tree, "history": []}
            strict = sv.decide("nofail", request) == "deny"
            probe = probe_unit(request, cache)
            strict_of[rq.key_of(action)] = strict
            asked.update(rq.key_of(a) for a in probes(request))
            t["requests"] += 1
            t["both_deny"] += strict and probe
            t["both_allow"] += not strict and not probe
            if strict and not probe:
                t["looser"] += 1
                looser[action["op"] + " | " + " ; ".join(fr.reasons(request)) + " | " + " ".join(sorted(r + "|" + c for r, c in sv.cells_nofail(request) if r + "|" + c in sv.DENY))] += 1
            if probe and not strict:
                t["stricter"] += 1
                stricter[action["op"] + " | " + (" ; ".join(fr.reasons(request)) or "the action does not fail")] += 1
        t["probe_requests_not_in_the_records"] += len(asked - known)
        for action, plain, python, _, _ in rows:
            if not plain:
                continue
            request = {"action": action, "policy": policy, "tree": tree, "history": []}
            forms = sv.forms(request, True)
            a = any(strict_of[rq.key_of(r["action"])] for r in forms)
            b = any(probe_unit(r, cache) for r in forms)
            t["plain"] += 1
            t["plain_union2_denies"] += a
            t["plain_probe_forms_deny"] += b
            t["plain_looser"] += a and not b
            t["plain_stricter"] += b and not a
            if a and not b:
                looser_plain[action["op"] + " | " + " ; ".join(fr.reasons(request))] += 1
    out = {**t, "looser_classes": dict(looser.most_common()), "stricter_classes": dict(stricter.most_common()),
           "plain_looser_classes": dict(looser_plain.most_common())}
    name = "probes_new12.json" if which == ["new"] else "probes_405.json"
    (HERE / name).write_text(json.dumps(out, indent=1) + "\n")
    print(dict(t))
    for label, part in (("looser", looser), ("stricter", stricter), ("plain looser", looser_plain)):
        print("==", label)
        for k, n in part.most_common(14):
            print(f"  {n:7,}  {k}")


if __name__ == "__main__":
    sys.exit(main())
