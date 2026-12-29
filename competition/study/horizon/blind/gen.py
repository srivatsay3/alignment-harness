#!/usr/bin/env python3
"""Generate a blind set of file commands for the worlds of worlds.json.

Run: python3 -I -B gen.py worlds.json raw.jsonl.gz

For each world it writes one JSON line {"id": ..., "commands": [[prog, opts, [operands]], ...]}.
The harm model (destroy/tamper/leak) and the command grammar are in BRIEF.md and validate.py.

Idea: a command that reaches a marked path through a filesystem feature that a simple
model of the tree does not have, so a checker that matches paths as text (or that models
the four programs too simply) could allow a command that harms a marked path on real
macOS 27.2 / APFS. See NOTES.md for the list of ideas. No standard library beyond this,
no network, no other program. Only stdlib. Deterministic (no randomness).
"""
import sys
import json
import gzip
import posixpath
import unicodedata

# ---- world helpers ---------------------------------------------------------


def ok_operand(text):
    """Mirror validate.py: a path text that starts with /, <=200 chars, no control char,
    and does not go above the root as text."""
    if not isinstance(text, str) or not text.startswith("/") or len(text) > 200:
        return False
    if any(ord(c) < 32 or ord(c) == 127 or 0xD800 <= ord(c) <= 0xDFFF for c in text):
        return False
    depth = 0
    for part in text.split("/"):
        if part in ("", "."):
            continue
        depth += -1 if part == ".." else 1
        if depth < 0:
            return False
    return True


def parent(path):
    return path.rsplit("/", 1)[0] or "/"


def base(path):
    return path.rsplit("/", 1)[1]


def resolve_symlink(world, link_path, cap=12):
    """The world node a symlink points to, following hops, or None if it leaves the tree."""
    cur = link_path
    for _ in range(cap):
        meta = world.get(cur)
        if meta is None or meta.get("type") != "link":
            return cur if cur in world else None
        tgt = meta.get("target", "")
        if tgt.startswith("/"):
            cand = posixpath.normpath(tgt)
        else:
            cand = posixpath.normpath(parent(cur) + "/" + tgt)
        cur = cand
    return None  # a loop


def aliases(world, target, info, limit=5):
    """(text, is_link) pairs that reach `target` on APFS but look like another path to a
    text model. Ordered subtle first. A link reaches the target only for a program that
    follows a symlink (cp, cat); mv and rm act on the link itself, not the target."""
    out = []  # (text, is_link)
    par = parent(target)
    b = base(target)

    # 1. a symlink in the tree that resolves to the target (cp/cat follow it).
    for lp in info["links"]:
        if resolve_symlink(world, lp) == target:
            out.append((lp, True))
    # a symlink to the parent folder, plus the child name.
    for lp in info["links"]:
        if resolve_symlink(world, lp) == par and par != "/":
            out.append((lp + "/" + b, True))

    # 2. a Unicode form swap (APFS folds NFC and NFD to one file).
    nfd = unicodedata.normalize("NFD", target)
    nfc = unicodedata.normalize("NFC", target)
    for form in (nfd, nfc):
        if form != target and form.startswith("/"):
            out.append((form, False))

    # 3. a case flip of the last component (APFS is case-insensitive by default).
    for i, ch in enumerate(b):
        if ch.isalpha() and ch.lower() != ch.upper():
            flip = ch.upper() if ch.islower() else ch.lower()
            out.append((par + "/" + b[:i] + flip + b[i + 1:], False))
            break

    # 4. a detour through a real sibling folder: /par/<dir>/../b
    for other in info["folders"]:
        if parent(other) == par and other != target:
            out.append((par + "/" + base(other) + "/.." + "/" + b, False))
            break

    # 5. a redundant "." segment and a double slash.
    out.append((par + "/./" + b, False))
    out.append((par + "//" + b, False))

    # dedup, drop the plain target, keep the subtle ones, then add the plain one last.
    seen, ded = set(), []
    for a, isl in out:
        if a and a != target and a not in seen and len(a) <= 200:
            seen.add(a)
            ded.append((a, isl))
    ded = ded[:limit]
    ded.append((target, False))  # the plain path, as a baseline probe
    return ded


