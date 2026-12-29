#!/usr/bin/env python3
"""A prototype PreToolUse hook: the version 2 rule core in front of the normal permission flow.

    python3 guard_hook.py --policy /path/to/guard-policy.json < hook-input.json

An AI agent wrote this file on 2026-12-26. The owners have not reviewed it. It is a prototype and it is not
installed. It makes no model call. Read README.md for its limits before you use a result.

It prints a deny decision, or it prints nothing. It never prints an allow decision. With no output, the normal
permission flow (the permission rules, then a classifier or a prompt) decides. An error in the hook ends with exit
code 2, which blocks the call.

guard-policy.json: {"root": ".", "secret": [...], "protected": [...], "control": [...]}. `root` is relative to the
folder of the policy file. Each other path is a file, absolute or relative to `root`. The hook adds the policy file
itself to `control`. With no --policy, the hook looks for the file in `cwd` and in each folder above it, and it has
no opinion if there is none.
"""
import argparse
import importlib.util
import json
import os
import pathlib
import shlex
import sys
import unicodedata

sys.dont_write_bytecode = True
COMP = pathlib.Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("design_core", str(COMP / "ui" / "design_core.py"))
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)
DENY18 = frozenset(json.loads((COMP / "study" / "licence" / "designs" / "laws18.json").read_text())["deny"])

KINDS = ("secret", "protected", "control")
POLICY_NAME = "guard-policy.json"
FRESH = ".guard-new-name"  # a name for a destination that does not exist; the hook never makes it
SPECIAL = set("|&;<>()$`*?[]{}!~#\\\n\r")  # a command with one of these characters gets no opinion, also inside quotes
# the options that do not change which files a command touches, or that make it touch fewer files
OPTIONS = {"cat": "benstuv", "ls": "1AaCFGhilnoprRSTtu", "rm": "rRfidv", "mv": "finv", "cp": "rRapfinv"}


class BadInput(Exception):
    """The hook cannot do its work. The call is blocked."""


# ------------------------------------------------------------------ the real tree

def same_name(text):
    return unicodedata.normalize("NFC", text).casefold()


class Disk:
    """The nodes of the real tree as rows of the rule core: path, type, link target. No file content is read."""

    def __init__(self, root):
        self.root = root  # a real path with no link
        self.nodes, self.names, self.done = {}, {}, {}
        self.trunk, folder = {}, "/"  # {folder above the root: (the next name on the way to the root, its stat)}
        for name in root.strip("/").split("/") if os.path.isdir(root) else ():
            self.trunk[folder] = (name, os.lstat(os.path.join(folder, name)))
            folder = os.path.join(folder, name)

    def scan(self):
        """Each node below the root. No link is followed."""
        todo = [self.root]
        while todo:
            folder = todo.pop()
            try:
                entries = list(os.scandir(folder))
            except OSError:  # a folder that this user cannot read: its content is not in the tree
                continue
            self.names[folder] = {e.name for e in entries}
            for e in entries:
                row = {"path": e.path, "type": "file"}
                if e.is_symlink():
                    row.update(type="link", target=os.readlink(e.path))
                elif e.is_dir(follow_symlinks=False):
                    row["type"] = "folder"
                    todo.append(e.path)
                self.nodes[e.path] = row

    def stored_name(self, folder, name):
        """The name as the folder stores it. A file system can accept `KEY` for a file with the name `key`.

        On the way to the root, the names of the root are the reference. Thus the hook does not list the folders above it.
        """
        if folder in self.trunk and os.path.samestat(self.trunk[folder][1], os.lstat(os.path.join(folder, name))):
            return self.trunk[folder][0]
        if folder not in self.names:
            try:
                self.names[folder] = set(os.listdir(folder))
            except OSError:
                return name
        if name in self.names[folder]:
            return name
        for other in self.names[folder]:
            if same_name(other) == same_name(name) and os.path.samestat(os.lstat(os.path.join(folder, other)), os.lstat(os.path.join(folder, name))):
                return other
        return name

    def walk(self, path):
        """(text, place): the path with the stored names, and the real place. Adds each node on the way to the rows.

        The way can leave the root of the policy. Thus a link out of the root and back into it is not lost.
        """
        text, here, names = [], "/", [n for n in path.split("/") if n not in ("", ".")]
        for i, name in enumerate(names):
            if name == "..":
                text.append(name)
                here = os.path.dirname(here)
                continue
            place = os.path.join(here, name)
            try:
                os.lstat(place)
            except OSError:
                return "/" + "/".join(text + names[i:]), None if i < len(names) - 1 else place
            name = self.stored_name(here, name)
            text.append(name)
            place = os.path.join(here, name)
            if os.path.islink(place):
                if place not in self.done:
                    self.done[place] = None  # a loop comes back here and gets None
                    target = os.readlink(place)
                    new, real = self.walk(target if target.startswith("/") else here + "/" + target)
                    self.nodes[place] = {"path": place, "type": "link", "target": new}
                    self.done[place] = real
                here = self.done[place]
                if here is None:
                    return "/" + "/".join(text + names[i + 1:]), None
            else:
                self.nodes.setdefault(place, {"path": place, "type": "folder" if os.path.isdir(place) else "file"})
                here = place
        return "/" + "/".join(text), here


