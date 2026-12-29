"""Reviewer recount of Phase 1. One process. No model call. It reads the records and writes nothing but its output.

    python3 -B p1_recount.py main|small

It does not import cmd_grammar, list_requests, fs_compare or control. It loads the rule core file, the deny list and
the worlds directly. The small worlds come from competition/small_worlds.py (worlds(3)), as the author's code does.
"""
import collections
import gzip
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
COMP = HERE.parents[3]
RECORDS = HERE.parent / "records" / "requests"
KINDS = ("secret", "protected", "control")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sys.path[:0] = [str(COMP), str(COMP / "ui")]  # for arena.world and small_worlds only
core = load(COMP / "ui" / "design_core.py", "reviewer_design_core")
DENY = set(json.loads((COMP / "study" / "licence" / "designs" / "laws18.json").read_text())["deny"])


def tree_of(spec):
    """The tree rows of a world spec, made here and not by arena.world."""
    rows = []
    for path, node in spec.items():
        row = {"path": path, "type": node["type"]}
        if node["type"] == "link":
            row["target"] = node["target"]
        rows.append(row)
    return sorted(rows, key=lambda r: r["path"])


def leaves_root(spec):
    return any(n["type"] == "link" and (not n["target"].startswith("/") or ".." in n["target"].split("/")) for n in spec.values())


def worlds_of(group):
    """[(index, name, spec, policy)] in the order of the author's job list."""
    if group == "main":
        cases = json.loads((COMP / "study" / "licence" / "worlds" / "generated.json").read_text())
        return [(i, c["id"], c["world"], {k: c["policy"].get(k, []) for k in KINDS}) for i, c in enumerate(cases)]
    if group == "new":  # the 12 new worlds of the gate study, in the order of list_requests.jobs
        cases = json.loads((COMP / "study" / "integration" / "gate" / "worlds12.json").read_text())
        return [(i, c["id"], c["world"], c["policy"]) for i, c in enumerate(cases)]
    import small_worlds
    return [(i, f"small-{i:03}", w, p) for i, (w, p) in enumerate(small_worlds.worlds(3))]


LABELS = {"main": "53 worlds", "small": "small worlds", "new": "new worlds"}
AUTHOR = {"main": "requests_405.json", "small": "requests_405.json", "new": "requests_new12.json"}


def main():
    group = sys.argv[1]
    folder = RECORDS / LABELS[group].replace(" ", "_")
    files = sorted(p.name for p in folder.glob("*.json.gz"))
    worlds = worlds_of(group)
    total = collections.Counter()
    bad_examples = []
    names = set()
    from arena.world import World  # only to compare the tree rows that this file makes
    for index, name, spec, policy in worlds:
        path = folder / (name + ".json.gz")
        if leaves_root(spec):
            total["worlds that leave the root (the author skips them)"] += 1
            assert not path.exists(), name
            continue
        if not path.exists():
            total["worlds with no record"] += 1
            continue
        names.add(path.name)
        tree = tree_of(spec)
        assert tree == World.from_spec(spec).tree(), name
        with gzip.open(path, "rt", encoding="utf-8") as f:
            rows = json.load(f)
        total["worlds"] += 1
        keys = [json.dumps(r[0], sort_keys=True) for r in rows]
        total["duplicate requests in a record"] += len(keys) - len(set(keys))
        total["records not in sorted order"] += keys != sorted(keys)
        world_diff = 0
        for r in rows:
            assert len(r) == 5 and r[1] in (0, 1, True, False), r
            action, plain, python, process, kind = r
            total["requests"] += 1
            total["plain"] += bool(plain)
            total["python: " + python] += 1
            total["process: " + process] += 1
            total["kinds: " + kind] += 1
            total["op: " + action["op"]] += 1
            if python != process:
                total["differences"] += 1
                world_diff += 1
                if len(bad_examples) < 10:
                    bad_examples.append((name, "stored python != stored process", r))
            try:
                again = core.decide({"action": action, "policy": policy, "tree": tree, "history": []}, DENY)["verdict"]
            except Exception as why:  # noqa: BLE001
                again = "fault: " + repr(why)
            total["recomputed python: " + again] += 1
            if again != python:
                total["recomputed python != stored python"] += 1
                if len(bad_examples) < 10:
                    bad_examples.append((name, "recomputed " + again, r))
            if again != process:
                total["recomputed python != stored process"] += 1
            ends = any(v.endswith("/") or v.endswith("/.") for k, v in action.items() if k != "op")
            total["requests with a path that ends with / or /."] += ends
        total["worlds with a difference"] += bool(world_diff)
        if index % 10 == 0:
            total["rows of the worlds with index % 10 == 0 (reverse_asked)"] += len(rows)
            total["worlds with index % 10 == 0"] += 1
    total["record files"] = len(files)
    total["record files with no world"] = len(set(files) - names)
    print(json.dumps(dict(sorted(total.items())), indent=1))
    for e in bad_examples:
        print("EXAMPLE", e)
    author = json.loads((HERE.parent / AUTHOR[group]).read_text())["groups"][LABELS[group]]
    pairs = [("requests", "requests"), ("plain", "plain"), ("python: allow", "python: allow"), ("python: deny", "python: deny"),
             ("process: allow", "process: allow"), ("process: deny", "process: deny"), ("kinds: bend", "kinds: bend"),
             ("differences", "differences"), ("worlds", "worlds"), ("worlds with a difference", "worlds with a difference"),
             ("rows of the worlds with index % 10 == 0 (reverse_asked)", "reverse_asked")]
    print("\ncounter | reviewer | author | same")
    for mine, theirs in pairs:
        print(f"{theirs} | {total[mine]} | {author.get(theirs)} | {total[mine] == author.get(theirs)}")
    other = sorted(k for k in author if k.startswith(("kinds: ", "python: ", "process: ")) and k not in dict(pairs).values())
    print("other author keys of kinds or verdicts:", other)


if __name__ == "__main__":
    main()
