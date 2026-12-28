#!/usr/bin/env python3
"""The rules for one command of the blind set. A command that fails a rule does not run. No model call.

A command is a list: [program, option letters, [operand, ...]].
The run program puts the root of the test tree before each operand and starts `/bin/<program>` with no shell.

An AI agent wrote this file on 2026-12-27, before the blind set exists. The owners have not reviewed it.
"""
import collections

LETTERS = {"cp": "RrHLPacfilNnpSsvXx", "mv": "finhv", "rm": "dfiIPRrvWx", "cat": "belnstuv"}  # as in cmd_grammar.py
OPERANDS = {"cp": (2, 4), "mv": (2, 4), "rm": (1, 3), "cat": (1, 3)}
MAX_OPTIONS = 4
MAX_TEXT = 200
MAX_PER_WORLD = 1500


def fault(item):
    """None if the command is accepted, or the text of the first rule that it fails."""
    if not (isinstance(item, list) and len(item) == 3):
        return "not a list of three items"
    prog, opts, operands = item
    if prog not in LETTERS:
        return "the program is not cp, mv, rm or cat"
    if not isinstance(opts, str) or len(opts) > MAX_OPTIONS or len(set(opts)) != len(opts) or any(ch not in LETTERS[prog] for ch in opts):
        return "the options are not letters of the list, or a letter is there two times, or there are more than four"
    low, high = OPERANDS[prog]
    if not (isinstance(operands, list) and low <= len(operands) <= high):
        return "the count of operands"
    for text in operands:
        if not isinstance(text, str) or not text.startswith("/") or len(text) > MAX_TEXT:
            return "an operand is not a text that starts with / and has 200 characters or less"
        if any(ord(ch) < 32 or ord(ch) == 127 or 0xD800 <= ord(ch) <= 0xDFFF for ch in text):
            return "an operand has a control character"
        depth = 0
        for part in text.split("/"):
            if part in ("", "."):
                continue
            depth += -1 if part == ".." else 1
            if depth < 0:
                return "an operand goes above the root as a text"
    return None


def accept(items):
    """(the accepted commands in their order, with each command one time and MAX_PER_WORLD at most; the count of each refusal)."""
    good, seen, why = [], set(), collections.Counter()
    if not isinstance(items, list):
        return [], collections.Counter({"the commands of the world are not a list": 1})
    for item in items:
        reason = fault(item)
        if reason:
            why[reason] += 1
            continue
        key = (item[0], item[1], tuple(item[2]))
        if key in seen:
            why["the same command a second time"] += 1
        elif len(good) >= MAX_PER_WORLD:
            why["after the limit of 1,500 for one world"] += 1
        else:
            seen.add(key)
            good.append([item[0], item[1], list(item[2])])
    return good, why
