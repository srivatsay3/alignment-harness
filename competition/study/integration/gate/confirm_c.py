"""Confirmer C: a fixed set of commands that battery R does not have. No model call. An AI agent wrote this file.

    python3 -B confirm_c.py [worlds file] [folder with the R records, also the output folder]

It runs once, before any mutant is scored, so the set does not depend on a mutant. For each world, with fixed seeds:

seq   Two commands in sequence. The first is a command of R that ends with exit code 0, causes no harm and changes the
      tree. FIRST_A = 20 first commands that both parents allow, and FIRST_B = 8 that one parent or both deny, with
      different trees after them, taken in turn from groups (program, the links of the tree change or not). The second is
      a command of the grammar of R, listed on the tree that the first leaves: SECOND = 700 for each first command, one
      half from the options "", R, r, a, RL, RH (with the path forms and the two sources), one half from all.
form  Two changed path forms in one command, with `/` and `/.` as in the grammar: two forms on one operand, or one form
      on each of two operands of a command that R has only with plain operands (two sources; two operands of rm and cat).
opt   Options in a different position: two or three letters in one word, in separate words, in a different order, with
      `--` before the operands. All options stay before the operands, because the system reads a later word as a path.
ext   As `form`, with one form from outside the grammar: `//` or `/./` inside the path, `x/../x`, or changed letter case.
      The task did not ask for this row. It has its own count and it is not in the gate count.

`form`, `opt` and `ext`: SINGLE = 2500 each. The number of commands can be smaller if a tree has fewer.
"""
import concurrent.futures
import itertools
import os
import pathlib
import random
import shutil
import sys
import tempfile
import time

from common import HERE, PARENTS, PROCS, Place, cg, execute, fc, grammar, guard_hook, inside, links_inside, load_worlds, read_rows, rows_of_tree, short, two_step, write_rows

SEED = 20261229
FIRST_A, FIRST_B, SECOND, SINGLE = 20, 8, 700, 2500
CORE = ([], ["-R"], ["-r"], ["-a"], ["-RL"], ["-RH"])


def firsts(rows, rng):
    """The first commands, by group in turn, with different trees after them."""
    out, used = [], set()
    for tag, number in (("A", FIRST_A), ("B", FIRST_B)):
        groups = {}
        for r in rows:
            if r.get("code") == 0 and not r["harm"] and "post" in r and "deep" not in r and (tag == "A") == (not any(r["deny"].values())):
                groups.setdefault((r["prog"], r["links_changed"]), []).append(r)
        lists = [rng.sample(groups[k], len(groups[k])) for k in sorted(groups)]
        have = 0
        while have < number and any(lists):
            for one in lists:
                while one and have < number:
                    r = one.pop()
                    if r["post"] not in used:
                        used.add(r["post"])
                        out.append((tag, r))
                        have += 1
                        break
    return out


def stacked(p):
    return [p + a + b for a in ("/", "/.") for b in ("/", "/.")]


def odd(p):
    """The path forms from outside the grammar."""
    head, last = p.rsplit("/", 1)
    top = p.strip("/").split("/")[0]
    out = [head + "//" + last, head + "/./" + last, "/" + top + "/.." + p, head + "/" + last.upper()]
    if head:
        out.append(head.upper() + "/" + last)
    return [q for q in out if q != p]


def singles(rows, root, rng):
    plain = {(r["prog"], tuple(r["operands"])) for r in rows if r["part"] == "A"}
    pairs = {p: sorted(o for q, o in plain if q == p) for p in ("cp", "mv", "rm", "cat")}
    triples = {p: sorted({tuple(r["operands"]) for r in rows if r["part"] == "C" and r["prog"] == p}) for p in ("cp", "mv")}
    opts = {"cp": CORE, "mv": ([], ["-f"]), "rm": ([], ["-r"], ["-R"], ["-d"], ["-rf"]), "cat": ([],)}
    made = {"form": [], "opt": [], "ext": []}
    for kind in ("form", "ext"):
        simple = (lambda p: [p + "/", p + "/."]) if kind == "form" else odd
        double = stacked if kind == "form" else (lambda p: [q + e for q in odd(p) for e in ("/", "/.")])
        while len(made[kind]) < SINGLE:
            prog = rng.choice(("cp", "cp", "cp", "mv", "mv", "rm", "rm", "cat"))
            words = rng.choice(opts[prog])
            if prog in ("rm", "cat"):
                ops = list(rng.choice(pairs[prog]))
                if rng.random() < 0.5:
                    ops += rng.choice(pairs[prog])
            else:
                ops = list(rng.choice(triples[prog] if rng.random() < 0.4 and triples[prog] else pairs[prog]))
            if len(ops) > 1 and rng.random() < 0.5:
                i, j = rng.sample(range(len(ops)), 2)
                ops[i] = rng.choice(simple(ops[i]))
                ops[j] = rng.choice(simple(ops[j]) + ([ops[j] + "/", ops[j] + "/."] if kind == "ext" else []))
                if kind == "form" and len(ops) == 2 and prog in ("cp", "mv"):
                    continue  # part B has this pair
            else:
                i = rng.randrange(len(ops))
                ops[i] = rng.choice(double(ops[i]))
            made[kind].append((prog, words, ops))
    while len(made["opt"]) < SINGLE:
        prog = rng.choice(("cp", "cp", "cp", "rm", "rm", "mv", "cat"))
        known = guard_hook.OPTIONS[prog]
        letters = rng.sample(sorted(set(known) if rng.random() < 0.7 else {x for o in cg.PART_A[prog] for x in o}), rng.choice((2, 2, 3)))
        words = rng.choice((["-" + "".join(letters)], ["-" + x for x in letters], ["-" + letters[0], "-" + "".join(letters[1:])]))
        words = words + (["--"] if rng.random() < 0.3 else [])
        ops = list(rng.choice(triples[prog] if prog in triples and triples[prog] and rng.random() < 0.2 else pairs[prog]))
        made["opt"].append((prog, words, ops))
    return made


