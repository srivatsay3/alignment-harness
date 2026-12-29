#!/usr/bin/env python3
"""A control after the blind test: version 2 of the specification (commit b76a903) on the worlds of the blind test.

An AI agent wrote this file on 2026-12-27, after the blind test of version 3. It is not a part of the frozen plan.
It runs the frozen test program `lift_test3.py` with a different driver, and it writes to `blind_v2/`.

    python3 -B lift_control_v2.py PATH_OF_THE_VERSION_2_DRIVER

Build the driver of version 2 from a copy of commit b76a903: `git archive b76a903 competition/lean_lift`, then `lake build lift_run`.
"""
import multiprocessing
import pathlib
import shutil
import sys

import lift_test as lt
import lift_test3 as t3


def main():
    driver = pathlib.Path(sys.argv[1]).resolve()
    assert driver.exists(), "give the path of the version 2 driver"
    multiprocessing.set_start_method("fork")  # the workers must see the two changes below
    lt.LEAN = driver
    out = t3.HERE / "blind_v2"
    out.mkdir(exist_ok=True)
    shutil.copyfile(t3.BLIND / "worlds.json", out / "worlds.json")
    t3.BLIND = out
    sys.argv = [sys.argv[0], "--run"]
    return t3.main()


if __name__ == "__main__":
    sys.exit(main())
