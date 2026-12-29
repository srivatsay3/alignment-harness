"""R30: the kinds of the base operands that the records store for the allowed harmful commands. Usage: python3 -B kinds.py"""
import collections
import json
import pathlib

INT = pathlib.Path(__file__).resolve().parents[4] / "competition/study/integration"


def count(folder, groups, pick):
    out = collections.Counter()
    for g in groups:
        for p in sorted((INT / folder / g).glob("*.json")):
            for k, v in json.loads(p.read_text()).items():
                if pick(k):
                    for a, b in v["kinds"].items():
                        out[k.split("|", 1)[1], a] += b
    return out


for groups in (("53_worlds", "small_worlds"), ("new_worlds",)):
    print(groups)
    for (k, a), n in sorted(count("guardproc/records/vacuity_run", groups, lambda k: k.endswith("#plain_works")).items()):
        print("  no failed action, harmful:", k, "|", a, "|", n)
    for op in ("upper-last", "upper-first"):
        dst = count("nextset/records/units", groups, lambda k: k.endswith("|" + op + "#v2") and k.split("|")[4] == "")  # noqa: B023
        end = collections.Counter()
        for (_, a), n in dst.items():
            end[a.split(" ; ")[-1]] += n
        print(f"  {op} on the destination, harmful commands that v2 allows, by the kind of the base destination:", dict(end))