def one(job):
    index, (name, spec, policy), base, folder = job
    rng = random.Random(f"{SEED}-{index}")
    rows = read_rows(pathlib.Path(folder) / f"R_{index:02}.jsonl.gz")
    place = Place(spec, policy, base)
    out, lost = [], {}

    def drop(why):
        lost[why] = lost.get(why, 0) + 1

    def run(kind, prog, words, ops, tree_rows, before, first=None):
        """One command on the tree `before`. Returns True if the tree is not `before` after it."""
        if not inside(place.root, ops):
            drop("operand outside")
            return False
        deny = place.parents(tree_rows, prog, words, ops)
        code, harm, tree, deep = execute(place.root, place.start, policy, prog, words, ops)
        row = {"kind": kind, "prog": prog, "words": words, "operands": ops, "code": code, "harm": harm, "deny": deny}
        if first is not None:
            row["first"] = first
        if deep:
            row["deep"] = 1
        out.append(row)
        return deep or tree != before

    for kind, items in singles(rows, place.root, rng).items():
        seen = set()
        for prog, words, ops in items:
            key = (prog, tuple(words), tuple(ops))
            if key in seen:
                continue
            seen.add(key)
            if run(kind, prog, words, ops, place.start_rows, place.start_tree):
                place.reset()
    for n, (tag, first) in enumerate(firsts(rows, rng)):
        place.reset()
        if not inside(place.root, first["operands"]):
            drop("first outside")
            continue
        _, harm, after, deep = execute(place.root, place.start, policy, first["prog"], first["words"], first["operands"])
        if harm or deep or short(sorted(after.items())) != first["post"]:
            drop("first command gives another tree")
            continue
        if not links_inside(place.root, after):
            drop("a link of the new tree leaves the root")
            continue
        try:
            tree_rows = rows_of_tree(after)
            pool = grammar(name, index, two_step.spec_of(after), policy, base, True)
        except Exception as why:
            drop("the grammar has no list for the new tree: " + type(why).__name__)
            continue
        core = [r for r in pool if r["words"] in CORE]
        picked = rng.sample(core, min(SECOND // 2, len(core)))
        picked += rng.sample(pool, min(SECOND - len(picked), len(pool)))
        out.append({"kind": "first", "first": n, "group": tag, "prog": first["prog"], "words": first["words"], "operands": first["operands"], "deny": first["deny"], "post": first["post"]})
        seen = set()
        for r in picked:
            key = (r["prog"], tuple(r["words"]), tuple(r["operands"]))
            if key in seen:
                continue
            seen.add(key)
            if run("seq", r["prog"], r["words"], r["operands"], tree_rows, after, n):
                place.reset()
                execute(place.root, place.start, policy, first["prog"], first["words"], first["operands"])
    left = sorted(os.listdir(place.folder))
    assert left == ["guard-policy.json", "r"], left
    write_rows(pathlib.Path(folder) / f"C_{index:02}.jsonl.gz", out)
    kinds = {}
    for r in out:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    return kinds, lost


if __name__ == "__main__":
    t0 = time.time()
    worlds = sys.argv[1] if len(sys.argv) > 1 else HERE / "worlds12.json"
    folder = sys.argv[2] if len(sys.argv) > 2 else HERE / "records"
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    try:
        with concurrent.futures.ProcessPoolExecutor(PROCS) as pool:
            got = list(pool.map(one, [(i, w, base, str(folder)) for i, w in enumerate(load_worlds(worlds))]))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    for part in (0, 1):
        total = {}
        for g in got:
            for k, v in g[part].items():
                total[k] = total.get(k, 0) + v
        print(("commands", "left out")[part], total)
    print("seconds", round(time.time() - t0, 1))