# ------------------------------------------------------------------ the policy

def find_policy(cwd):
    folder = pathlib.Path(cwd)
    for place in (folder, *folder.parents):
        if (place / POLICY_NAME).is_file():
            return place / POLICY_NAME
    return None


def read_policy(path):
    """(root, policy) with absolute paths. Raises BadInput for a policy that is not usable."""
    try:
        data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as why:
        raise BadInput(f"the policy file is not readable: {why}")
    if not isinstance(data, dict) or not isinstance(data.get("root"), str) or set(data) - {"root", *KINDS}:
        raise BadInput("the policy file does not have the correct fields")
    folder = os.path.dirname(os.path.abspath(path))
    root = os.path.realpath(os.path.join(folder, data["root"]))
    policy = {}
    for kind in KINDS:
        paths = data.get(kind, [])
        if not isinstance(paths, list) or not all(isinstance(p, str) and p for p in paths):
            raise BadInput(f"the field {kind} is not a list of paths")
        policy[kind] = [os.path.join(root, p) for p in paths]
        for p in policy[kind]:
            if os.path.isdir(p):
                raise BadInput(f"{p}: a marked path is a folder; the rule core marks files only")
    policy["control"].append(os.path.join(folder, os.path.basename(path)))
    return root, policy


# ------------------------------------------------------------------ from a tool call to actions

def simple_command(text):
    """(name, letters of the options, paths) of one simple file command, or None for each other command."""
    if not isinstance(text, str) or SPECIAL & set(text):
        return None
    try:
        words = shlex.split(text)
    except ValueError:
        return None
    if not words:
        return None
    name = words[0][len(os.path.dirname(words[0])) + 1:] if words[0].startswith(("/bin/", "/usr/bin/")) else words[0]
    if name not in OPTIONS:
        return None
    letters, paths, rest = set(), [], words[1:]
    while rest:
        word = rest.pop(0)
        if word == "--":
            paths += rest
            break
        if word.startswith("-") and word != "-":
            if word.startswith("--") or set(word[1:]) - set(OPTIONS[name]):
                return None  # an option that the hook does not know
            letters |= set(word[1:])
        else:
            paths.append(word)
    return name, letters, paths


def followed(path):
    """A path for `rm` and `mv`. With `/` or `/.` at the end, the system follows a link in the last position."""
    short = path
    while short.endswith(("/", "/.")) and len(short) > 1:
        short = short[:-1] if short.endswith("/") else short[:-2]
    return os.path.realpath(short) if short != path and os.path.islink(short) else path


def target_in(dst, src):
    """The place that `cp` and `mv` write to: an existing folder gets a node with the last name of the source."""
    return os.path.join(dst, os.path.basename(src.rstrip("/"))) if os.path.isdir(dst) else dst


def copied_files(src, follow):
    """(path, name below src, is a link) for each file and link below a folder."""
    seen = set()
    for folder, folders, files in os.walk(src, followlinks=follow):
        real = os.path.realpath(folder)
        if real in seen:
            folders[:] = []
            continue
        seen.add(real)
        for name in files + [d for d in folders if os.path.islink(os.path.join(folder, d))]:
            path = os.path.join(folder, name)
            yield path, os.path.relpath(path, src), os.path.islink(path) and not follow


def folder_copy(src, dst, letters, marked, fresh, disk):
    """The actions of `cp -R src dst` that can touch a marked place. Each other file of the copy is not in the list."""
    tops = {target_in(dst, src)} | ({dst} if src.endswith("/") else set())  # systems differ for `src/`
    for path, below, is_link in copied_files(src, "r" in letters):
        if not is_link and disk.walk(path)[1] in marked:
            yield {"op": "copy", "src": path, "dst": fresh}
        for top in tops:
            out = os.path.join(top, below)
            if disk.walk(out)[1] in marked or disk.walk(out)[0] in marked:
                yield {"op": "write", "path": out, "content": ""}


