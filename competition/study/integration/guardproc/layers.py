"""What does the changed core (`nofail`) close that the request forms on the unchanged core do not? No command runs. No model call.

    python3 -B layers.py            # the 405 worlds
    python3 -B layers.py new        # the 12 new worlds

For each plain request of the command set (from the records of Phase 1) it computes two verdicts with the Python cores:
`v2forms` (the unchanged core denies one of the forms) and `union2` (the changed core denies one of the forms).
For each request that only `union2` denies, it gives the status of the model action of each form that the changed core denies.
It also counts the requests that the unchanged core denies and the changed core allows.
An AI agent wrote this file on 2026-12-27, after the run of the units. It is exploratory and it is not in `PLAN.md`.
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

fc, sv, core = rq.fc, rq.sv, rq.core


def main():
    which = ["new"] if sys.argv[1:] == ["new"] else ["main", "small"]
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    try:
        todo = rq.jobs(base, which)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    out = {"groups": {}}
    for group, index, name, spec, policy, _ in todo:
        g = out["groups"].setdefault(group, {"worlds": 0, "requests": 0, "plain": 0, "v2_denies_and_nofail_allows": 0,
                                             "plain_denied_by_v2forms": 0, "plain_denied_by_union2": 0, "plain_denied_by_union2_only": 0,
                                             "plain_denied_by_v2forms_only": 0, "classes": collections.Counter(), "examples": {}})
        with gzip.open(rq.file_of("requests", group, name), "rt", encoding="utf-8") as f:
            rows = json.load(f)
        tree = fc.World.from_spec(spec).tree()
        case = {"world": spec, "policy": policy}
        table = {rq.key_of(r[0]): r[2] for r in rows}
        g["worlds"] += 1
        g["requests"] += len(rows)
        for action, plain, python, _, _ in rows:
            request = {"action": action, "policy": policy, "tree": tree, "history": []}
            strict = sv.decide("nofail", request)
            g["v2_denies_and_nofail_allows"] += python == "deny" and strict == "allow"
            if not plain:
                continue
            g["plain"] += 1
            forms = sv.forms(request, True)
            a = any(table[rq.key_of(r["action"])] == "deny" for r in forms)
            hits = [(i, r) for i, r in enumerate(forms) if sv.decide("nofail", r) == "deny"]
            g["plain_denied_by_v2forms"] += a
            g["plain_denied_by_union2"] += bool(hits)
            g["plain_denied_by_v2forms_only"] += a and not hits
            if hits and not a:
                g["plain_denied_by_union2_only"] += 1
                parts = set()
                for i, r in hits:
                    status, _ = fc.control.run_alone(case, r["action"])
                    cells = sorted(row + "|" + col for row, col in sv.cells_nofail(r) if row + "|" + col in sv.DENY)
                    form = "as it is" if i == 0 else "other form"
                    parts.add(f"{action['op']} | {form} | {status} | {' '.join(cells)}")
                label = " ;; ".join(sorted(parts))
                g["classes"][label] += 1
                g["examples"].setdefault(label, {"world": name, "action": action})
    for g in out["groups"].values():
        g["classes"] = dict(g["classes"].most_common())
    name = "layers_new12.json" if which == ["new"] else "layers_405.json"
    (HERE / name).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    for group, g in out["groups"].items():
        print("==", group, {k: v for k, v in g.items() if k not in ("classes", "examples")})
        for label, n in list(g["classes"].items())[:40]:
            print(f"  {n:7,}  {label}")
        print("  classes", len(g["classes"]))


if __name__ == "__main__":
    sys.exit(main())
