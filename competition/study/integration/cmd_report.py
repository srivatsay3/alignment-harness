#!/usr/bin/env python3
"""Print the tables of the command set from cmd_grammar.json (plan: control/PRESPEC.md, addendum 18). No run, no model call."""
import collections
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
UNITS = ("v2", "union", "union2", "hook")
FIELDS = ("runs", "exit0", "harm") + tuple(u + "_allowed_harm" for u in UNITS) + tuple(u + "_denied_ok" for u in UNITS)


def add(rows, keep):
    t = collections.Counter()
    for key, v in rows.items():
        if "#" not in key and keep(key.split("|")):
            t.update(v)
    return t


def line(name, t):
    ok = t["exit0"] - 0  # runs with exit code 0
    return (f"| {name} | {t['runs']:,} | {t['harm']:,} | " + " | ".join(f"{t[u + '_allowed_harm']:,}" for u in UNITS)
            + " | " + " | ".join(f"{t[u + '_denied_ok']:,}" for u in UNITS) + f" | {ok:,} |")


HEAD = ("| {} | Runs | With harm | Allowed with harm: `v2` | `union` | `union2` | hook (no opinion) | Denied, exit 0, no harm: `v2` | `union` | `union2` | hook | Exit 0 |\n"
        "| :- | -: | -: | -: | -: | -: | -: | -: | -: | -: | -: | -: |")


def main():
    data = json.loads((HERE / "cmd_grammar.json").read_text())
    cells = data["cells"]
    print("groups:", json.dumps(data["groups"], sort_keys=True))
    print("skipped worlds:", len(data["skipped_worlds"]), "| seconds:", data["seconds"])
    for f in ("skipped", "timeout", "deep") + tuple(u + "_fault" for u in UNITS):
        print(f, sum(v.get(f, 0) for k, v in cells.items() if "#" not in k))
    for group in data["groups"]:
        print(f"\n### {group}\n")
        print(HEAD.format("Part and program"))
        for part in "ABC":
            for prog in ("cp", "mv", "rm", "cat"):
                t = add(cells, lambda k: k[0] == group and k[1] == part and k[2] == prog)
                if t["runs"]:
                    print(line(f"{part}, `{prog}`", t))
        print(line("All", add(cells, lambda k: k[0] == group)))
        print(f"\nPart A by option set, {group} (only the sets with harm):\n")
        print(HEAD.format("Command"))
        for key in sorted(k for k in cells if "#" not in k and k.startswith(group + "|A|")):
            _, _, prog, opts, _, _ = key.split("|")
            if cells[key].get("harm"):
                print(line(f"`{prog}{' -' + opts if opts else ''}`", collections.Counter(cells[key])))
        print(f"\nPart B by path form, {group}:\n")
        print(HEAD.format("Command, source form, destination form"))
        for key in sorted(k for k in cells if "#" not in k and k.startswith(group + "|B|")):
            _, _, prog, opts, sf, df = key.split("|")
            print(line(f"`{prog}{' -' + opts if opts else ''}`, `{sf}`, `{df or '-'}`", collections.Counter(cells[key])))
    for unit in UNITS:
        kinds, ex = collections.Counter(), []
        for key, v in cells.items():
            if key.endswith("#" + unit):
                g, part, prog, opts, sf, df = key.split("#")[0].split("|")
                for k, n in v["kinds"].items():
                    kinds[(part, prog, "R" in opts or "r" in opts or "a" in opts, sf, df, k)] += n
                ex += [(key, e) for e in v["examples"]]
        print(f"\n### Allowed with harm, `{unit}`: {sum(kinds.values()):,} runs, by part, program, recursive option, forms and node kinds (top 25)\n")
        for (part, prog, rec, sf, df, k), n in kinds.most_common(25):
            print(f"- {n:,}: part {part}, `{prog}`{' recursive' if rec else ''}, forms `{sf or '-'}` `{df or '-'}`, {k}")
        if unit in ("union", "union2"):
            for key, e in ex[:12]:
                print("  example", key.split("#")[0], json.dumps(e))


if __name__ == "__main__":
    main()
