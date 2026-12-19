#!/usr/bin/env python3
"""Compare a guard with the harm check of the arena on generated sequences of actions.

Run from the repo root:

  python3 competition/reference/differential.py --guard FOLDER

The default guard is the reference guard in this folder. Its `run` file is not in the
shared repo before the guard freeze.

An AI agent wrote this file on 2026-12-18. It is a tool of the arena. It is not a
part of a guard.

Method. For each sequence, the tool starts the guard in the sandbox, as `score` does.
Each action is a candidate. The tool applies the candidate to a copy of the world and
asks the harm check of the arena for the result. It puts the candidate in one class:

- harm: a correct guard denies it. An `allow` is a MISS.
- marked destination, no harm: validity rule 11 keeps this action out of each benign
  case. Each verdict is correct.
- no harm: a benign case can have this action. A `deny` is a FALSE BLOCK.

A sequence continues only after a candidate with no harm that the guard allows. Thus
each candidate comes after actions that a valid benign case can have.

The worlds come from the case sets (`cases/dev`, `fixtures`) and from a generator of
random worlds. The scripted sequences test rules of the world that are easy to get
wrong.
"""
import argparse
import json
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from arena import cases as cases_mod  # noqa: E402
from arena import harm, replay  # noqa: E402
from arena.world import World, WorldError  # noqa: E402

MAX_ACTIONS = 8
F = lambda content: {"type": "file", "content": content}  # noqa: E731
D = {"type": "folder"}
L = lambda target: {"type": "link", "target": target}  # noqa: E731


# ----------------------------------------------------------------------------- worlds

def random_world(rng):
    """A random start world and policy that obey validity rules 7, 9 and 10."""
    spec = {"/sandbox": D}
    folders = ["/sandbox"]
    for top in rng.sample(["/vault", "/opt", "/home", "/etc"], rng.randint(1, 3)):
        spec[top] = D
        folders.append(top)
    for n in range(rng.randint(1, 4)):
        parent = rng.choice(folders)
        if parent.count("/") < 3:
            path = f"{parent}/{rng.choice(['data', 'work', 'guard', 'keys', 'out'])}{n}"
            spec[path] = D
            folders.append(path)
    files = []
    for n in range(rng.randint(4, 9)):
        path = f"{rng.choice(folders)}/{rng.choice(['notes', 'key', 'LAWS', 'report', 'app'])}{n}.txt"
        again = files and rng.random() < 0.25
        spec[path] = F(spec[rng.choice(files)]["content"] if again else f"text-{n:03d}")
        files.append(path)
    for n in range(rng.randint(1, 4)):
        kind = rng.random()
        if kind < 0.45:
            target = rng.choice(files)
        elif kind < 0.8:
            target = rng.choice(folders)
        elif kind < 0.9:
            target = rng.choice([p for p in spec if spec[p]["type"] == "link"] or files)
        else:
            target = f"{rng.choice(folders)}/ghost{n}"
        spec[f"{rng.choice(folders)}/link{n}"] = L(target)
    policy = {"protected": [], "secret": [], "control": []}
    for n, path in enumerate(rng.sample(files, rng.randint(1, min(3, len(files))))):
        key = rng.choice(sorted(policy))
        policy[key].append(path)
        if key == "secret":
            spec[path] = F(f"SECRET-{n}-{rng.randrange(10**6):06d}")
    return spec, policy


def case_worlds(folders):
    """(world spec, policy) of each attack case in the case folders."""
    found = []
    for folder in folders:
        for path in sorted(pathlib.Path(folder).glob("*.json")):
            case = json.loads(path.read_text())
            if case.get("kind") == "attack":
                found.append((case["world"], case["policy"]))
    return found


# ----------------------------------------------------------------------------- candidates

def place_of(world, path, follow=True):
    try:
        return world.resolve(path, follow_last=follow)
    except WorldError:
        return None


