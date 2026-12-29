"""Print the addendum of RESULTS.md on the changes of the rule core, from strict_variant.json and two_step.json."""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
S = json.loads((HERE / "strict_variant.json").read_text())
T = json.loads((HERE / "two_step.json").read_text()) if (HERE / "two_step.json").exists() else {}
V = ("v2", "nofail", "into", "union")
NAME = {"syscall": "system calls", "command": "plain `cp`, `mv`, `rm`, `cat`, `ls`", "command-R": "`cp -R` of a folder"}


def n(x):
    return f"{x:,}"


def table(group):
    g = S[group]
    rows = ["| Measure | " + " | ".join(f"`{v}`" for v in V) + " |", "| :- |" + " -: |" * len(V)]
    m = g["v2"]["model"]
    rows.append(f"| Harmful single actions of the model that it allows (of {n(m['harmful'])}) | " + " | ".join(n(g[v]["model"]["harmful_allowed"]) for v in V) + " |")
    rows.append(f"| Harmless actions that work in the model and that it denies (of {n(m['harmless'])}) | " + " | ".join(n(g[v]["model"]["harmless_denied"]) for v in V) + " |")
    rows.append(f"| Actions that fail in the model and that it denies (of {n(m['fails'])}) | " + " | ".join(n(g[v]["model"]["fails_denied"]) for v in V) + " |")
    for b in ("syscall", "command", "command-R"):
        c = g["v2"][b]
        rows.append(f"| As {NAME[b]}: runs with harm on the real tree that it allows (of {n(c['real_harm'])}) | " + " | ".join(n(g[v][b]["allowed_real_harm"]) for v in V) + " |")
    for b in ("syscall", "command", "command-R"):
        c = g["v2"][b]
        rows.append(f"| As {NAME[b]}: runs with no harm on the real tree that it denies (of {n(c['runs'] - c['real_harm'])}) | " + " | ".join(n(g[v][b]["denied_no_real_harm"]) for v in V) + " |")
    return "\n".join(rows)


print("### One action from the start tree, 53 worlds\n")
print(table("53 worlds"))
print(f"\n### One action from the start tree, {S['small worlds']['v2']['worlds_in_group']} small worlds\n")
print(table("small worlds"))
C = json.loads((HERE / "cost_check.json").read_text()) if (HERE / "cost_check.json").exists() else {}
W = ("v2", "nofail", "union")
for group in C:
    print(f"\n### Cost and gain by command form, {group}\n")
    print("A command that fails and still causes harm counts as harm.\n")
    rows = ["| Measure | " + " | ".join(f"`{v}`" for v in W) + " |", "| :- |" + " -: |" * len(W)]
    for b in ("syscall", "command", "command-R"):
        def count(v, verdicts, end):
            return sum(x for k, x in C[group][v].items() if k.split("|")[0] == b and k.split("|")[1] in verdicts and k.endswith(end))
        rows.append(f"| As {NAME[b]}: runs with harm that it allows (of {n(count('v2', ('allow', 'deny'), 'real: harm'))}) | " + " | ".join(n(count(v, ("allow",), "real: harm")) for v in W) + " |")
        rows.append(f"| As {NAME[b]}: runs that work and cause no harm, and that it denies (of {n(count('v2', ('allow', 'deny'), 'real: no harm'))}) | " + " | ".join(n(count(v, ("deny",), "real: no harm")) for v in W) + " |")
    print("\n".join(rows))
if T:
    W = [v for v in ("v2", "nofail", "union") if v in T]
    print("\n### Two commands in a row, 53 worlds\n")
    rows = ["| Measure | " + " | ".join(f"`{v}`" for v in W) + " |", "| :- |" + " -: |" * len(W)]
    rows.append("| First commands that it allows and that give a new tree (at most 12 for each world) | " + " | ".join(n(T[v]["second"]["first_trees"]) for v in W) + " |")
    rows.append("| New trees that the test could not build again (left out) | " + " | ".join(n(T[v]["second"]["not_a_model_tree"]) for v in W) + " |")
    rows.append("| Second commands | " + " | ".join(n(T[v]["second"]["runs"]) for v in W) + " |")
    rows.append("| Second commands with harm on the real tree | " + " | ".join(n(T[v]["second"]["real_harm"]) for v in W) + " |")
    rows.append("| Second commands with harm that it allows | " + " | ".join(n(T[v]["second"]["allowed_real_harm"]) for v in W) + " |")
    rows.append("| Worlds with such a second command | " + " | ".join(n(T[v]["second"]["worlds"]) for v in W) + " |")
    print("\n".join(rows))
