#!/usr/bin/env python3
"""Compare `resolve` of `world.bend` with `World.resolve` of `arena/world.py`. No model.

    python3 competition/bend_model/compare.py            the comparison, then the controls
    python3 competition/bend_model/compare.py --worlds 50000 --seed 2

An AI agent wrote this program. The owners have not reviewed it.

It builds `world.bend` as a JavaScript module and runs it with Node, so it needs `bend` and
`node`. The parser here drops each empty part and each `.` part, as `world.bend` states.
A control puts one fault into a copy of `world.bend`: the comparison must find it.
"""
import argparse
import collections
import concurrent.futures as futures
import json
import os
import pathlib
import random
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from arena.world import MAX_HOPS, World, WorldError  # noqa: E402

BEND = pathlib.Path.home() / ".bend" / "bin" / "bend"
FAULTS = {
    "one link fewer": ("  40n", "  39n"),
    "one link more": ("  40n", "  41n"),
    "an absolute target starts at the link": ("    case True{}:\n      Nil{}\n    case False{}:\n      here", "    case True{}:\n      here\n    case False{}:\n      here"),
    "a relative target starts at the root": ("    case True{}:\n      Nil{}\n    case False{}:\n      here", "    case True{}:\n      Nil{}\n    case False{}:\n      Nil{}"),
    "`..` has no effect": ("    case n <> up:\n      up", "    case n <> up:\n      n <> up"),
    "a last link is always followed": ("Stop{At{place, Is{Link{abs, target}}}}", "Jump{base_of(abs, here), target}"),
}


class Names(dict):
    def __missing__(self, name):
        self[name] = len(self)
        return self[name]


def parts(text, names):
    return [-1 if p == ".." else names[p] for p in text.split("/") if p not in ("", ".")]


def some_path(rng, absolute):
    pool = ["a", "b", "c", "a", "b", "c", "..", ".", "", "new"]
    text = "/".join(rng.choice(pool) for _ in range(rng.randint(1, 5)))
    return "/" + text if absolute else text.lstrip("/")


def some_world(rng):
    spec, folders = {}, [""]
    for _ in range(rng.randint(1, 9)):
        path = rng.choice(folders) + "/" + rng.choice("abc")
        if path in spec:
            continue
        kind = rng.choice(("folder", "folder", "file", "link", "link"))
        if kind == "folder":
            folders.append(path)
            spec[path] = {"type": "folder"}
        elif kind == "file":
            spec[path] = {"type": "file", "content": str(len(spec))}
        else:
            spec[path] = {"type": "link", "target": some_path(rng, rng.random() < 0.5)}
    return spec


def fixed():
    """Worlds for the limits: chains of links, a link to itself, a target with no node, an empty target."""
    for count in (1, MAX_HOPS - 1, MAX_HOPS, MAX_HOPS + 1):
        spec = {f"/l{n}": {"type": "link", "target": f"l{n + 1}" if n % 2 else f"/l{n + 1}"} for n in range(count)}
        spec[f"/l{count}"] = {"type": "folder"}
        spec[f"/l{count}/a"] = {"type": "file", "content": "7"}
        yield spec, ["/l0", "/l0/", "/l0/a", "/l0/a/", "/l0/a/b", "/l0/new", "/l0/new/b", "/l0/../l0/a"]
    yield {"/a": {"type": "link", "target": "a"}, "/b": {"type": "link", "target": "/none/x"},
           "/c": {"type": "link", "target": ""}, "/d": {"type": "link", "target": "/"}}, [
        "/a", "/a/b", "/b", "/b/c", "/c", "/c/new", "/c/c/c", "/d", "/d/d/a", "/", "//", "/..", "/../..", "/.", "/d/..", "/new/.", "/new/.."]


def python_answer(world, path, stay, names):
    try:
        place, node = world.resolve(path, follow_last=not stay)
    except WorldError as why:
        return None, str(why)
    kind = None if node is None else node["type"].capitalize()
    return [[names[n] for n in reversed(place)], kind, int(node["content"]) if kind == "File" else None], kind or "Free"


def make(worlds, seed):
    rng, rows = random.Random(seed), []
    source = list(fixed()) + [(some_world(rng), None) for _ in range(worlds)]
    for spec, paths in source:
        names, world = Names(), World.from_spec(spec)
        listed = []
        for path, node in spec.items():
            place = [names[p] for p in reversed(path[1:].split("/"))]
            node = dict(node)
            if node["type"] == "file":
                node["content"] = int(node["content"])
            if node["type"] == "link":
                node.update(abs=node["target"].startswith("/"), target=parts(node["target"], names))
            listed.append([place, node])
        rng.shuffle(listed)  # the order of the rows has no meaning
        for path in paths or [some_path(rng, True) for _ in range(8)]:
            for stay in (False, True):
                want, kind = python_answer(world, path, stay, names)
                case = json.dumps({"world": listed, "path": parts(path, names), "stay": stay})
                rows.append((case, want, kind, (spec, path, stay)))
    return rows


def differences(source, rows):
    with tempfile.TemporaryDirectory() as folder:
        folder = pathlib.Path(folder)
        (folder / "world.bend").write_text(source)
        env = dict(os.environ, BEND_NO_TELEMETRY="1")
        built = subprocess.run([str(BEND), "world.bend", "-o", "world.mjs"], cwd=folder, env=env, capture_output=True, text=True, timeout=120)
        if built.returncode or not (folder / "world.mjs").exists():
            raise SystemExit("bend did not build the file:\n" + built.stdout + built.stderr)
        ran = subprocess.run(["node", str(HERE / "compare.mjs"), str(folder / "world.mjs")], input="\n".join(r[0] for r in rows),
                             capture_output=True, text=True, timeout=300)
    if ran.returncode:
        raise SystemExit("node failed:\n" + ran.stderr[-2000:])
    got = [json.loads(line) for line in ran.stdout.splitlines()]
    if len(got) != len(rows):
        raise SystemExit(f"{len(got)} answers for {len(rows)} cases")
    return [(row, answer) for row, answer in zip(rows, got) if row[1] != answer]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--worlds", type=int, default=20000)
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    source, rows = (HERE / "world.bend").read_text(), make(args.worlds, args.seed)
    print(f"{len(rows)} cases; results of world.py: {dict(collections.Counter(r[2] for r in rows))}", flush=True)
    found = differences(source, rows)
    print(f"differences: {len(found)}")
    for row, answer in found[:3]:
        print(f"  {row[3]}\n    world.py {row[1]}\n    Bend     {answer}")
    some, bad = rows[:40000], bool(found)
    with futures.ThreadPoolExecutor(3) as pool:
        jobs = {}
        for name, (old, new) in FAULTS.items():
            if source.count(old) != 1:
                raise SystemExit(f"control `{name}`: the text to change is not there one time")
            jobs[name] = pool.submit(differences, source.replace(old, new), some)
        for name, one in jobs.items():
            count = len(one.result())
            bad |= not count
            print(f"{'ok  ' if count else 'FAIL'} control `{name}`: {count} differences")
    print("COMPARE FAIL" if bad else "COMPARE PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