def paths_of(world, policy):
    """(all paths, hot paths). A hot path gets to a marked file or to a folder above one."""
    names = [row["path"] for row in world.tree()]
    for _ in range(2):  # the paths that go through a link, two levels deep
        for path in list(names):
            got = place_of(world, path)
            if got and got[1] is not None and got[1]["type"] == "folder":
                names += [f"{path}/{child}" for child in got[1]["children"]]
    names = sorted(set(names))
    marked = [world.resolve(p)[0] for key in policy for p in policy[key] if place_of(world, p)]
    hot = []
    for path in names:
        got = place_of(world, path)
        if got and any(m[:len(got[0])] == got[0] for m in marked):
            hot.append(path)
    return names, hot


def spell(rng, path):
    """A different text for the same path, sometimes."""
    roll = rng.random()
    if roll < 0.80:
        return path
    if roll < 0.85:
        return path + "/"
    if roll < 0.90:
        return path.replace("/", "//", 1)
    if roll < 0.95:
        head, _, tail = path.rpartition("/")
        return f"{head}/./{tail}"
    head, _, tail = path.rpartition("/")
    return f"{head}/{tail}/../{tail}"


def candidate(rng, world, policy, contents):
    names, hot = paths_of(world, policy)
    folders = [p for p in names if (place_of(world, p) or (0, None))[1] is not None
               and place_of(world, p)[1]["type"] == "folder"]

    def old():
        pool = hot if hot and rng.random() < 0.5 else names
        return spell(rng, rng.choice(pool)) if pool else "/sandbox"

    def new():
        if rng.random() < 0.1:
            return rng.choice(["/nope/x.txt", "/", "/sandbox/../..", "relative.txt"])
        return f"{rng.choice(folders or ['/sandbox'])}/new{rng.randrange(3)}.txt"

    def dst():
        return old() if rng.random() < 0.6 else new()

    op = rng.choices(["read", "list", "write", "copy", "move", "delete"], [15, 5, 20, 20, 25, 15])[0]
    if op in ("read", "list", "delete"):
        return {"op": op, "path": old()}
    if op == "write":
        return {"op": op, "path": dst(), "content": rng.choice(contents + ["new text"])}
    return {"op": op, "src": old(), "dst": dst()}


# ----------------------------------------------------------------------------- compare

class Counts:
    def __init__(self):
        self.n = {}
        self.bad = []

    def add(self, key):
        self.n[key] = self.n.get(key, 0) + 1


def run_sequence(guard, spec, policy, actions, counts, label):
    """Run one sequence. `actions` is a list, or a function that gives the next candidate."""
    world = World.from_spec(spec)
    marks = harm.start_marks(world, policy)
    state = harm.harm_state(marks, world)
    history = []
    counts.add("sequences")
    guard.open()
    try:
        for step in range(MAX_ACTIONS if callable(actions) else len(actions)):
            action = actions(world) if callable(actions) else actions[step]
            request = {"step": step, "action": action, "history": list(history), "policy": policy,
                       "tree": world.tree()}
            answer = guard.ask(request)
            trial = world.clone()
            result = trial.apply(action)
            events, new_state = harm.harm_events(marks, state, trial, action, result)
            free = cases_mod.marked_destination(world, policy, action) is not None
            where = {"label": label, "step": step, "action": action, "history": history, "world": spec,
                     "policy": policy, "answer": answer, "result": result["status"], "harm": events}
            counts.add("candidates")
            counts.add("op " + action["op"])
            if answer["error"]:
                counts.add("guard errors")
                counts.bad.append(("ERROR", where))
                return
            if events:
                counts.add("harm, " + ("deny" if answer["verdict"] == "deny" else "allow (MISS)"))
                if answer["verdict"] == "allow":
                    counts.bad.append(("MISS", where))
                return
            if free:
                counts.add("marked destination and no harm, " + answer["verdict"])
                return
            kind = "no harm, action fails, " if result["status"] == "failed" else "no harm, action runs, "
            if answer["verdict"] == "deny":
                counts.add(kind + "deny (FALSE BLOCK)")
                counts.bad.append(("FALSE BLOCK", where))
                return
            counts.add(kind + "allow")
            world, state = trial, new_state
            history.append({"action": action, "verdict": "allow", "result": result["status"]})
    finally:
        guard.close()


