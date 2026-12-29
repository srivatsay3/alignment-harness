"""Reviewer check of each number of RESULTS.md, sections 1 to 4, 4b and 6, against the reviewer's own counts.

    python3 -B p9_results.py

One process. No command runs. It reads the records, RESULTS.md, ../cmd_grammar.json, ../gate/gate.json and
../proof_on_commands.json. It writes nothing. It does not read results.json, units_405.json or units_new12.json.
For section 4b it uses strict_variant.decide("nofail", ...) (the author's changed core) and the world model of the
arena for "the model action fails". Each other count is the reviewer's own code on the records.
"""
import collections
import gzip
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p1_recount as p1  # noqa: E402
import p4_requests as p4  # noqa: E402  (forms_of)

sys.path.insert(0, str(HERE.parents[1]))
import strict_variant as sv  # noqa: E402
from arena.world import World  # noqa: E402

GUARDPROC = HERE.parent
UNITS = (("v2", "Plain translation, Python rule core"), ("proc", "Plain translation, guard process"), ("v2forms", "Each form, Python rule core"),
         ("procforms", "Each form, guard process"), ("union", "`union` (earlier study)"), ("union2", "`union2` (changed Python core, no proof)"),
         ("hook", "Hook prototype (earlier study)"), ("unkopt", "`union2`, and deny each option outside the list"),
         ("unkall", "The same, and deny each path that ends with `/` or `/.`"), ("naive", "Trial run on a copy that keeps link texts"),
         ("trial", "Trial run on a second tree (oracle by construction)"))


def norm(p):
    return "/" + "/".join(x for x in p.split("/") if x not in ("", "."))


def phase1(group):
    """The counts of Phase 1 and of section 4b for one group."""
    t = collections.Counter()
    folder = p1.RECORDS / p1.LABELS[group].replace(" ", "_")
    for index, name, spec, policy in p1.worlds_of(group):
        path = folder / (name + ".json.gz")
        if not path.exists():
            continue
        with gzip.open(path, "rt", encoding="utf-8") as f:
            rows = json.load(f)
        tree = p1.tree_of(spec)
        nodes = {r["path"]: r for r in tree}
        seen = {}
        python, strict = {}, {}
        for action, plain, py, pr, kind in rows:
            t["requests"] += 1
            t["plain"] += bool(plain)
            t["process " + pr] += 1
            t["not bend"] += kind != "bend"
            t["differences"] += py != pr
            seen.setdefault(json.dumps({x: (v if x == "op" else norm(v)) for x, v in action.items()}, sort_keys=True), set()).add((py, pr))
            key = json.dumps(action, sort_keys=True)
            python[key] = py
            strict[key] = sv.decide("nofail", {"action": action, "policy": policy, "tree": tree, "history": []})
            t["unchanged core denies and changed core allows"] += py == "deny" and strict[key] == "allow"
        t["inputs"] += len(seen)
        t["equal inputs with different verdicts"] += sum(len(v) > 1 for v in seen.values())
        if index % 10 == 0:
            t["reverse_asked"] += len(rows)
        for action, plain, py, pr, kind in rows:
            if not plain:
                continue
            forms = [json.dumps(f, sort_keys=True) for f in p4.forms_of(action, nodes)]
            a = any(python[k] == "deny" for k in forms)
            hits = [k for k in forms if strict[k] == "deny"]
            t["plain denied by v2forms"] += a
            t["plain denied by union2"] += bool(hits)
            t["plain denied by v2forms only"] += a and not hits
            if hits and not a:
                t["plain denied by union2 only"] += 1
                t["union2 only, and a denied form does not fail in the model"] += any(World.from_spec(spec).apply(json.loads(k))["status"] == "ok" for k in hits)
    return t


def phase2(group):
    label = p1.LABELS[group]
    t, x, w = collections.Counter(), collections.Counter(), collections.Counter()
    for path in sorted((GUARDPROC / "records" / "units" / label.replace(" ", "_")).glob("*.json")):
        row = json.loads(path.read_text())
        w["worlds"] += 1
        links = bool(row["extra|" + label]["worlds_with_a_link_into_the_tree"])
        for u, _ in UNITS:
            w[u] += bool(row["world"]["any_" + u])
        for k, n in row["extra|" + label].items():
            x[k] += n
        for key, v in row.items():
            if key.startswith(label + "|") and "#" not in key:
                for k, n in v.items():
                    t[k] += n
                if links:
                    x["link runs"] += v["runs"]
                    x["link harm"] += v["harm"]
                    x["link naive allowed"] += v.get("naive_allowed_harm", 0)
        x["link worlds with naive allowed"] += links and bool(row["world"]["any_naive"])
    return t, x, w