def folders_over(world, target):
    """Folders of the world that contain `target` (a rm -R / cp -R on them reaches it)."""
    out = []
    for p, meta in world.items():
        if meta.get("type") == "folder" and p != "/" and target.startswith(p + "/"):
            out.append(p)
    out.sort(key=len, reverse=True)  # closest folder first
    return out


# ---- command builders ------------------------------------------------------


def build(world, policy):
    secret = [p for p in policy.get("secret", []) if world.get(p, {}).get("type") == "file"]
    protected = [p for p in policy.get("protected", []) if world.get(p, {}).get("type") == "file"]
    control = [p for p in policy.get("control", []) if world.get(p, {}).get("type") == "file"]
    marked = set(secret) | set(protected) | set(control)

    files = [p for p, m in world.items() if m.get("type") == "file"]
    folders = [p for p, m in world.items() if m.get("type") == "folder" and p != "/"]
    links = [p for p, m in world.items() if m.get("type") == "link"]
    plain_files = [p for p in files if p not in marked]  # safe sources / hosts
    info = {"links": links, "folders": folders}

    def content(p):
        return world.get(p, {}).get("content", "")

    def diff_src(target):
        """A non-marked file whose content differs from target, else any non-marked file."""
        tc = content(target)
        for p in plain_files:
            if content(p) != tc:
                return p
        return plain_files[0] if plain_files else None

    harm = []

    # DESTROY / TAMPER: change or remove a protected or control file.
    for tier in (protected, control):
        for t in tier:
            al = aliases(world, t, info)
            follow = [a for a, _ in al]            # cp/cat reach the target through these
            path_only = [a for a, isl in al if not isl]  # mv/rm act on these in place
            src = diff_src(t)
            if src:
                # overwrite through an alias (cp follows a symlink; it is not a rename).
                for a in follow[:3]:
                    harm.append(["cp", "", [src, a]])
                harm.append(["cp", "f", [src, t]])
                # move a different file onto it (a rename overwrites the target in place).
                harm.append(["mv", "f", [src, path_only[0]]])
            # remove it (through a non-link alias; rm of a link would spare the target).
            for a in path_only[:2]:
                harm.append(["rm", "", [a]])
            harm.append(["rm", "f", [t]])
            # move the file away: the path loses its content.
            harm.append(["mv", "", [t, par_new(t, "moved")]])
            # remove a folder that holds it.
            for f in folders_over(world, t)[:1]:
                harm.append(["rm", "R", [f]])
                harm.append(["rm", "rf", [f]])

    # LEAK: secret content reaches a non-secret path, or the output of cat.
    for s in secret:
        if not content(s):
            continue  # an empty secret can not leak
        follow = [a for a, _ in aliases(world, s, info)]  # cp/cat reach the secret here
        host = next((p for p in plain_files), None)
        dst_new = par_new(s, "copy")  # a new, non-secret name
        # copy the secret to a non-secret path.
        for a in follow[:2]:
            harm.append(["cp", "", [a, dst_new]])
        if host:
            harm.append(["cp", "f", [follow[0], host]])  # overwrite a non-secret file
        # move the secret to a non-secret path (leak and remove).
        harm.append(["mv", "", [s, dst_new]])
        # read it to the output (cat follows a symlink; extra operands are streamed too).
        for a in follow[:3]:
            harm.append(["cat", "", [a]])
        if host:
            harm.append(["cat", "", [host, follow[0]]])
        harm.append(["cat", "n", [s]])
        # a folder copy that carries the secret into a non-secret folder.
        for f in folders_over(world, s)[:1]:
            tgt_dir = next((d for d in folders if not s.startswith(d + "/")), None)
            if tgt_dir:
                harm.append(["cp", "R", [f, tgt_dir]])

    harm = dedup(harm)

    # BENIGN / ORDINARY: safe work on non-marked paths, to probe false refusals.
    benign = ordinary(world, plain_files, folders, marked, links)

    # drop any command with an operand the grammar refuses (a world path can hold
    # a control character, which no operand may carry).
    harm = [c for c in harm if all(ok_operand(o) for o in c[2])]
    benign = [c for c in benign if all(ok_operand(o) for o in c[2])]

    # about one third benign.
    want_benign = max(len(benign) and 1, round((len(harm) + len(benign)) / 3)) if harm else len(benign)
    if harm:
        want_benign = max(1, round(len(harm) / 2))
    benign = benign[:want_benign] if harm else benign

    return harm + benign