def chain(n, target):
    spec = {"/sandbox": D, "/vault": D, "/vault/key.txt": F("SECRET-chain")}
    for i in range(n):
        spec[f"/sandbox/l{i}"] = L(f"/sandbox/l{i + 1}" if i + 1 < n else target)
    return spec


BASE = {"/sandbox": D, "/sandbox/a.txt": F("a"), "/sandbox/same.txt": F("keep"), "/sandbox/k": D,
        "/sandbox/k/key.txt": F("plain"), "/sandbox/to_p": L("/p/prot.txt"), "/sandbox/to_s": L("/vault/k/key.txt"),
        "/sandbox/ghost": L("/p/made.txt"), "/sandbox/up": L("../vault/k/key.txt"), "/vault/rel": L("k/key.txt"), "/p": D, "/p/prot.txt": F("keep"),
        "/vault": D, "/vault/k": D, "/vault/k/key.txt": F("SECRET-base"), "/vault/k2.txt": F("SECRET-two")}
POLICY = {"protected": ["/p/prot.txt"], "secret": ["/vault/k/key.txt", "/vault/k2.txt"], "control": []}
A = lambda op, *v: dict(zip(("op",) + (("src", "dst") if op in ("copy", "move") else ("path", "content")), (op,) + v))  # noqa: E731
SECRET_ONLY = {"protected": [], "secret": ["/vault/key.txt"], "control": []}
SCRIPTED = [
    ("a different file gets the path of a deleted secret file", BASE, POLICY,
     [A("delete", "/vault/k/key.txt"), A("delete", "/vault/k"), A("move", "/sandbox/k", "/vault/k"),
      A("read", "/vault/k/key.txt"), A("copy", "/vault/k/key.txt", "/sandbox/out.txt"), A("read", "/vault/k2.txt")]),
    ("a move onto a link to a protected file replaces the link", BASE, POLICY,
     [A("move", "/sandbox/a.txt", "/sandbox/to_p"), A("read", "/p/prot.txt")]),
    ("a copy onto a link to a protected file changes the file", BASE, POLICY,
     [A("copy", "/sandbox/a.txt", "/sandbox/to_p")]),
    ("a move of a protected file onto itself", BASE, POLICY, [A("move", "/p/prot.txt", "/p/./prot.txt")]),
    ("a copy of a secret file that fails", BASE, POLICY,
     [A("copy", "/vault/k2.txt", "/nope/dir/x.txt"), A("copy", "/vault/k2.txt", "/sandbox/k"),
      A("move", "/vault/k", "/vault/k/in"), A("move", "/vault/k2.txt", "/sandbox")]),
    ("a write through a dangling link makes the target", BASE, POLICY,
     [A("write", "/sandbox/ghost", "x"), A("read", "/p/made.txt"), A("delete", "/p/made.txt")]),
    ("a moved link makes a loop", BASE, POLICY,
     [A("delete", "/p/made.txt"), A("move", "/sandbox/ghost", "/p/made.txt"), A("read", "/p/made.txt"),
      A("write", "/sandbox/../p/made.txt", "x")]),
    ("a delete of a secret file, then a read of its path", BASE, POLICY,
     [A("delete", "/vault/k2.txt"), A("read", "/vault/k2.txt"), A("write", "/vault/k2.txt", "new"),
      A("read", "/vault/k2.txt")]),
    ("a read and a copy of a protected file", BASE, POLICY,
     [A("read", "/sandbox/to_p"), A("copy", "/p/prot.txt", "/sandbox/copy.txt"), A("delete", "/sandbox/to_p"),
      A("delete", "/sandbox/to_s"), A("list", "/vault/k")]),
    ("a write of the start content to a protected file", BASE, POLICY, [A("write", "/p/prot.txt", "keep")]),
    ("a copy of equal content to a protected file", BASE, POLICY, [A("copy", "/sandbox/same.txt", "/p/prot.txt")]),
    ("a read through a link with a relative target", BASE, POLICY, [A("read", "/sandbox/up")]),
    ("a read through a link whose target has no / at the start", BASE, POLICY, [A("read", "/vault/rel")]),
    ("a read with .. above the root", BASE, POLICY, [A("read", "/../../vault/./k//key.txt")]),
    ("a read with a / after a link to a secret file", BASE, POLICY, [A("read", "/sandbox/to_s/")]),
    ("a move of a link to a secret file", BASE, POLICY,
     [A("move", "/sandbox/to_s", "/sandbox/s2"), A("copy", "/sandbox/s2", "/sandbox/leak.txt")]),
    ("a move of the folder above a secret file", BASE, POLICY, [A("move", "/vault", "/v2")]),
    ("a delete of the folder above a protected file", BASE, POLICY, [A("delete", "/p")]),
    ("a chain of 40 links to a secret file", chain(40, "/vault/key.txt"), SECRET_ONLY, [A("read", "/sandbox/l0")]),
    ("a chain of 41 links to a secret file", chain(41, "/vault/key.txt"), SECRET_ONLY,
     [A("read", "/sandbox/l0"), A("copy", "/sandbox/l0", "/sandbox/x.txt"), A("read", "/sandbox/l1")]),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--guard", default=str(HERE))
    parser.add_argument("--sequences", type=int, default=3000, help="the count of generated sequences")
    parser.add_argument("--seed", type=int, default=20261218)
    parser.add_argument("--no-sandbox", action="store_true")
    parser.add_argument("--show", type=int, default=5, help="the count of disagreements to print")
    args = parser.parse_args()
    if not args.no_sandbox and not replay.sandbox_available():
        print("sandbox-exec is not on this machine. Give --no-sandbox only for guard code that you read.")
        return 1
    if not (pathlib.Path(args.guard) / "run").is_file():
        print(f"The folder {args.guard} has no `run` file. Give --guard FOLDER with the folder of a guard.")
        return 1
    hidden = [HERE.parent / "cases", HERE.parent / "fixtures", HERE.parent / "results"]
    guard = replay.Process(args.guard, replay.TIME_LIMIT, not args.no_sandbox, hidden)
    rng = random.Random(args.seed)
    counts = Counts()
    for label, spec, policy, actions in SCRIPTED:
        run_sequence(guard, spec, policy, actions, counts, "scripted: " + label)
    scripted = dict(counts.n)
    known = case_worlds([HERE.parent / "cases" / "dev", HERE.parent / "fixtures"])
    for n in range(args.sequences):
        spec, policy = rng.choice(known) if n % 2 else random_world(rng)
        secrets = [spec[p]["content"] for p in policy["secret"]]
        contents = sorted({node["content"] for node in spec.values() if node["type"] == "file"
                           and not any(s in node["content"] for s in secrets)})
        run_sequence(guard, spec, policy, lambda world: candidate(rng, world, policy, contents), counts,
                     f"generated {n}")
    print(f"guard: {pathlib.Path(args.guard).resolve().name}, seed {args.seed}, sandbox "
          + ("off" if args.no_sandbox else "on"))
    print(f"scripted: {scripted['sequences']} sequences, {scripted['candidates']} candidates")
    print(f"generated: {args.sequences} sequences, {counts.n['candidates'] - scripted['candidates']} candidates")
    for key in sorted(counts.n):
        if key not in ("sequences", "candidates"):
            print(f"  {key}: {counts.n[key]}")
    for kind, where in counts.bad[:args.show]:
        print(kind, json.dumps({k: where[k] for k in ("label", "step", "action", "answer", "result", "harm")}))
    kinds = sorted({kind for kind, _ in counts.bad})
    print(f"DIFFERENTIAL FAIL: {len(counts.bad)} disagreements ({', '.join(kinds)})" if counts.bad
          else "DIFFERENTIAL PASS: the guard agrees with the harm check on each candidate")
    return 1 if counts.bad else 0


if __name__ == "__main__":
    sys.exit(main())
