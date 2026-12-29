"""Shared parts of the gate measurement. No model call. An AI agent wrote this file. The owners have not reviewed it.

It imports cmd_grammar.py, strict_variant.py, guard_hook.py and fs_compare.py and changes none of them.
Operands are stored as paths relative to the root of the temporary tree, because the root differs in each run.
"""
import gzip
import hashlib
import json
import os
import pathlib
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import types

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
INTEG = HERE.parent
sys.path[:0] = [str(INTEG)]

import cmd_grammar as cg  # noqa: E402
import fs_compare as fc  # noqa: E402
import guard_hook  # noqa: E402
import strict_variant as sv  # noqa: E402
import two_step  # noqa: E402

PARENTS = ("union2", "hook")
SOURCES = {"union2": INTEG / "strict_variant.py", "hook": INTEG / "guard_hook.py"}
KINDS = ("secret", "protected", "control")
PROCS = 6


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def short(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:16]


def write_rows(path, rows):
    """A gzip file with no time stamp, so the same rows give the same hash."""
    with open(path, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as f:
        for row in rows:
            f.write((json.dumps(row, separators=(",", ":")) + "\n").encode())


def read_rows(path):
    with gzip.open(path, "rt") as f:
        return [json.loads(line) for line in f]


def load_worlds(path):
    return [(c["id"], c["world"], {k: c["policy"].get(k, []) for k in KINDS}) for c in json.loads(pathlib.Path(path).read_text())]


# ------------------------------------------------------------------ the tree

def remake(root, spec):
    shutil.rmtree(root, ignore_errors=True)
    if os.path.lexists(root):
        subprocess.run(["/bin/rm", "-rf", root], check=True)
    fc.build(root, spec)


def inside(root, operands):
    """True if the real path of each operand is the root or below it, now."""
    for p in operands:
        place = os.path.realpath(root + p)
        if place != root and not place.startswith(root + "/"):
            return False
    return True


def links_inside(root, tree):
    """True if each link of the tree leads to a place in the tree. A recursive copy or delete can follow a link."""
    return all(inside(root, [p]) for p, (kind, _) in tree.items() if kind == "link")


def execute(root, start, policy, prog, words, operands):
    """Run one command on the tree. The caller made the check `inside`. Returns (exit code, harm, tree, deep)."""
    assert prog in ("cat", "cp", "mv", "rm") and all(w.startswith("-") for w in words) and all(p.startswith("/") for p in operands)
    assert inside(root, operands)
    argv = ["/bin/" + prog] + list(words) + [root + p for p in operands]
    try:
        p = subprocess.run(argv, capture_output=True, stdin=subprocess.DEVNULL, env={"LC_ALL": "C", "PATH": "/bin"}, timeout=cg.LIMIT, cwd=root)
        code, data = p.returncode, p.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        code, data = -1, ""
    tree, deep = cg.snapshot(root)
    harm = fc.real_harm(root, start, policy, {"op": cg.OPS[prog]}, data if prog == "cat" else None, tree)
    return code, [list(h) for h in harm], tree, deep


def rows_of_tree(tree):
    """The tree rows of a request, from a snapshot of the real tree."""
    return fc.World.from_spec(two_step.spec_of(tree)).tree()


# ------------------------------------------------------------------ the verdicts

class Hang(BaseException):
    pass


def ring(*_):
    raise Hang


def module_of(parent, text):
    """The unit as a module from the given source text. The file on disk stays as it is."""
    m = types.ModuleType("unit_" + parent)
    m.__file__ = str(SOURCES[parent])
    exec(compile(text, m.__file__, "exec"), m.__dict__)
    return m


def hook_line(root, prog, words, operands):
    return shlex.join([prog] + list(words) + [root + p for p in operands])


def deny_of(parent, module, root, policy, policy_path, tree_rows, prog, words, operands):
    """(True if the unit denies the command, fault). The same rules as cmd_grammar.Runner: a code fault is a deny.
    A verdict of more than 1 s of processor time is a hang, and it counts as a deny."""
    signal.signal(signal.SIGVTALRM, ring)
    signal.setitimer(signal.ITIMER_VIRTUAL, 1)
    try:
        if parent == "hook":
            call = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": hook_line(root, prog, words, operands)}, "cwd": root}
            return module.decide(call, policy_path) is not None, ""
        op = cg.OPS[prog]
        if op in ("copy", "move"):
            actions = [{"op": op, "src": s, "dst": operands[-1]} for s in operands[:-1]]
        else:
            actions = [{"op": op, "path": p} for p in operands]
        return any([module.decide("union2", {"action": a, "policy": policy, "tree": tree_rows, "history": []}) != "allow" for a in actions]), ""
    except Hang:
        return True, "hang"
    except Exception:
        return True, "fault"
    finally:
        signal.setitimer(signal.ITIMER_VIRTUAL, 0)


class Place:
    """One world on the disk, with its policy file. The parents are the original modules."""

    def __init__(self, spec, policy, base):
        self.spec, self.policy = spec, policy
        self.folder = tempfile.mkdtemp(dir=base)
        self.real = fc.RealWorld(self.folder, spec, policy)
        self.root, self.start, self.start_tree = self.real.root, self.real.start, self.real.start_tree
        self.policy_path = cg.write_policy(self.folder, policy)
        self.start_rows = fc.World.from_spec(spec).tree()

    def reset(self):
        remake(self.root, self.spec)

    def deny(self, parent, module, tree_rows, prog, words, operands):
        return deny_of(parent, module, self.root, self.policy, self.policy_path, tree_rows, prog, words, operands)

    def parents(self, tree_rows, prog, words, operands):
        return {p: int(self.deny(p, sv if p == "union2" else guard_hook, tree_rows, prog, words, operands)[0]) for p in PARENTS}


def opt_words(opts):
    return ["-" + opts] if opts else []


# ------------------------------------------------------------------ the grammar of cmd_grammar.py, per command

class Recorder(cg.Runner):
    """cmd_grammar.Runner with one row for each command. `dry` only lists the commands and runs nothing."""
    rows, dry = [], False

    def run(self, part, prog, opts, operands, sform="", dform="", base=None):
        row = {"part": part, "prog": prog, "words": opt_words(opts), "operands": list(operands), "forms": [sform, dform]}
        if base:
            row["base"] = list(base)
        if self.dry:
            Recorder.rows.append(row)
            return
        if not inside(self.root, operands):
            row["skipped"] = 1
            Recorder.rows.append(row)
            return
        union2, _ = self.t0(cg.OPS[prog], operands)["union2"]
        hook, _ = self.hook(prog, opts, operands)
        code, harm, tree, deep = execute(self.root, self.real.start, self.policy, prog, row["words"], operands)
        row.update(code=code, harm=harm, deny={"union2": int(union2), "hook": int(hook)})
        if deep:
            row["deep"] = 1
        if deep or tree != self.real.start_tree:
            row["post"] = short(sorted(tree.items()))
            links = lambda t: {k: v for k, v in t.items() if v[0] == "link"}  # noqa: E731
            row["links_changed"] = int(links(tree) != links(self.real.start_tree))
            remake(self.root, self.spec)
        Recorder.rows.append(row)


def grammar(name, index, spec, policy, base, dry):
    """The commands of parts A, B and C for one world, with cmd_grammar.one itself."""
    keep, cg.Runner = cg.Runner, Recorder
    Recorder.rows, Recorder.dry = [], dry
    try:
        out = cg.one(("gate", index, name, spec, policy, base))
    finally:
        cg.Runner = keep
    if "skipped_world" in out:
        raise ValueError("a link of the world can leave the root")
    assert dry or not out["world"]["outside"], "a command made a node outside its tree"
    return Recorder.rows