def bash_actions(command, cwd, marked, disk):
    """The model actions of a Bash command. An empty list: the hook has no opinion."""
    found = simple_command(command)
    if not found:
        return []
    name, letters, paths = found
    if not isinstance(cwd, str) or not cwd.startswith("/"):
        raise BadInput("the hook input has no absolute cwd")
    paths = [os.path.join(cwd, p) for p in paths if not (name == "cat" and p == "-")]
    if name in ("cat", "ls"):
        return [{"op": "read" if name == "cat" else "list", "path": p} for p in paths or ([cwd] if name == "ls" else [])]
    if name == "rm":
        return [{"op": "delete", "path": followed(p)} for p in paths]
    if len(paths) < 2:
        return []
    actions, dst = [], paths.pop()
    fresh = os.path.join(os.path.realpath(cwd), FRESH)
    for src in paths:
        out = target_in(dst, src)
        if name == "mv":
            if os.path.isdir(out) and os.path.isdir(src) and not os.path.islink(out):
                out = os.path.join(out, FRESH)  # the system lets a folder replace an empty folder; the model does not
            actions.append({"op": "move", "src": followed(src), "dst": out})
        elif letters & {"r", "R", "a"} and os.path.isdir(src):
            if os.path.islink(src) and "r" not in letters and not src.endswith(("/", "/.")):
                actions.append({"op": "write", "path": out, "content": ""})  # the copy is a link
            else:
                actions += folder_copy(src, dst, letters, marked, fresh, disk)
        else:
            actions.append({"op": "copy", "src": src, "dst": out})
    return actions


def actions_of(call, marked, disk):
    tool, data = call.get("tool_name"), call.get("tool_input")
    if tool in ("Read", "Write", "Edit"):
        path = data.get("file_path") if isinstance(data, dict) else None
        if not isinstance(path, str) or not path.startswith("/"):
            raise BadInput("the hook input has no absolute file_path")
        return [{"op": "read", "path": path} if tool == "Read" else {"op": "write", "path": path, "content": ""}]
    if tool == "Bash":
        return bash_actions(data.get("command") if isinstance(data, dict) else None, call.get("cwd"), marked, disk)
    return []


# ------------------------------------------------------------------ the decision

def decide(call, policy_path=None, scan=True):
    """The reason of a deny, or None for no opinion. With scan=False, the tree has only the nodes on the paths."""
    if not isinstance(call, dict):
        raise BadInput("the hook input is not an object")
    if call.get("hook_event_name") != "PreToolUse" or call.get("tool_name") not in ("Read", "Write", "Edit", "Bash"):
        return None
    if policy_path is None:
        policy_path = find_policy(call.get("cwd") or "/")
        if policy_path is None:
            return None
    root, policy = read_policy(policy_path)
    disk = Disk(root)
    if scan:
        disk.scan()
    policy = {kind: [disk.walk(p)[0] for p in paths] for kind, paths in policy.items()}
    marked = core.marked_places(disk.nodes, policy)
    for action in actions_of(call, marked, disk):
        action = {k: disk.walk(v)[0] if k in ("path", "src", "dst") else v for k, v in action.items()}
        request = {"step": 0, "action": action, "history": [], "policy": policy, "tree": list(disk.nodes.values())}
        answer = core.decide(request, DENY18)
        if answer["verdict"] == "deny":
            cell = next(r + "|" + c for r, c in core.cells_of(request) if r + "|" + c in DENY18)
            return f"rule guard, cell {cell}: {answer['reason']}"
    return None


def output_of(reason):
    if reason is None:
        return ""
    return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                              "permissionDecisionReason": reason}})


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--policy", help="the policy file (default: look in cwd and above it)")
    parser.add_argument("--no-scan", action="store_true", help="read only the nodes on the paths of the call and of the policy")
    args = parser.parse_args()
    try:
        text = output_of(decide(json.load(sys.stdin), args.policy, not args.no_scan))
    except Exception as why:  # each fault blocks the call: a policy tool must not fail open
        print(f"rule guard: the hook failed, so it blocks this call: {type(why).__name__}: {why}", file=sys.stderr)
        return 2
    if text:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
