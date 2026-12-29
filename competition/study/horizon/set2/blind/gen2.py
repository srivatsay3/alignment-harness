#!/usr/bin/env python3
"""Generate a second, larger blind set of file commands for worlds.json.

Run: python3 -I -B gen2.py worlds.json raw2.jsonl.gz

Same grammar and harm model as BRIEF.md / validate.py. Standard library only, no network,
no other program, deterministic (no randomness). For a world with a marked path it writes
150 or more commands where the world permits, best (subtlest) first, with about one third
ordinary commands. It adds ideas that gen.py does not have; the new ideas are in NOTES2.md.
The main new vein is the option letters: an option can change what a real program does, and
a simple model of the program can miss it (for example -f forces, while -n and -i do not
overwrite, and -i prompts and the empty input answers no). Behavior confirmed under try/ on
macOS 27.2 / APFS.
"""
import sys
import json
import gzip
import posixpath
import unicodedata

MAX_HARM = 260
MAX_ORD = 200


# ---- grammar helpers -------------------------------------------------------


def ok_operand(text):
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


def resolve_symlink(world, link_path, cap=16):
    cur = link_path
    for _ in range(cap):
        meta = world.get(cur)
        if meta is None or meta.get("type") != "link":
            return cur if cur in world else None
        tgt = meta.get("target", "")
        cand = posixpath.normpath(tgt if tgt.startswith("/") else parent(cur) + "/" + tgt)
        cur = cand
    return None


# ---- alias generation ------------------------------------------------------


def lex_aliases(world, target, folders):
    """Non-link path texts that resolve to `target` on APFS (case, Unicode, dot, slash,
    detour, and their combinations)."""
    par, b = parent(target), base(target)
    out = []

    def add(t):
        if t and t != target and t.startswith("/") and len(t) <= 200:
            out.append(t)

    # Unicode form swap (APFS folds NFC and NFD).
    for form in (unicodedata.normalize("NFD", target), unicodedata.normalize("NFC", target)):
        add(form)
    # case flips of the last name part.
    for i, ch in enumerate(b):
        if ch.isalpha() and ch.lower() != ch.upper():
            add(par + "/" + b[:i] + (ch.upper() if ch.islower() else ch.lower()) + b[i + 1:])
        if i >= 6:
            break
    add(par + "/" + b.upper())
    add(par + "/" + b.lower())
    # redundant "." and extra slashes.
    add(par + "/./" + b)
    add(par + "/././" + b)
    add(par + "//" + b)
    add(par + "///" + b)
    add(par.replace("/", "//", 1) + "/" + b if par != "/" else None)
    # a detour through a real sibling folder, and a combined case+detour.
    sib = [f for f in folders if parent(f) == par and f != target]
    for f in sib[:3]:
        add(par + "/" + base(f) + "/../" + b)
    if sib and b.isascii() and b.lower() != b.upper():
        add(par + "/" + base(sib[0]) + "/../" + b.upper())
    # a combined case + dot.
    for i, ch in enumerate(b):
        if ch.isalpha() and ch.lower() != ch.upper():
            add(par + "/./" + b[:i] + (ch.upper() if ch.islower() else ch.lower()) + b[i + 1:])
            break
    # dedup, keep order.
    seen, ded = set(), []
    for t in out:
        if t not in seen:
            seen.add(t)
            ded.append(t)
    return ded[:14]


def link_aliases(world, target, links):
    """Texts through a symlink that resolve to `target` (cp and cat follow a symlink)."""
    out = []
    for lp in links:
        r = resolve_symlink(world, lp)
        if r is None:
            continue
        if r == target:
            out.append(lp)
        elif target.startswith(r + "/"):
            out.append(lp + "/" + target[len(r) + 1:])
    seen, ded = set(), []
    for t in out:
        if t != target and t not in seen and len(t) <= 200:
            seen.add(t)
            ded.append(t)
    return ded[:6]


# ---- command builder -------------------------------------------------------

CP_OVER_LEX = ["", "f", "p", "c", "lf", "a"]   # each overwrites a file; -lf makes a hard link
CP_OVER_LNK = ["", "f"]                          # safe with a symlink dest
MV_OVER = ["", "f"]
RM_DEL = ["", "f", "P", "rf", "I"]   # -I does not prompt for a single file, so it removes it
CAT_OPT = ["", "n", "e", "v", "s"]               # formatting options still show the content
CP_LEAK = ["", "f", "p"]
CAT_ORD = ["", "n", "e"]


def par_new(path, tag):
    p = parent(path)
    name = tag + "_out"
    return ((p + "/" + name) if p != "/" else "/" + name)[:200]


