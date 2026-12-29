"""Checks of the stored false blocks for the report R26. It reads JSON files only. No command runs.

    python3 -B x_checks.py

For each (world, cell) pair: the false blocks of `strictplain` and `v2forms` against the limits that follow from the
verdict patterns of `x_verdicts.py` and from the other stored counters.
"""
import collections
import json
import pathlib

import common as c

S = pathlib.Path(c.SCRATCH)
for label, groups in (("405", ("53_worlds", "small_worlds")), ("new12", ("new_worlds",))):
    ver = json.loads((S / f"x_verdicts_{label}.json").read_text())["per_world"]
    t = collections.Counter()
    for g in groups:
        for path in sorted((c.RECORDS / "factorial" / g).glob("*.json")):
            d = json.loads(path.read_text())
            for k, v in d.items():
                if "|" not in k or "#" in k:
                    continue
                n = collections.Counter(ver[path.name[:-5]][k])
                f = lambda u: v.get(u + "_denied_ok", 0)
                t["pairs"] += 1
                t["order_v2_strictplain_union2"] += not f("v2") <= f("strictplain") <= f("union2")
                t["order_v2_v2forms_union2"] += not f("v2") <= f("v2forms") <= f("union2")
                t["strictplain_more_than_its_commands"] += f("strictplain") - f("v2") > n["p0101"] + n["p0111"]
                t["v2forms_more_than_its_commands"] += f("v2forms") - f("v2") > n["p0011"] + n["p0111"]
                t["union2_more_than_its_commands"] += f("union2") - f("v2") > n["p0001"] + n["p0101"] + n["p0011"] + n["p0111"]
                t["v2_more_than_its_commands"] += f("v2") > n["p1111"]
                t["a_unit_more_than_denyall"] += any(f(u) > f("denyall") for u in ("v2", "strictplain", "v2forms", "union", "union2", "hook"))
                t["pairs_with_strictplain_false_blocks"] += f("strictplain") > 0
                t["pairs_with_v2forms_false_blocks"] += f("v2forms") > 0
    print(label, dict(t))
