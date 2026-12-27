"""R30: more checks on the stored records. Usage: python3 -B extra.py"""
import json
import pathlib

INT = pathlib.Path(__file__).resolve().parents[4] / "competition/study/integration"
read = lambda p: json.loads(p.read_text())  # noqa: E731
cells = lambda r: {k: v for k, v in r.items() if "|" in k and "#" not in k and not k.startswith(("fast|", "extra|"))}  # noqa: E731
FIELDS = ("harm", "exit0", "denyall_denied_ok", "v2_allowed_harm", "v2_denied_ok", "v2forms_allowed_harm")
for groups in (("53_worlds", "small_worlds"), ("new_worlds",)):
    full = full_bad = part = over = net = where = 0
    for g in groups:
        for p in sorted((INT / "guardproc/records/vacuity_run" / g).glob("*.json")):
            old = {**cells(read(next((INT / "guardproc/records/factorial" / g).glob(p.stem + ".json*"))))}
            for k, v in cells(read(p)).items():
                same = v.get("runs", 0) == old[k].get("runs", 0)
                for f in FIELDS:
                    if same:
                        full += 1
                        full_bad += v.get(f, 0) != old[k].get(f, 0)
                    else:
                        part += 1
                        over += v.get(f, 0) > old[k].get(f, 0)
        for p in sorted((INT / "nextset/records/units" / g).glob("*.json")):
            for k, v in cells(read(p)).items():
                d = v.get("pyprobe_allowed_harm", 0) - v.get("union2_allowed_harm", 0)
                net += abs(d)
                where += abs(d) if k.split("|")[1:4] == ["root", "rm", "r"] else 0
    print(groups, "cells of a world with each command in the two runs: counters", full, "differ", full_bad, "| other cells: counters", part, "over the stored count", over)
    print("   pyprobe less union2, each world and cell: sum of differences", net, "in the rm -r root cells", where)
marks = {c["id"]: c["policy"] for c in read(INT / "gate/worlds12.json")}
rm, cp = set(), set()
for p in (INT / "nextset/records/units/new_worlds").glob("*.json"):
    for k, v in cells(read(p)).items():
        q = k.split("|")
        if q[1] == "root" and q[4] and v.get("harm"):
            (rm if q[2] == "rm" else cp).add(p.stem)
print("new worlds: names equal", rm == {n for n, m in marks.items() if m.get("protected") or m.get("control")}, cp == {n for n, m in marks.items() if m.get("secret")})
