"""Reviewer comparison of the first and the second record of each world that ran again after the sleep.

    python3 -B p7_sleep.py

One process. It reads records/units_sleep/small_worlds/*.json (first) and records/units/small_worlds/*.json (second)
and writes nothing. It does not import the author's code. Time fields (a name that ends with `seconds`, and the key
`seconds_of_world`) are left out. Each other value is compared: counters, flags of the world, kinds, example rows.
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
FIRST = HERE.parent / "records" / "units_sleep" / "small_worlds"
SECOND = HERE.parent / "records" / "units" / "small_worlds"


def flat(row):
    out = {}
    for key, v in row.items():
        if key == "seconds_of_world":
            continue
        for k, n in v.items():
            if k.endswith("seconds"):
                continue
            if k == "kinds":
                for kind, m in n.items():
                    out[f"{key} : kind : {kind}"] = m
            elif k == "examples":
                out[f"{key} : examples"] = json.dumps(n, sort_keys=True)
            else:
                out[f"{key} : {k}"] = n
    return out


def main():
    files = sorted(FIRST.glob("*.json"))
    print("first records:", len(files), [f.stem for f in files])
    compared = differ = worlds = 0
    for f in files:
        g = SECOND / f.name
        if not g.exists():
            print(f.stem, "NO SECOND RECORD")
            continue
        a, b = flat(json.loads(f.read_text())), flat(json.loads(g.read_text()))
        keys = sorted(set(a) | set(b))
        diff = [(k, a.get(k, 0), b.get(k, 0)) for k in keys if a.get(k, 0) != b.get(k, 0)]
        compared += len(keys)
        differ += len(diff)
        worlds += bool(diff)
        ra, rb = json.loads(f.read_text()), json.loads(g.read_text())
        label = "small worlds|"
        tot = lambda r, c: sum(v.get(c, 0) for k, v in r.items() if k.startswith(label) and "#" not in k)  # noqa: E731
        print(f"\n{f.stem}: values compared {len(keys)}, differ {len(diff)} | first: runs {tot(ra, 'runs')}, timeout {tot(ra, 'timeout')}, "
              f"trial_fault {tot(ra, 'trial_fault')}, naive_fault {tot(ra, 'naive_fault')} | second: runs {tot(rb, 'runs')}, timeout {tot(rb, 'timeout')}, "
              f"trial_fault {tot(rb, 'trial_fault')}, naive_fault {tot(rb, 'naive_fault')}")
        for k, x, y in diff:
            print("   ", k, "| first", x, "| second", y)
    print(f"\nworlds {len(files)} | values compared {compared} | values that differ {differ} | worlds that differ {worlds}")


if __name__ == "__main__":
    main()
