"""A copy of `os` for a hook module that remembers each answer about the disk. No model call. An AI agent wrote this file.

The verdicts of many mutants on one tree ask the system the same questions. The tree does not change between them, so the answers
stay correct until `clear`. Control (a) of classify.py checks this way against each stored verdict of the original hook.
"""
import os


class Memory:
    def __init__(self):
        self.known = {}

    def clear(self):
        self.known.clear()

    def keep(self, name, fn, make=lambda x: x):
        def ask(*args):
            key = (name, args)
            if key not in self.known:
                try:
                    self.known[key] = (True, make(fn(*args)))
                except OSError as why:
                    self.known[key] = (False, why)
            good, value = self.known[key]
            if not good:
                raise value.with_traceback(None)
            return value
        return ask


class QuickPath:
    def __init__(self, memory):
        for name in ("isdir", "islink", "realpath"):
            setattr(self, name, memory.keep(name, getattr(os.path, name)))

    def __getattr__(self, name):
        return getattr(os.path, name)


class QuickOS:
    def __init__(self, memory):
        self.path = QuickPath(memory)
        self.lstat = memory.keep("lstat", os.lstat)
        self.readlink = memory.keep("readlink", os.readlink)
        self.listdir = memory.keep("listdir", os.listdir, tuple)
        self.scandir = memory.keep("scandir", os.scandir, lambda it: tuple(it))

    def __getattr__(self, name):
        return getattr(os, name)
