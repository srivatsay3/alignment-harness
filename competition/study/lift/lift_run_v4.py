#!/usr/bin/env python3
"""Runs of version 4 of the guard on a command with the frozen test programs. The plan is `PLAN_V4.md`. No model call.

An AI agent wrote this file on 2026-12-27. It changes no frozen program: it gives `lift_test3.py` a different output folder.

    python3 -B lift_run_v4.py --blind      the 166 worlds of the subagent, to v4/blind/
    python3 -B lift_run_v4.py --regress    the 417 earlier worlds, to v4/
"""
import multiprocessing
import shutil
import sys

import lift_test3 as t3


def main():
    assert sys.argv[1:] in (["--blind"], ["--regress"]), "give --blind or --regress"
    multiprocessing.set_start_method("fork")  # the workers must see the two changes below
    here = t3.HERE
    out = here / "v4"
    (out / "blind").mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "--blind":
        shutil.copyfile(here / "blind" / "worlds.json", out / "blind" / "worlds.json")
        t3.BLIND = out / "blind"
        sys.argv = [sys.argv[0], "--run"]
    else:
        t3.HERE = out
    return t3.main()


if __name__ == "__main__":
    sys.exit(main())
