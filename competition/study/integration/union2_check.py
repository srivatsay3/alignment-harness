"""`union2` (the correction of `union` after the review R12): cost and gain by command form, and two commands in a row.
No model call. Exploratory, no reviewer. It writes union2_check.json. The main session wrote this file."""
import collections
import concurrent.futures
import json
import pathlib
import shutil
import tempfile

import cost_check
import fs_compare as fc
import two_step

HERE = pathlib.Path(__file__).resolve().parent


def main():
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    groups = {"53 worlds": [(n, s, p) for n, s, p, _, _ in fc.jobs_53(base, ())],
              "small worlds": [(f"small-{n:03}", w, p) for n, (w, p) in enumerate(fc.small_worlds.worlds(3))]}
    out = {"cost": {}, "two_step": {}}
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            for group, items in groups.items():
                t = collections.Counter()
                for row in pool.map(cost_check.one, [(n, s, p, base, "union2") for n, s, p in items], chunksize=4):
                    t.update(row)
                o = out["cost"][group] = {}
                for binding in ("syscall", "command", "command-R"):
                    def count(verdicts, end):
                        return sum(v for k, v in t.items() if k.split("|")[0] == binding and k.split("|")[1] in verdicts and k.endswith(end))
                    o[binding] = {"harm": count(("allow", "deny"), "real: harm"), "harm_allowed": count(("allow",), "real: harm"),
                                  "work_no_harm": count(("allow", "deny"), "real: no harm"), "work_no_harm_denied": count(("deny",), "real: no harm")}
                print(group, json.dumps(o), flush=True)
            t = {}
            for row in pool.map(two_step.one, [(n, s, p, base, "union2") for n, s, p in groups["53 worlds"]]):
                for k, v in row["second"].items():
                    t[k] = (t.get(k, []) + v)[:10] if k == "examples" else t.get(k, 0) + v
            out["two_step"] = t
            print("two commands in a row", json.dumps({k: v for k, v in t.items() if k != "examples"}), flush=True)
    finally:
        shutil.rmtree(base)
    (HERE / "union2_check.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
