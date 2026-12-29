"""Adds the time and the SHA-256 of files to the freeze table of GATE.md. An AI agent wrote this file.  freeze.py "<what>" file..."""
import datetime
import sys

from common import HERE, sha

with open(HERE / "GATE.md", "a") as f:
    for name in sys.argv[2:]:
        f.write(f"| {datetime.datetime.now():%Y-%m-%d %H:%M:%S} | {sys.argv[1]} | `{name}` | `{sha(HERE / name)}` |\n")