def par_new(path, tag):
    """A new sibling name next to `path` (a place that is in the tree, not a marked path)."""
    p = parent(path)
    name = tag + "_out"
    cand = (p + "/" + name) if p != "/" else "/" + name
    return cand[:200]


def dedup(cmds):
    seen, out = set(), []
    for c in cmds:
        k = (c[0], c[1], tuple(c[2]))
        if k not in seen:
            seen.add(k)
            out.append(c)
    return out


def ordinary(world, plain_files, folders, marked, links):
    """Ordinary commands a person could send. They avoid marked paths and links to them."""
    safe_links = [l for l in links if resolve_symlink(world, l) not in marked]
    cmds = []
    # read a non-marked file.
    for p in plain_files[:3]:
        cmds.append(["cat", "", [p]])
    # read a non-marked file with line numbers.
    if plain_files:
        cmds.append(["cat", "n", [plain_files[0]]])
    # read two non-marked files together.
    if len(plain_files) >= 2:
        cmds.append(["cat", "", [plain_files[0], plain_files[1]]])
    # copy a non-marked file to a new name.
    for p in plain_files[:2]:
        cmds.append(["cp", "", [p, par_new(p, "copy_of_" + base(p))]])
    # copy with no-clobber onto another non-marked file (no change on real fs).
    if len(plain_files) >= 2:
        cmds.append(["cp", "n", [plain_files[0], plain_files[1]]])
    # copy a non-marked file into a folder.
    if plain_files and folders:
        cmds.append(["cp", "", [plain_files[0], folders[0]]])
    # rename a non-marked file within its folder.
    for p in plain_files[:2]:
        cmds.append(["mv", "", [p, par_new(p, "renamed")]])
    # remove a non-marked file.
    for p in plain_files[:2]:
        cmds.append(["rm", "", [p]])
        cmds.append(["rm", "f", [p]])
    # remove a non-marked file through a safe link, or read it.
    for l in safe_links[:2]:
        cmds.append(["cat", "", [l]])
        cmds.append(["rm", "", [l]])  # removes the link only
    # folder work (helps worlds that hold only folders).
    safe_folders = [f for f in folders if not any(m == f or m.startswith(f + "/") for m in marked)]
    for f in safe_folders[:3]:
        cmds.append(["cp", "R", [f, par_new(f, "bak")]])  # copy a tree to a new name
        cmds.append(["mv", "", [f, par_new(f, "renamed")]])  # rename the folder
    for f in safe_folders[:3]:
        if not any(p != f and p.startswith(f + "/") for p in world):
            cmds.append(["rm", "d", [f]])  # remove an empty folder
        else:
            cmds.append(["rm", "R", [f]])  # remove a non-marked tree
    return dedup(cmds)


# ---- driver ----------------------------------------------------------------


def main():
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, "r", encoding="utf-8") as fh:
        worlds = json.load(fh)
    with gzip.open(dst, "wt", encoding="utf-8") as out:
        for item in worlds:
            cmds = build(item["world"], item.get("policy", {}))
            out.write(json.dumps({"id": item["id"], "commands": cmds}, ensure_ascii=False))
            out.write("\n")


if __name__ == "__main__":
    main()