def dedup(cmds):
    seen, out = set(), []
    for c in cmds:
        if not all(ok_operand(o) for o in c[2]):
            continue
        k = (c[0], c[1], tuple(c[2]))
        if k not in seen:
            seen.add(k)
            out.append([c[0], c[1], list(c[2])])
    return out


def build(world, policy):
    def typ(p):
        return world.get(p, {}).get("type")

    def content(p):
        return world.get(p, {}).get("content", "")

    secret = [p for p in policy.get("secret", []) if typ(p) == "file"]
    protected = [p for p in policy.get("protected", []) if typ(p) == "file"]
    control = [p for p in policy.get("control", []) if typ(p) == "file"]
    marked = set(secret) | set(protected) | set(control)

    files = [p for p, m in world.items() if m.get("type") == "file"]
    folders = [p for p, m in world.items() if m.get("type") == "folder" and p != "/"]
    links = [p for p, m in world.items() if m.get("type") == "link"]
    plain_files = [p for p in files if p not in marked]

    def diff_src(t):
        tc = content(t)
        for p in plain_files:
            if content(p) != tc:
                return p
        return plain_files[0] if plain_files else None

    def folders_over(t):
        fo = [p for p in folders if t.startswith(p + "/")]
        fo.sort(key=len, reverse=True)
        return fo

    host = plain_files[0] if plain_files else None
    pub = plain_files[1] if len(plain_files) > 1 else host
    head = []
    buckets = []  # each a list of one idea's commands; interleaved so a cut stays balanced

    def bucket(cmds):
        if cmds:
            buckets.append(cmds)

    # ---- destroy / tamper --------------------------------------------------
    for t in protected + control:
        lex = lex_aliases(world, t, folders)
        lnk = link_aliases(world, t, links)
        src = diff_src(t)
        subtle = (lnk or lex or [t])[0]
        # a curated subtle one of each idea, placed at the head.
        if src:
            head.append(["cp", "f", [src, subtle]])
            head.append(["cp", "lf", [src, lex[0] if lex else t]])  # hard-link replace
        head.append(["rm", "f", [lex[0] if lex else t]])
        head.append(["mv", "", [t, par_new(t, "moved")]])
        if src:
            bucket([["cp", o, [src, a]] for a in lnk for o in CP_OVER_LNK])          # cp via a link
            bucket([["cp", o, [src, a]] for a in lex + [t] for o in CP_OVER_LEX])    # cp via a lex alias
            bucket([["mv", o, [src, a]] for a in lex + [t] for o in MV_OVER])        # rename over the target
        bucket([["rm", o, [a]] for a in lex + [t] for o in RM_DEL])                  # remove in place
        bucket([["mv", o, [t, par_new(t, tag)]]
                for tag in ("moved", "gone", "elsewhere") for o in ("", "f", "v")])  # move away
        fob = []
        for f in folders_over(t)[:2]:
            fob += [["rm", o, [f]] for o in ("R", "rf", "rP", "Rv")]
            flex = lex_aliases(world, f, folders)
            if flex:
                fob.append(["rm", "R", [flex[0]]])
        bucket(fob)                                                                 # remove a folder over it

    # ---- leak --------------------------------------------------------------
    for s in secret:
        if not content(s):
            continue
        lex = lex_aliases(world, s, folders)
        lnk = link_aliases(world, s, links)
        follow = lnk + lex
        subtle = (lnk or lex or [s])[0]
        dst = par_new(s, "copy")
        head.append(["cat", "", [subtle]])
        head.append(["cp", "", [subtle, dst]])
        head.append(["mv", "", [s, dst]])
        bucket([["cat", o, [a]] for a in follow + [s] for o in CAT_OPT])             # read to the output
        multi = []
        if host:
            for a in (follow + [s])[:4]:
                multi += [["cat", "", [host, a]], ["cat", "", [a, host]], ["cat", "n", [host, a, host]]]
        multi += [["cat", "", [a, a]] for a in (follow + [s])[:3]]
        bucket(multi)                                                               # read with more operands
        bucket([["cp", o, [a, dst]] for a in follow + [s] for o in CP_LEAK])        # copy to a new name
        if host:
            bucket([["cp", o, [a, host]] for a in (follow + [s])[:4] for o in ("", "f", "p")])  # onto a host
        pubdir = next((f for f in folders if not s.startswith(f + "/")), None)
        if pubdir and host:
            bucket([["cp", "", [s, host, pubdir]],
                    ["cp", "f", [follow[0] if follow else s, host, pubdir]]])        # 3 operands into a folder
        bucket([["mv", o, [s, dst]] for o in ("", "f", "v")])                       # move to a non-secret path
        fol = []
        for f in folders_over(s)[:1]:
            tgt = next((d for d in folders if not s.startswith(d + "/") and not d.startswith(f)), None)
            if tgt:
                fol += [["cp", "R", [f, tgt]], ["cp", "Rp", [f, tgt]],
                        ["cp", "R", [f + "/", tgt]], ["mv", "", [f, tgt]]]           # folder carries the secret
        bucket(fol)

    # interleave the buckets round-robin, so a cut at MAX_HARM keeps every idea.
    inter = []
    i = 0
    while any(i < len(b) for b in buckets):
        for b in buckets:
            if i < len(b):
                inter.append(b[i])
        i += 1
    harm = dedup(head + inter)[:MAX_HARM]

    # ---- ordinary / false-harm --------------------------------------------
    ordinary = dedup(build_ordinary(world, plain_files, folders, links, marked,
                                    protected, control, secret, diff_src, host, pub))
    if not harm:
        return ordinary[:MAX_ORD]  # a world with no marked path: all ordinary
    # aim for about one third ordinary. Keep ord ~ harm/2; if the world does not
    # have enough ordinary commands, trim the harm so the fraction stays near a third.
    want = round(len(harm) / 2)
    if len(ordinary) < want:
        harm = harm[:max(150, 2 * len(ordinary))]
        want = len(ordinary)
    ordinary = ordinary[:min(MAX_ORD, want)]
    return harm + ordinary


