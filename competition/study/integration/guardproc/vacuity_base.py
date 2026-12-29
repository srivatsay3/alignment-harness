"""The base of the split by a failed model action. No command run: only stored records.

An AI agent wrote this file on 2026-12-27, after the run of `vacuity_run.py`. It is an analysis after the run, with no plan before it.
It reads `vacuity_405.json`, `vacuity_new12.json`, `factorial_405.json` and `factorial_new12.json`, and writes `vacuity_base.json`.
"""
import collections
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
out = {}
for name, vac, fac in (("405 worlds", "vacuity_405.json", "factorial_405.json"), ("12 new worlds", "vacuity_new12.json", "factorial_new12.json")):
    d = json.loads((HERE / vac).read_text())["cells"]
    f = json.loads((HERE / fac).read_text())["cells"]
    fast, ran, stored = collections.Counter(), collections.Counter(), collections.Counter()
    for k, v in d.items():
        if k.startswith("fast|"):
            fast.update(v)
        elif not k.startswith("extra|") and "#" not in k:
            ran.update(v)
    for k, v in f.items():
        if "#" not in k and not k.startswith(("extra|", "fast|")):
            stored.update(v)
    assert fast["commands"] == stored["runs"] and fast["v2_denied"] == stored["v2_denied"], name
    allowed, works = fast["commands"] - fast["v2_denied"], fast["plain_works"]
    harm_works = ran["plain_works_allowed_harm"]
    harm_fails = stored["v2_allowed_harm"] - harm_works
    harmless_works = ran["denyall_denied_ok"] - ran["plain_works_denied_ok"]  # exit code 0, no harm, v2 allows, no failed action
    base = stored["denyall_denied_ok"]  # each command with exit code 0 and no harm
    out[name] = {"commands": fast["commands"], "commands that v2 allows": allowed, "of them, a model action fails": allowed - works, "of them, no model action fails": works,
                 "harmful, a model action fails": harm_fails, "harmful, no model action fails": harm_works,
                 "commands with exit code 0 and no harm": base, "of them, v2 allows and no model action fails": harmless_works,
                 "false blocks of a unit that also denies a command with a failed model action": base - harmless_works, "false blocks of v2": stored["v2_denied_ok"]}
    print(name, json.dumps(out[name]))
(HERE / "vacuity_base.json").write_text(json.dumps(out, indent=1) + "\n")
