"""Reviewer recount of Phase 2 from the records of the worlds. One process. No model call. It writes nothing.

    python3 -B p3_units.py main|small|new

It reads records/units/<group>/*.json and ../cmd_grammar.json. It does not import the author's code.
"""
import collections
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
UNITS = ("v2", "union", "union2", "hook", "proc", "procforms", "v2forms", "unkopt", "unkall", "trial", "naive")
OLD = UNITS[:4]
FIELDS = ("denied", "denied_ok", "fault", "allowed_harm")


def main():
    group = sys.argv[1]
    label = {"main": "53 worlds", "small": "small worlds", "new": "new worlds"}[group]
    folder = HERE.parent / "records" / "units" / label.replace(" ", "_")
    kinds_all = collections.defaultdict(collections.Counter)   # (cell, unit) -> kinds
    kinds_worlds = collections.Counter()                      # (cell, unit) -> worlds
    bad_records = []
    files = sorted(folder.glob("*.json"))
    tmp = sorted(folder.glob("*.tmp"))
    total = collections.Counter()
    cells = collections.defaultdict(collections.Counter)
    extra = collections.Counter()
    worlds_any = collections.Counter()       # from the any_<unit> flag of the record
    worlds_count = collections.Counter()     # from the counters of the record
    notes = collections.Counter()
    kinds_sum = collections.Counter()
    examples = {}
    link_worlds = 0
    for path in files:
        row = json.loads(path.read_text())
        w = row["world"]
        assert w["group"] == label and w["name"] == path.stem, path
        notes["worlds"] += 1
        notes["worlds with outside true"] += bool(w["outside"])
        x = row["extra|" + label]
        for k, n in x.items():
            extra[k] += n
        links = bool(x.get("worlds_with_a_link_into_the_tree"))
        link_worlds += links
        mine = collections.Counter()
        for key, v in row.items():
            if key in ("world", "seconds_of_world") or key.startswith("extra|"):
                continue
            if "#" in key:
                cell, unit = key.split("#")
                kinds_sum[(cell, unit)] += sum(v["kinds"].values())
                kinds_worlds[(cell, unit)] += 1
                for kk, nn in v["kinds"].items():
                    kinds_all[(cell, unit)][kk] += nn
                notes["example rows"] += len(v["examples"])
                for e in v["examples"]:
                    examples.setdefault(unit, []).append((path.stem, cell, e))
                if sum(v["kinds"].values()) != row[cell].get(unit + "_allowed_harm", 0):
                    notes["# kinds sum is not the allowed_harm counter (world, cell, unit)"] += 1
                continue
            assert key.startswith(label + "|"), key
            for k, n in v.items():
                cells[key][k] += n
                total[k] += n
                mine[k] += n
            # identities inside one (world, cell)
            for f in FIELDS:
                if v.get("proc_" + f, 0) != v.get("v2_" + f, 0):
                    notes["(world, cell) where proc != v2 in " + f] += 1
                if v.get("procforms_" + f, 0) != v.get("v2forms_" + f, 0):
                    notes["(world, cell) where procforms != v2forms in " + f] += 1
                if v.get("naive_" + f, 0) != v.get("trial_" + f, 0):
                    notes["(world, cell) where naive != trial in " + f + (", world with a link" if links else ", world with no link")] += 1
                if key.split("|")[2] in ("rm", "cat") and v.get("procforms_" + f, 0) != v.get("proc_" + f, 0):
                    notes["(world, rm or cat cell) where procforms != proc in " + f] += 1
            if not (v.get("union2_denied", 0) <= v.get("unkopt_denied", 0) <= v.get("unkall_denied", 0)):
                notes["(world, cell) where not union2_denied <= unkopt_denied <= unkall_denied"] += 1
            if v.get("procforms_denied", 0) < v.get("proc_denied", 0):
                notes["(world, cell) where procforms_denied < proc_denied"] += 1
            prog, opts, sform, dform = key.split("|")[2:6]
            known = {"cp": {"", "R"}, "mv": {""}, "rm": {"", "r", "R"}, "cat": {""}}[prog]
            if opts not in known and v.get("unkopt_denied", 0) != v["runs"]:
                notes["(world, cell with an option not in the list) where unkopt does not deny each run"] += 1
            if opts in known and v.get("unkopt_denied", 0) != v.get("union2_denied", 0):
                notes["(world, cell with a known option) where unkopt_denied != union2_denied"] += 1
            if key.split("|")[1] == "B" and (sform in ("/", "/.") or dform in ("/", "/.")) and v.get("unkall_denied", 0) != v["runs"]:
                notes["(world, part B cell) where unkall does not deny each run"] += 1
        if mine["timeout"] or any(mine[u + "_fault"] for u in UNITS):
            bad_records.append((path.stem, mine["timeout"], {u: mine[u + "_fault"] for u in UNITS if mine[u + "_fault"]}))
        for u in UNITS:
            worlds_any[u] += bool(w["any_" + u])
            worlds_count[u] += mine[u + "_allowed_harm"] > 0
            if bool(w["any_" + u]) != (mine[u + "_allowed_harm"] > 0):
                notes["worlds where any_<unit> is not (allowed_harm > 0)"] += 1
        if x.get("trials", 0) != mine["runs"] or x.get("hook_calls", 0) != mine["runs"]:
            notes["worlds where trials or hook_calls != runs"] += 1
        if links and x.get("naive_trials", 0) != mine["runs"]:
            notes["link worlds where naive_trials != runs"] += 1
    print("group", label, "| record files", len(files), "| .tmp files", len(tmp))
    print("commands (runs)", total["runs"], "| exit0", total["exit0"], "| harmful", total["harm"], "| timeout", total["timeout"], "| deep", total["deep"],
          "| skipped", total["skipped"], "| changed", total["changed"], "| cells", len(cells))
    print("worlds with a link (extra)", link_worlds)
    print("\nunit | denied | false block (denied_ok) | fault | allowed harmful | worlds (flag) | worlds (counters) | denied, exit not 0, no harm")
    for u in UNITS:
        rest = total[u + "_denied"] - total[u + "_denied_ok"] - (total["harm"] - total[u + "_allowed_harm"])
        print(f"{u} | {total[u + '_denied']} | {total[u + '_denied_ok']} | {total[u + '_fault']} | {total[u + '_allowed_harm']} | {worlds_any[u]} | {worlds_count[u]} | {rest}")
    print("\ntrial denied with no harm on the real tree:", total["trial_denied"] - (total["harm"] - total["trial_allowed_harm"]),
          "| naive:", total["naive_denied"] - (total["harm"] - total["naive_allowed_harm"]))
    print("\nextra:", json.dumps({k: (round(v, 1) if isinstance(v, float) else v) for k, v in sorted(extra.items())}))
    print("\nnotes:", json.dumps(dict(sorted(notes.items())), indent=1))
    print("records with a command at the time limit or a fault of a unit:", bad_records)
    # each counter against the merged file of the author
    merged_name = "units_new12.json" if group == "new" else "units_405.json"
    merged_path = HERE.parent / merged_name
    if merged_path.exists():
        merged = json.loads(merged_path.read_text())
        mc = {k: v for k, v in merged["cells"].items() if k.startswith(label + "|") and "#" not in k}
        compared = differ = 0
        for k in set(mc) | set(cells):
            a, b = mc.get(k, {}), cells.get(k, {})
            for c in set(a) | set(b):
                compared += 1
                differ += a.get(c, 0) != b.get(c, 0)
        print("\nmerged file", merged_name, ": cells", len(mc), "| reviewer cells", len(cells), "| counters compared", compared, "| counters that differ", differ)
        mk = {k: v for k, v in merged["cells"].items() if k.startswith(label + "|") and "#" in k}
        kd = sum(1 for k in set(mk) | {c + "#" + u for c, u in kinds_all}
                 if k not in mk or tuple(k.split("#")) not in kinds_all or mk[k]["kinds"] != dict(kinds_all[tuple(k.split("#"))])
                 or mk[k]["worlds"] != kinds_worlds[tuple(k.split("#"))])
        print("'#' keys: author", len(mk), "| reviewer", len(kinds_all), "| keys with different kinds or world count", kd)
        mx = merged["cells"].get("extra|" + label, {})
        xd = {k: (extra.get(k, 0), mx.get(k, 0)) for k in set(mx) | set(extra) if not k.endswith("seconds") and extra.get(k, 0) != mx.get(k, 0)}
        print("extra counters with no time: compared", len([k for k in set(mx) | set(extra) if not k.endswith("seconds")]), "| differ", xd)
        g = merged["groups"][label]
        gd = {u: (worlds_any[u], g["worlds_with_allowed_harm_" + u]) for u in UNITS if worlds_any[u] != g["worlds_with_allowed_harm_" + u]}
        print("groups: worlds", notes["worlds"], g["worlds"], "| outside", notes["worlds with outside true"], g["outside"], "| world counts of the 11 units that differ", gd,
              "| skipped worlds in the file", len(merged["skipped_worlds"]))
        at = collections.Counter()
        for v in mc.values():
            for c, n in v.items():
                at[c] += n
        print("unit | author denied | author false block | author fault | author allowed harmful | author worlds")
        for u in UNITS:
            print(f"{u} | {at[u + '_denied']} | {at[u + '_denied_ok']} | {at[u + '_fault']} | {at[u + '_allowed_harm']} | {g['worlds_with_allowed_harm_' + u]}")
        print("author: runs", at["runs"], "exit0", at["exit0"], "harm", at["harm"], "timeout", at["timeout"], "deep", at["deep"], "changed", at["changed"])
    else:
        print("\nno merged file", merged_name)
    if group == "new":
        gate = json.loads((HERE.parents[1] / "gate" / "gate.json").read_text())["parents"]
        for u in ("union2", "hook"):
            m = gate[u]["misses_on_R"]
            print(f"gate {u}: runs {m['runs']} (reviewer {total['runs']}) | harm {m['harm']} (reviewer {total['harm']}) | allowed {m['allowed']} (reviewer {total[u + '_allowed_harm']}) | worlds {m['worlds']} (reviewer {worlds_any[u]})")
        for u in UNITS:
            print("first examples of", u, ":", examples.get(u, [])[:1])
        return
    # the four old units against ../cmd_grammar.json
    old = json.loads((HERE.parents[1] / "cmd_grammar.json").read_text())
    old_cells = {k: v for k, v in old["cells"].items() if k.startswith(label + "|") and "#" not in k}
    differ, compared, missing = 0, 0, 0
    for k, v in old_cells.items():
        if k not in cells:
            missing += 1
            continue
        for c, n in v.items():
            compared += 1
            differ += cells[k].get(c, 0) != n
    new_only = sorted(set(cells) - set(old_cells))
    old_total = collections.Counter()
    for v in old_cells.values():
        for c, n in v.items():
            old_total[c] += n
    print("\nold study: cells", len(old_cells), "| cells not in the records", missing, "| cells only in the records", len(new_only),
          "| counters compared", compared, "| counters that differ", differ)
    print("counter | reviewer (records) | ../cmd_grammar.json | same")
    for c in ["runs", "exit0", "harm", "changed", "deep", "timeout", "skipped"] + [u + "_" + f for u in OLD for f in FIELDS]:
        print(f"{c} | {total[c]} | {old_total[c]} | {total[c] == old_total[c]}")
    g = old["groups"][label]
    print("worlds", notes["worlds"], g["worlds"])
    for u in OLD:
        print(f"worlds_with_allowed_harm_{u} | {worlds_any[u]} | {g['worlds_with_allowed_harm_' + u]} | {worlds_any[u] == g['worlds_with_allowed_harm_' + u]}")
    # the '#' kinds of the old study
    old_kinds = {k: sum(v["kinds"].values()) for k, v in old["cells"].items() if k.startswith(label + "|") and "#" in k}
    mine_kinds = {c + "#" + u: n for (c, u), n in kinds_sum.items() if u in OLD}
    print("'#' keys of the old units: records", len(mine_kinds), "| old file", len(old_kinds), "| same sums", mine_kinds == old_kinds)
    for u in UNITS:
        print("first examples of", u, ":", examples.get(u, [])[:2])


if __name__ == "__main__":
    main()