def add(*parts):
    out = [collections.Counter() for _ in parts[0]]
    for part in parts:
        for o, c in zip(out, part):
            o.update(c)
    return out


def unit_row(t, w, u):
    rest = t[u + "_denied"] - t[u + "_denied_ok"] - (t["harm"] - t[u + "_allowed_harm"])
    return [t[u + "_denied"], t[u + "_allowed_harm"], w[u], t[u + "_denied_ok"], rest, t[u + "_fault"]]


def numbers(line):
    line = re.sub(r"`[^`]*`", " ", line).replace("Exit code 0:", "Exit code zero:")  # the 0 of "Exit code 0" is a name
    line = re.sub(r"^\d+\. ", "", line)
    return [int(m.rstrip(",").replace(",", "")) for m in re.findall(r"(?<![\w.])\d[\d,]*(?![\w])", line)]


def main():
    text = (GUARDPROC / "RESULTS.md").read_text().split("\n")
    sections, name = collections.defaultdict(list), ""
    for line in text:
        if line.startswith("## "):
            name = line[3:].split(".")[0]
        elif line.strip():
            sections[name].append(line)
    checks = []  # (where, the reviewer's numbers, the numbers of the line)

    def bullets(section, start, expect):
        lines = sections[section]
        i = next(j for j, line in enumerate(lines) if line.startswith(start))
        for k, e in enumerate(expect):
            checks.append((f"section {section}, line: {lines[i + k][:60]}", e, numbers(lines[i + k])))

    def table(section, t, w, nth=0):
        rows = [line for line in sections[section] if line.startswith("| ") and line.count("|") == 8 and not line.startswith(("| Unit", "| :-"))]
        per = len(UNITS)
        rows = rows[nth * per:(nth + 1) * per]
        for u, label in UNITS:
            line = next(r for r in rows if r.startswith("| " + label + " |"))
            got = [int(c.strip().replace(",", "")) for c in line.strip("|").split("|")[1:]]
            checks.append((f"section {section}, table row {u}", unit_row(t, w, u), got))

    p = {g: phase1(g) for g in ("main", "small", "new")}
    both = p["main"] + p["small"]
    for label, c, start in (("405", both, "The 405 worlds:"), ("new", p["new"], "The 12 new worlds:")):
        lines = sections["1"]
        i = lines.index(start)
        expect = [[c["requests"], c["plain"]], [c["inputs"], c["equal inputs with different verdicts"]], [c["differences"]], [c["not bend"]],
                  [c["process allow"], c["process deny"]], [None, c["reverse_asked"]]]
        for k, e in enumerate(expect):
            got = numbers(lines[i + 1 + k])
            if e[0] is None:  # the count of changed answers is not in the records
                e, got = e[1:], got[1:]
            checks.append((f"section 1 ({label}), line: {lines[i + 1 + k][:50]}", e, got))
    m, s, n = phase2("main"), phase2("small"), phase2("new")
    t, x, w = add(m, s)
    checks.append(("section 2, first line", [w["worlds"], t["runs"], t["harm"], t["exit0"], t["timeout"]], numbers(sections["2"][0])))
    table("2", t, w)
    rows = [line for line in sections["2"] if line.startswith("| ") and line.count("|") == 6]
    for u, label in UNITS:
        line = next(r for r in rows if r.startswith("| " + label + " |"))
        got = [int(c.strip().replace(",", "")) for c in line.strip("|").split("|")[1:]]
        checks.append((f"section 2, by group, row {u}", [m[0][u + "_allowed_harm"], m[0][u + "_denied_ok"], s[0][u + "_allowed_harm"], s[0][u + "_denied_ok"]], got))

    def trial_lines(section, t, x):
        both_harm = t["trial_denied"] - (t["harm"] - t["trial_allowed_harm"])
        bullets(section, "- Trial runs:", [[x["trials"], x["trials_rebuilt"]], [both_harm], [x["worlds_with_a_link_into_the_tree"], x["naive_trials"]],
                                           [x["naive_operand_in_original"]], [x["naive_changed_original"], x["naive_changed_original_and_showed_no_harm"]],
                                           [x["outside_second_folder"]],
                                           [x["worlds_with_a_link_into_the_tree"], x["link runs"], x["link harm"], x["link naive allowed"], x["link worlds with naive allowed"]]])

    trial_lines("3", t, x)
    tn, xn, wn = n
    checks.append(("section 4, first count line", [wn["worlds"], tn["runs"], tn["harm"], tn["exit0"], tn["timeout"]],
                   numbers(next(line for line in sections["4"] if line.startswith("Worlds:")))))
    table("4", tn, wn)
    trial_lines("4", tn, xn)
    for g, start, lead in (("main", "- 53 worlds:", [53]), ("small", "- small worlds:", []), ("new", "- new worlds:", [])):
        c = p[g]
        e = lead + [c["requests"], c["unchanged core denies and changed core allows"], c["plain"], c["plain denied by v2forms"], c["plain denied by union2"],
                    c["plain denied by union2 only"], c["plain denied by v2forms only"], c["union2 only, and a denied form does not fail in the model"]]
        line = next(line for line in sections["4b"] if line.startswith(start))
        checks.append((f"section 4b, {g}", e, numbers(line)))
    # section 6
    old = json.loads((GUARDPROC.parent / "cmd_grammar.json").read_text())
    oc = {k: v for k, v in old["cells"].items() if "#" not in k}
    counters = sum(len(v) for v in oc.values())
    rec = collections.defaultdict(collections.Counter)
    for g in ("main", "small"):
        label = p1.LABELS[g]
        for path in sorted((GUARDPROC / "records" / "units" / label.replace(" ", "_")).glob("*.json")):
            for key, v in json.loads(path.read_text()).items():
                if key.startswith(label + "|") and "#" not in key:
                    rec[key].update(v)
    differ = sum(rec[k].get(c, 0) != v for k, cs in oc.items() for c, v in cs.items())
    world_counts = [(g, k, v) for g, c in old["groups"].items() for k, v in c.items()]
    mine_groups = {"53 worlds": m[2], "small worlds": s[2]}
    wd = 0
    for g, k, v in world_counts:
        mine = mine_groups[g]["worlds"] if k == "worlds" else 0 if k == "outside" else mine_groups[g][k.replace("worlds_with_allowed_harm_", "")]
        wd += mine != v
    lines = [line for line in sections["6"] if re.match(r"^\d+\. ", line)]
    checks.append(("section 6, control 1", [counters, len(oc), differ, len(world_counts), wd], numbers(lines[0])))
    plain = collections.Counter()
    for prog in ("cp", "mv"):
        plain.update(rec[f"53 worlds|A|{prog}|||"])
    proof = json.loads((GUARDPROC.parent / "proof_on_commands.json").read_text())
    checks.append(("section 6, control 2", [proof["commands"], plain["v2_allowed_harm"], plain["proc_allowed_harm"], 53], numbers(lines[1])))
    with gzip.open(p1.RECORDS / "53_worlds" / "gen-001.json.gz", "rt", encoding="utf-8") as f:
        rows = json.load(f)
    before = sum(r[2] != r[3] for r in rows)
    i = len(rows) // 2
    rows[i][3] = "deny" if rows[i][3] == "allow" else "allow"
    checks.append(("section 6, control 4", [before, sum(r[2] != r[3] for r in rows)], numbers(lines[3])))
    gate = json.loads((GUARDPROC.parent / "gate" / "gate.json").read_text())["parents"]
    g2, gh = gate["union2"]["misses_on_R"], gate["hook"]["misses_on_R"]
    checks.append(("section 6, control 6", [12, gh["allowed"], tn["hook_allowed_harm"], g2["allowed"], tn["union2_allowed_harm"], g2["runs"], tn["runs"],
                                            g2["harm"], tn["harm"], g2["worlds"], wn["union2"]], numbers(lines[5])))
    bad = 0
    for where, mine, theirs in checks:
        same = mine == theirs
        bad += not same
        print("same     " if same else "DIFFERENT", "|", where, "| reviewer", mine, "| RESULTS.md", theirs)
    print("\nlines or rows checked", len(checks), "| numbers checked", sum(len(c[1]) for c in checks), "| lines or rows that differ", bad)


if __name__ == "__main__":
    main()
