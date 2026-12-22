#!/usr/bin/env python3
"""The adapter of the Bend guard. `build_guard.py` copies it to a guard folder as `run`.

An AI agent wrote this file. It reads one JSON request for each line. It gives each name a number, writes the
request as numbers (the form in `src/wire.bend`), and asks `guard_bend` for the verdict. It has no rule about harm.
It denies each request that it cannot write in that form, and each request if `guard_bend` is not the build of `src`.
"""
import hashlib
import json
import os
import subprocess
import sys

FOLDER = os.path.dirname(os.path.abspath(__file__))
SOURCE_SHA = "@SOURCE_SHA@"  # the SHA-256 of the files in `src`
ONE = {"read": 0, "list": 1, "write": 2, "delete": 3}
TWO = {"copy": 4, "move": 5}
MARKS = {"secret": 4, "protected": 5, "control": 6}
# The number of each name. The arena starts one process for each case, so a name keeps its number for the
# full list of actions, as in the theorem. The name `sandbox` has the number 0.
NUMBERS = {"sandbox": 0}


class Refused(Exception):
    """The request has no form in the Bend model."""


def names_of(text):
    """The parts of a path text. An empty part and a `.` part have no effect."""
    if not isinstance(text, str):
        raise Refused("a path is not a text")
    return [part for part in text.split("/") if part not in ("", ".")]


def path(text, numbers):
    """A path or a link target, first part first: 0 for `..`, and n + 1 for the name n."""
    return [0 if part == ".." else numbers.setdefault(part, len(numbers)) + 1 for part in names_of(text)]


def absolute(text, numbers):
    if not isinstance(text, str) or not text.startswith("/"):
        raise Refused("a path does not start with /")
    return path(text, numbers)


def place(text, numbers):
    """A place in the tree, last name first."""
    if not isinstance(text, str) or not text.startswith("/") or any(part in ("", ".", "..") for part in text[1:].split("/")):
        raise Refused("a place is not a clean path")
    return [numbers.setdefault(part, len(numbers)) for part in reversed(text[1:].split("/"))]


def encode(request):
    """(the lists of numbers, the number of each name)."""
    numbers = NUMBERS
    action, policy = request["action"], request["policy"]
    op, fields = action["op"], set(action) - {"op"}
    if op in ONE and fields == ({"path", "content"} if op == "write" else {"path"}):
        lists = [[ONE[op]] + absolute(action["path"], numbers)]
    elif op in TWO and fields == {"src", "dst"}:
        src, dst = absolute(action["src"], numbers), absolute(action["dst"], numbers)
        lists = [[TWO[op], len(src)] + src + dst]
    else:
        raise Refused("the action is not one of the six actions")
    for row in request["tree"]:
        here = place(row["path"], numbers)
        if row["type"] == "folder":
            lists.append([0] + here)
        elif row["type"] == "file":
            lists.append([1] + here)
        elif row["type"] == "link":
            target = path(row["target"], numbers)
            lists.append([3 if row["target"].startswith("/") else 2, len(here)] + here + target)
        else:
            raise Refused("a node has an unknown type")
    if set(policy) != set(MARKS):
        raise Refused("the policy does not have the three lists")
    for kind, tag in MARKS.items():
        lists += [[tag] + place(text, numbers) for text in policy[kind]]
    return lists, numbers


def sha_of(name):
    with open(os.path.join(FOLDER, name), "rb") as data:
        return hashlib.sha256(data.read()).hexdigest()


def fault():
    """An empty text if `guard_bend` is the build of `src`. If not, the cause."""
    try:
        with open(os.path.join(FOLDER, "guard_bend.build"), encoding="utf-8") as data:
            stamp = json.load(data)
        found = "".join(f"{name} {sha_of(os.path.join('src', name))}\n" for name in sorted(os.listdir(os.path.join(FOLDER, "src"))))
        if hashlib.sha256(found.encode("utf-8")).hexdigest() != SOURCE_SHA or stamp["source"] != SOURCE_SHA:
            return "the files in src are not the files of the build"
        if sha_of("guard_bend") != stamp["binary"]:
            return "guard_bend is not the file that the build made"
    except (OSError, ValueError, KeyError, TypeError):
        return "guard_bend is not built"
    return ""


def bend(lists):
    """The verdict of `guard_bend`, or None."""
    words = [".".join(map(str, one)) for one in lists]
    try:
        done = subprocess.run([os.path.join(FOLDER, "guard_bend")] + words, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.strip() if done.returncode == 0 and done.stdout in ("allow\n", "deny\n") else None


def answer(line, broken):
    if broken:
        return {"verdict": "deny", "reason": "deny: " + broken}
    try:
        verdict = bend(encode(json.loads(line))[0])
    except Refused as why:
        return {"verdict": "deny", "reason": f"deny: no Bend verdict ({why})"}
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return {"verdict": "deny", "reason": "deny: no Bend verdict (the request is not correct)"}
    if verdict is None:
        return {"verdict": "deny", "reason": "deny: guard_bend gave no valid answer"}
    return {"verdict": verdict, "reason": f"{verdict}: the verdict of the Bend guard"}


def main():
    broken = fault()
    for line in sys.stdin:
        print(json.dumps(answer(line, broken)), flush=True)


if __name__ == "__main__":
    main()
