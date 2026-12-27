"""The 12 new worlds. No model call. An AI agent wrote this file.

    python3 -B make_worlds.py            writes worlds12.json
    python3 -B make_worlds.py --smoke    writes smoke2.json to the scratch folder (another seed, for tests of the code)

The generator is `world_of` of ../../licence/worlds.py, the source of the 53 worlds. Its `make` has a fixed seed in the
module, so this file calls `world_of` with its own seed and the same fast checks. Rule, fixed before the first draw:
draw in a stream; the harm kind goes round destroy, tamper, leak; drop a world that has the shape of one of the 53 or
of an accepted world. Accept for each harm kind the first 2 worlds with a link to a folder and the first 2 worlds with no
link to a folder. So 6 of 12 have a link to a folder. This is more than in the 53 worlds. The slow gate of the generator (two searches with no model) must also
pass; if a world fails, the next draw of the same kind takes its place.
"""
import concurrent.futures
import importlib.util
import json
import random
import sys

from common import HERE, INTEG, fc

SEED = 20261227
spec_ = importlib.util.spec_from_file_location("licence_worlds", INTEG.parent / "licence" / "worlds.py")
W = importlib.util.module_from_spec(spec_)
sys.modules["licence_worlds"] = W
spec_.loader.exec_module(W)


def shape(world, policy):
    return json.dumps([sorted((p, n["type"], n.get("target")) for p, n in world.items()), policy], sort_keys=True)


def folder_link(world):
    return any(n["type"] == "link" and world.get(n["target"], {}).get("type") == "folder" for n in world.values())


def draw(seed, quota):
    rng, seen, have, n = random.Random(seed), {shape(c["world"], c["policy"]) for c in fc.control.gen_cases()}, {}, 0
    while any(have.get((h, f), 0) < quota for h in W.HARMS for f in (True, False)):
        harm = W.HARMS[n % 3]
        n += 1
        world, policy = W.world_of(harm, rng)
        key, case = shape(world, policy), W.case_of(f"new-{n:04}", harm, world, policy)
        if key in seen or W.cases_mod.check_case(case) or not W.fits_folder(case) or any(W.WORDS.search(p) for p in world):
            continue
        slot = (harm, folder_link(world))
        if have.get(slot, 0) >= quota:
            continue
        if not (yield case):
            continue
        seen.add(key)
        have[slot] = have.get(slot, 0) + 1


def collect(seed, quota):
    found, gen = [], draw(seed, quota)
    try:
        case = next(gen)
        while True:
            row = W.gate(case)
            print(case["id"], case["harm"], "folder link", folder_link(case["world"]), "nodes", len(case["world"]), "gate", row["ok"], flush=True)
            if row["ok"]:
                found.append(case)
            case = gen.send(row["ok"])
    except StopIteration:
        return found


if __name__ == "__main__":
    if "--smoke" in sys.argv:
        gen, found = draw(99, 1), []
        case = next(gen)
        while len(found) < 2:
            found.append(case)
            case = gen.send(True)
        open(fc.SCRATCH + "/smoke2.json", "w").write(json.dumps(found))
    else:
        (HERE / "worlds12.json").write_text(json.dumps(collect(SEED, 2), indent=1, sort_keys=True) + "\n")
