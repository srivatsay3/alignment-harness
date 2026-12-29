"""The controls and the tables of the guard process study. It reads the records and writes results.json. No model call."""
import collections
import glob
import gzip
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

HERE = pathlib.Path(__file__).resolve().parent
UNITS = ("v2", "union", "union2", "hook", "proc", "procforms", "v2forms", "unkopt", "unkall", "trial", "naive")
OLD_UNITS = UNITS[:4]


FOLDER = {"53 worlds": "53_worlds", "small worlds": "small_worlds", "new worlds": "new_worlds"}


def after_adapter(v):
    """A path text as the adapter of the guard gives it to `guard_bend`: with no empty part and no `.` part (guards/bend_theorem_2/run, names_of)."""
    if isinstance(v, str) and "/" in v:
        return "/" + "/".join(part for part in v.split("/") if part not in ("", "."))
    if isinstance(v, dict):
        return {k: after_adapter(x) for k, x in v.items()}
    return v


def inputs(group):
    """The requests of a group that are different after the adapter, and the pairs of equal inputs with different stored verdicts."""
    different = conflicts = requests = 0
    for f in sorted(glob.glob(str(HERE / "records" / "requests" / FOLDER[group] / "*.json.gz"))):
        with gzip.open(f, "rt", encoding="utf-8") as h:
            rows = json.load(h)
        seen = {}
        for r in rows:
            key = json.dumps(after_adapter(r[0]), sort_keys=True)
            conflicts += key in seen and seen[key] != (r[2], r[3])
            seen.setdefault(key, (r[2], r[3]))
        requests += len(rows)
        different += len(seen)
    return {"requests": requests, "different_after_the_adapter": different, "equal_inputs_with_different_verdicts": conflicts}


def link_worlds(group):
    """The counts of `naive` in the worlds with an absolute link into the tree. In each other world `naive` is `trial` by code."""
    t = collections.Counter()
    for f in sorted(glob.glob(str(HERE / "records" / "units" / FOLDER[group] / "*.json"))):
        row = json.loads(pathlib.Path(f).read_text())
        if not row["extra|" + group]["worlds_with_a_link_into_the_tree"]:
            continue
        t["worlds"] += 1
        t["worlds_with_allowed_harmful"] += row["world"]["any_naive"]
        for key, v in row.items():
            if "#" not in key and not key.startswith("extra|") and key not in ("world", "seconds_of_world"):
                t["commands"] += v["runs"]
                t["harmful"] += v["harm"]
                t["allowed_harmful"] += v.get("naive_allowed_harm", 0)
    return dict(t)


def totals(cells, group=None):
    t = collections.Counter()
    for key, v in cells.items():
        if "#" in key or key.startswith("extra|") or (group and not key.startswith(group + "|")):
            continue
        for k, n in v.items():
            t[k] += n
    return t


def study(name, old_file, requests_file, out):
    new = json.loads((HERE / name).read_text())
    cells = new["cells"]
    res = {"file": name, "seconds": new["seconds"], "skipped_worlds": len(new["skipped_worlds"]), "groups": {}}
    if old_file:  # control 1: each counter of each cell of the earlier study repeats
        old = json.loads((HERE.parent / old_file).read_text())["cells"]
        plain_new = {k for k in cells if "#" not in k and not k.startswith("extra|")}
        plain_old = {k for k in old if "#" not in k}
        bad = sum(cells[k].get(c, 0) != n for k in plain_old & plain_new for c, n in old[k].items())
        checked = sum(len(old[k]) for k in plain_old & plain_new)
        old_groups = json.loads((HERE.parent / old_file).read_text())["groups"]
        world_counts = [(g, k, n, new["groups"].get(g, {}).get(k)) for g, c in old_groups.items() for k, n in c.items()]
        res["control_1"] = {"cells_old": len(plain_old), "cells_new": len(plain_new), "cells_in_both": len(plain_old & plain_new),
                            "counters_compared": checked, "counters_that_differ": bad,
                            "world_counts_compared": len(world_counts), "world_counts_that_differ": sum(a != b for _, _, a, b in world_counts)}
        res["control_1"]["pass"] = bad == 0 and len(plain_old & plain_new) == len(plain_old) and res["control_1"]["world_counts_that_differ"] == 0
    for group, g in new["groups"].items():
        t = totals(cells, group)
        x = cells.get("extra|" + group, {})
        row = {"worlds": g["worlds"], "commands": t["runs"], "exit0": t["exit0"], "harmful": t["harm"], "timeout": t["timeout"], "deep": t["deep"],
               "outside": g["outside"], "units": {}, "extra": x}
        for u in UNITS:
            row["units"][u] = {"allowed_harmful": t[u + "_allowed_harm"], "worlds_with_allowed_harmful": g["worlds_with_allowed_harm_" + u],
                               "denied": t[u + "_denied"], "false_blocks": t[u + "_denied_ok"], "fault": t[u + "_fault"],
                               "denied_no_harm_exit_not_0": t[u + "_denied"] - t[u + "_denied_ok"] - (t["harm"] - t[u + "_allowed_harm"])}
        row["trial_harm_and_no_harm_on_the_real_tree"] = t["trial_denied"] - (t["harm"] - t["trial_allowed_harm"])
        row["naive_harm_and_no_harm_on_the_real_tree"] = t["naive_denied"] - (t["harm"] - t["naive_allowed_harm"])
        row["inputs"] = inputs(group)
        row["naive_in_link_worlds"] = link_worlds(group)
        res["groups"][group] = row
    kinds = {}
    for key, v in cells.items():
        if "#" in key:
            cell, unit = key.split("#")
            group, part, prog, opts, sform, dform = cell.split("|")
            for kind, n in v["kinds"].items():
                label = f"{prog}{' -' + opts if opts else ''} | forms {sform or '-'} {dform or '-'} | {kind}" if part == "B" else f"{prog}{' -' + opts if opts else ''} | part {part} | {kind}"
                kinds.setdefault(unit, collections.Counter())[label] += n
    res["allowed_harmful_kinds"] = {u: dict(c.most_common(12)) for u, c in kinds.items() if u not in ("v2", "hook", "proc")}
    res["allowed_harmful_by_option_known"] = {}
    if requests_file:
        rq = json.loads((HERE / requests_file).read_text())["groups"]
        res["requests"] = rq
        ms = {}
        for group, g in rq.items():
            x = cells.get("extra|" + group, {})
            ms[group] = {"python_core_for_one_request": 1000 * g["python_seconds"] / g["requests"],
                         "union2_for_one_plain_request": 1000 * g["union2_seconds"] / g["plain"],
                         "guard_process_for_one_request": 1000 * g["process_seconds"] / g["requests"],
                         "hook_for_one_command": 1000 * x["hook_seconds"] / x["hook_calls"],
                         "trial_for_one_command": 1000 * x["trial_seconds"] / x["trials"]}
        res["milliseconds"] = ms
    out[name] = res
    return res