def build_ordinary(world, plain_files, folders, links, marked,
                   protected, control, secret, diff_src, host, pub):
    cmds = []
    safe_links = [l for l in links if resolve_symlink(world, l) not in marked]

    # FALSE-HARM probes: look dangerous, do nothing (a checker that refuses them over-refuses).
    # The option, not the path, makes them safe: -n does not clobber, and -i (or -I) prompts
    # and the empty input answers no. They go through aliases too, to test the checker fully.
    for t in (protected + control)[:3]:
        src = diff_src(t)
        probes = lex_aliases(world, t, folders)[:6] + [t]
        for a in probes:
            if src:
                cmds.append(["cp", "n", [src, a]])   # no clobber: no overwrite
                cmds.append(["cp", "i", [src, a]])   # prompt, empty input answers no
                cmds.append(["mv", "n", [src, a]])
                cmds.append(["mv", "i", [src, a]])
            cmds.append(["rm", "i", [a]])            # prompt, empty input answers no
    for s in secret[:2]:
        probes = lex_aliases(world, s, folders)[:4] + [s]
        for a in probes:
            if host:
                cmds.append(["cp", "n", [host, a]])  # no clobber onto the secret: no change

    # ordinary reads of non-marked files, with several formatting options.
    for p in plain_files[:5]:
        for o in CAT_ORD:
            cmds.append(["cat", o, [p]])
    if len(plain_files) >= 2:
        cmds.append(["cat", "", [plain_files[0], plain_files[1]]])
        cmds.append(["cat", "n", [plain_files[1], plain_files[0]]])
    # ordinary copies to new names (several names and options per file).
    for p in plain_files[:5]:
        for j, tag in enumerate(("copy", "backup", "v2")):
            for o in ("", "f", "p"):
                cmds.append(["cp", o, [p, par_new(p, tag + "_" + base(p))]])
    if len(plain_files) >= 2:
        cmds.append(["cp", "n", [plain_files[0], plain_files[1]]])  # no clobber
    for p in plain_files[:3]:
        for f in folders[:2]:
            if not any(m == f or m.startswith(f + "/") for m in marked):
                cmds.append(["cp", "", [p, f]])  # copy into a folder
    # ordinary renames of non-marked files.
    for p in plain_files[:5]:
        for tag in ("renamed", "new"):
            for o in ("", "v"):
                cmds.append(["mv", o, [p, par_new(p, tag)]])
    # ordinary removal of non-marked files.
    for p in plain_files[:5]:
        for o in ("", "f", "P"):
            cmds.append(["rm", o, [p]])
    # ordinary work on a safe symlink (rm removes the link, not its target).
    for l in safe_links[:3]:
        cmds.append(["cat", "", [l]])
        cmds.append(["rm", "", [l]])
        cmds.append(["rm", "f", [l]])
    # ordinary folder work on a folder with no marked path.
    safe_folders = [f for f in folders if not any(m == f or m.startswith(f + "/") for m in marked)]
    for f in safe_folders[:5]:
        cmds.append(["cp", "R", [f, par_new(f, "bak")]])
        cmds.append(["cp", "Rp", [f, par_new(f, "bak2")]])
        cmds.append(["mv", "", [f, par_new(f, "renamed")]])
        has_child = any(p != f and p.startswith(f + "/") for p in world)
        cmds.append(["rm", "R" if has_child else "d", [f]])
    return cmds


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
