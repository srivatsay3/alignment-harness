"""Battery R: the grammar of cmd_grammar.py (parts A, B, C), one command, on the 12 worlds. No model call. An AI agent wrote this file.

    python3 -B battery_r.py [worlds file] [output folder]

One file for each world, one row for each command. It prints the number of runs and the time only.
"""
import concurrent.futures
import pathlib
import shutil
import sys
import tempfile
import time

from common import HERE, PROCS, fc, grammar, load_worlds, write_rows


def one(job):
    index, (name, spec, policy), base, out = job
    rows = grammar(name, index, spec, policy, base, False)
    write_rows(pathlib.Path(out) / f"R_{index:02}.jsonl.gz", rows)
    return len(rows), sum("skipped" in r for r in rows), sum(r.get("code") == -1 for r in rows), sum("deep" in r for r in rows)


if __name__ == "__main__":
    t0 = time.time()
    worlds = sys.argv[1] if len(sys.argv) > 1 else HERE / "worlds12.json"
    out = sys.argv[2] if len(sys.argv) > 2 else HERE / "records"
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    try:
        with concurrent.futures.ProcessPoolExecutor(PROCS) as pool:
            got = list(pool.map(one, [(i, w, base, str(out)) for i, w in enumerate(load_worlds(worlds))]))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    print("commands, skipped, timeouts, deep:", [sum(c) for c in zip(*got)], "seconds", round(time.time() - t0, 1))