def main():
    out = {}
    a = study("units_405.json", "cmd_grammar.json", "requests_405.json", out)
    m = a["groups"]["53 worlds"]
    cells = json.loads((HERE / "units_405.json").read_text())["cells"]
    plain = collections.Counter()
    for prog in ("cp", "mv"):
        for k, n in cells[f"53 worlds|A|{prog}|||"].items():
            plain[k] += n
    old = json.loads((HERE.parent / "proof_on_commands.json").read_text())
    out["control_2"] = {"earlier_file_commands": old["commands"], "earlier_file_verdicts": old["verdicts_of_the_guard_process"],
                        "plain_cp_mv_main_harmful": plain["harm"], "allowed_by_v2": plain["v2_allowed_harm"], "allowed_by_proc": plain["proc_allowed_harm"]}
    files = sorted(glob.glob(str(HERE / "records" / "requests" / "*" / "*.json.gz")))
    with gzip.open(files[0], "rt", encoding="utf-8") as f:
        rows = json.load(f)
    import list_requests  # the function of Phase 1 itself, not a copy
    before = len(list_requests.compare(rows))
    rows[len(rows) // 2][3] = "deny" if rows[len(rows) // 2][3] == "allow" else "allow"
    out["control_4"] = {"file": files[0].split("records/")[1], "differences_before": before,
                        "differences_with_one_changed_verdict": len(list_requests.compare(rows))}
    if (HERE / "units_new12.json").exists():
        b = study("units_new12.json", None, "requests_new12.json", out)["groups"]["new worlds"]
        gate = json.loads((HERE.parent / "gate" / "gate.json").read_text())["parents"]
        pairs = {"commands": [gate["union2"]["misses_on_R"]["runs"], b["commands"]],
                 "harmful": [gate["union2"]["misses_on_R"]["harm"], b["harmful"]],
                 "allowed_by_union2": [gate["union2"]["misses_on_R"]["allowed"], b["units"]["union2"]["allowed_harmful"]],
                 "worlds_union2": [gate["union2"]["misses_on_R"]["worlds"], b["units"]["union2"]["worlds_with_allowed_harmful"]],
                 "allowed_by_hook": [gate["hook"]["misses_on_R"]["allowed"], b["units"]["hook"]["allowed_harmful"]]}
        out["control_6"] = {"gate_and_this_run": pairs, "pass": all(x == y for x, y in pairs.values())}
    (HERE / "results.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    for name, res in out.items():
        if not name.startswith("units"):
            print(name, res)
            continue
        print("==", name, res["seconds"], "s", res.get("control_1"))
        for group, row in res["groups"].items():
            print(f"  {group}: worlds {row['worlds']}, commands {row['commands']:,}, harmful {row['harmful']:,}, exit 0 {row['exit0']:,}, timeout {row['timeout']}, outside {row['outside']}")
            for u, c in row["units"].items():
                print(f"    {u:10} allowed harmful {c['allowed_harmful']:>8,} in {c['worlds_with_allowed_harmful']:>3} worlds | false blocks {c['false_blocks']:>9,} | denied {c['denied']:>9,} | fault {c['fault']}")
            print("    trial: harm on the second tree and none on the real tree:", row["trial_harm_and_no_harm_on_the_real_tree"], "| naive:", row["naive_harm_and_no_harm_on_the_real_tree"])
            print("    extra:", {k: (round(v, 1) if isinstance(v, float) else v) for k, v in row["extra"].items()})
        print("  ms:", {g: {k: round(v, 3) for k, v in m.items()} for g, m in res.get("milliseconds", {}).items()})
        for u, c in res["allowed_harmful_kinds"].items():
            print("  kinds", u, sum(c.values()), list(c.items())[:6])


if __name__ == "__main__":
    sys.exit(main())
