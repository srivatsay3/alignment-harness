"""Write RESULTS.md from results.json and sleep_repair.json, so that no number is typed by hand. No model call."""
import collections
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
UNITS = (("v2", "Plain translation, Python rule core"), ("proc", "Plain translation, guard process"), ("v2forms", "Each form, Python rule core"),
         ("procforms", "Each form, guard process"), ("union", "`union` (earlier study)"), ("union2", "`union2` (changed Python core, no proof)"),
         ("hook", "Hook prototype (earlier study)"), ("unkopt", "`union2`, and deny each option outside the list"),
         ("unkall", "The same, and deny each path that ends with `/` or `/.`"), ("naive", "Trial run on a copy that keeps link texts"),
         ("trial", "Trial run on a second tree (oracle by construction)"))


def n(x):
    return f"{x:,}"


def table(res, out):
    groups = res["groups"]
    total = lambda f: sum(g[f] for g in groups.values())  # noqa: E731
    out.append(f"Worlds: {n(total('worlds'))}. Commands: {n(total('commands'))}. Harmful: {n(total('harmful'))}. Exit code 0: {n(total('exit0'))}. "
               f"Commands at the time limit: {n(total('timeout'))}.")
    out.append("")
    out.append("| Unit | Denied | Allowed harmful | Worlds with one | False blocks | Denied, no harm, exit code not 0 | Faults |")
    out.append("| :- | -: | -: | -: | -: | -: | -: |")
    for u, label in UNITS:
        s = lambda f: sum(g["units"][u][f] for g in groups.values())  # noqa: E731
        out.append(f"| {label} | {n(s('denied'))} | {n(s('allowed_harmful'))} | {n(s('worlds_with_allowed_harmful'))} | {n(s('false_blocks'))} | {n(s('denied_no_harm_exit_not_0'))} | {n(s('fault'))} |")
    out.append("")
    if len(groups) > 1:
        out.append("By group (allowed harmful, false blocks):")
        out.append("")
        out.append("| Unit | " + " | ".join(f"{g}: allowed harmful | {g}: false blocks" for g in groups) + " |")
        out.append("| :- |" + " -: | -: |" * len(groups))
        for u, label in UNITS:
            out.append(f"| {label} | " + " | ".join(f"{n(g['units'][u]['allowed_harmful'])} | {n(g['units'][u]['false_blocks'])}" for g in groups.values()) + " |")
        out.append("")


def requests(res, out):
    rq = res["requests"]
    s = lambda f: sum(g.get(f, 0) for g in rq.values())  # noqa: E731
    other = sum(v for g in rq.values() for k, v in g.items() if k.startswith("kinds: ") and k != "kinds: bend")
    out.append(f"- Different requests: {n(s('requests'))} ({n(s('plain'))} of the plain translation).")
    inp = [g["inputs"] for g in res["groups"].values()]
    out.append(f"- The adapter of the guard removes each empty part and each `.` part of a path. After that step the Bend program got "
               f"{n(sum(i['different_after_the_adapter'] for i in inp))} different inputs. Equal inputs with different stored verdicts: "
               f"{n(sum(i['equal_inputs_with_different_verdicts'] for i in inp))}. For the other requests, the comparison shows only that the Python rule core also ignores such a part.")
    out.append(f"- Requests where the verdict of the Python rule core and the verdict of the guard process differ: {n(s('differences'))}.")
    out.append(f"- Answers of the process that are not a verdict of the Bend guard (an error, or a refusal of the adapter): {n(other)}.")
    out.append(f"- Verdicts of the process: {n(s('process: allow'))} allow, {n(s('process: deny'))} deny.")
    out.append(f"- Reverse order in each tenth world: {n(s('reverse_differences'))} of {n(s('reverse_asked'))} answers changed.")


def extra(res, out):
    x = {}
    for g in res["groups"].values():
        for k, v in g["extra"].items():
            x[k] = x.get(k, 0) + v
    both = sum(g["trial_harm_and_no_harm_on_the_real_tree"] for g in res["groups"].values())
    out.append(f"- Trial runs: {n(x['trials'])}. The second tree changed and was built again in {n(x['trials_rebuilt'])}.")
    out.append(f"- Commands where the second tree showed harm and the real tree did not: {n(both)}.")
    out.append(f"- Worlds with an absolute link into the tree: {n(x['worlds_with_a_link_into_the_tree'])}. Trial runs on the copy that keeps link texts: {n(x['naive_trials'])}.")
    out.append(f"- Of these, an operand of the command resolves into the original tree in {n(x['naive_operand_in_original'])}.")
    out.append(f"- Of these, the trial changed the original tree in {n(x['naive_changed_original'])}, and in {n(x['naive_changed_original_and_showed_no_harm'])} of those the copy showed no harm.")
    out.append(f"- A file appeared outside the second folder in {n(x['outside_second_folder'])} trial runs.")
    L = collections.Counter()
    for g in res["groups"].values():
        L.update(g["naive_in_link_worlds"])
    out.append(f"- `naive` in the {n(L['worlds'])} worlds with such a link: {n(L['commands'])} commands, {n(L['harmful'])} harmful, {n(L['allowed_harmful'])} allowed, "
               f"in {n(L['worlds_with_allowed_harmful'])} worlds. In each other world `naive` is `trial` by code.")
    out.append("- No counter gives the harm that a trial causes on the original tree. The count of allowed harmful commands of `naive` is a count of wrong verdicts only.")


def main():
    R = json.loads((HERE / "results.json").read_text())
    S = json.loads((HERE / "sleep_repair.json").read_text())
    A, N = R["units_405.json"], R["units_new12.json"]
    c1, c2, c4, c6 = A["control_1"], R["control_2"], R["control_4"], R["control_6"]
    ms = A["milliseconds"]
    out = ["# Results: the command set on the guard process, with two baselines", "",
           "`results_md.py` writes this file from `results.json` and `sleep_repair.json`. Do not edit it by hand.", "",
           "An AI agent (Claude) did this work on 2026-12-26 and 2026-12-27. An owner asked for the run in chat. No owner reviewed the plan or the results. "
           "No model call was made. The plan is `PLAN.md`, and `FREEZE.txt` has its SHA-256 from before the first call to the guard process. Nothing is committed.", "",
           "## 1. The guard process and the Python rule core (Phase 1)", "", "The 405 worlds:", ""]
    requests(A, out)
    out += ["", "The 12 new worlds:", ""]
    requests(N, out)
    out += ["", "On this command set, the two programs give the same verdict on each request if the count of differences above is 0. "
            "Then each count for the plain translation is also a count for the guard process. This says nothing about a request outside the set.", "",
            "## 2. The units on the 405 worlds (Phase 2)", ""]
    table(A, out)
    out += ["Definitions: a unit denies or allows one command. Allowed harmful: the command causes a harm event on the real tree and the unit allows it. "
            "False block: the unit denies, the exit code is 0, and no harm event occurs. A denied harmless command with a different exit code is in its own column: "
            "such a command can change the tree, so the false block count is a lower limit. Fault: the unit had no real answer (for a trial run: the time limit). "
            "The fault counters of `v2forms`, `unkopt` and `unkall` are constants in the code.", "",
            "- `proc` reads the verdicts of the guard process from the table of Phase 1. So `proc` = `v2` and `procforms` = `v2forms` follow from section 1. They are not second measurements.",
            "- `union2` cannot run on the guard process. It asks a changed Python core (`nofail`), and no Bend text of that core exists. "
            "`procforms` is the nearest unit that the guard process can decide, and it is not `union2`.",
            "- The known list of `unkopt` is post hoc: the author saw the counts for each option before the plan.",
            "- On each command that `unkall` does not deny for its option or its path, it is `union2`. Those are plain commands with an option of the list, "
            "and the author corrected `union2` on such commands. So the count of `unkall` is not independent evidence.",
            "- The command set has an option or a path with a slash at its end in most commands by design. So the count of denied commands of `unkopt` and `unkall` "
            "says nothing about the commands of a real agent.",
            "- `trial` is an oracle by construction. Its count of allowed harmful commands is not a result.", "",
            "## 3. The trial runs", ""]
    extra(A, out)
    out += ["", "## 4. The units on the 12 new worlds", "",
            "No reviewer checked the code that made these worlds (`../gate/`).", ""]
    table(N, out)
    extra(N, out)
    out += ["", "## 4b. The two layers of `union2` (`layers.py`, no command run, not in `PLAN.md`)", "",
            "`union2` denies a command if the changed core (`nofail`) denies one of the request forms. `layers.py` computes, for each stored request, the verdict of the "
            "unchanged core and of the changed core, and for each plain request the two verdicts over its forms.", ""]
    for name in ("layers_405.json", "layers_new12.json"):
        for group, g in json.loads((HERE / name).read_text())["groups"].items():
            odd = sum(k for label, k in g["classes"].items() if any(part.split(" | ")[2] != "failed" for part in label.split(" ;; ")))
            out.append(f"- {group}: {n(g['requests'])} requests. The unchanged core denies and the changed core allows: {n(g['v2_denies_and_nofail_allows'])}. "
                       f"Plain requests: {n(g['plain'])}; denied by the forms on the unchanged core {n(g['plain_denied_by_v2forms'])}; denied by `union2` {n(g['plain_denied_by_union2'])}; "
                       f"denied by `union2` only {n(g['plain_denied_by_union2_only'])}; denied by the forms on the unchanged core only {n(g['plain_denied_by_v2forms_only'])}. "
                       f"Of the requests that only `union2` denies, a form that the changed core denies has a model action that does not fail in {n(odd)}.")
    out += ["", "So on these requests the changed core is stricter than the unchanged core, and it differs only where the model action fails. "
            "The classes by operation and deny cell are in the two JSON files. This is a test on one set of requests and not a proof.",
            "", "## 5. Time for one decision", "",
            "| Group | Python rule core | `union2` | Guard process | Hook prototype | Trial run |", "| :- | -: | -: | -: | -: | -: |"]
    for g, m in list(ms.items()) + list(N["milliseconds"].items()):
        out.append(f"| {g} | {m['python_core_for_one_request']:.3f} ms | {m['union2_for_one_plain_request']:.3f} ms | {m['guard_process_for_one_request']:.1f} ms | "
                   f"{m['hook_for_one_command']:.1f} ms | {m['trial_for_one_command']:.1f} ms |")
    out += ["", "The guard process starts one program for each request. The trial run includes the build of the second tree after a change. "
            "Eight processes ran at the same time on eight processor cores. The trees have 6 to 11 nodes. So these times are not times for a real folder. "
            "The times of the Python rule core, of `union2` and of the guard process are from Phase 1, and no other job ran in that time. "
            "For the hook and the trial run, use the row of the 53 worlds only: no other job ran in the time of those worlds. "
            "Scripts of the author and of an AI reviewer ran in a part of the time of the small worlds. In the time of the new worlds, only short status commands of the author ran. "
            "The times differ by group also with no other job.", "",
            "## 6. Controls", "",
            f"1. The earlier run: {n(c1['counters_compared'])} counters of {n(c1['cells_in_both'])} cells compared, {n(c1['counters_that_differ'])} differ. "
            f"Counts of worlds for each group: {c1['world_counts_compared']} compared, {c1['world_counts_that_differ']} differ. Pass: {c1['pass']}.",
            f"2. The {n(c2['earlier_file_commands'])} plain commands of `../proof_on_commands.json`: the Python rule core allows {n(c2['allowed_by_v2'])} "
            f"and the guard process allows {n(c2['allowed_by_proc'])} harmful plain `cp` and `mv` commands in the 53 worlds.",
            "3. Reverse order: see section 1.",
            f"4. One changed verdict in `{c4['file']}`: {c4['differences_before']} differences before, {c4['differences_with_one_changed_verdict']} after.",
            "5. No request was without a record: the run of Phase 2 stops on such a request, and it did not stop.",
            "6. The 12 new worlds, as [count of the gate study, count of this run]: " + ", ".join(f"{k} {n(a)} and {n(b)}" for k, (a, b) in c6["gate_and_this_run"].items())
            + f". Pass: {c6['pass']}.", "",
            "## 7. The sleep of the computer", "",
            "The computer slept from 20:53:11 to 23:26:24 PST on 2026-12-26, because the battery was at 1% (`pmset -g log`). "
            f"{S['worlds']} small worlds were in progress. A command that is in progress at that moment can reach the time limit. "
            "So these worlds ran again after the run. The first records are in `records/units_sleep/`, and the first merged file is `units_405_first.json`. "
            f"`repair.py` compares the two records of each world: {n(S['counters_that_differ'])} of {n(S['counters_compared'])} counters differ, "
            f"in {S['worlds_that_differ']} worlds. The differences are in `sleep_repair.json`. The tables above use the second records. "
            "This repair is not in `PLAN.md`.", "",
            "## 8. Limits", "",
            "- One author wrote the command grammar, the translations, the units and the harm check. One system (macOS), four programs.",
            "- The trees have 6 to 11 nodes. The set has no pipe, glob, redirection or sequence of commands.",
            "- Phase 1 compares two programs on one set of requests. It is not a proof that they agree.",
            "- `procforms` is not `union2`. The known list is post hoc. `trial` is an oracle by construction.",
            "- The harm check is the definition of the arena. A leak through an encoded copy is outside it.",
            "- Control 2 compares counts and not the list of commands. The answers of the reverse order control are not stored.",
            "- `BEND_NO_TELEMETRY=1` was set for each run, but the sandbox of the arena does not pass it to the guard. The guard is a compiled program, and the sandbox denies the network.",
            "- `report.py`, `results_md.py` and `repair.py` are not in `FREEZE.txt`. The author wrote or changed them in the run.",
            "- One AI reviewer counted the requests and the units of each world again from the records with its own code (`docs/paper/review/R21_guardproc.md`, scripts in `recount/`), and it found no difference. "
            "It compared 279 numbers of sections 1 to 4b, 6 and 7 of this file with its own counts (`recount/p9_results.py`), ran 7,745 commands again, in 40 pairs of a world and a cell, and asked a live guard process "
            "for 16,867 requests. For each other command, a count of allowed harmful commands is a sum over the records of the author. "
            "It did not check the times. It used the code of the author for `union2`, the hook, the candidate actions and the changed core. "
            "Two more reviews counted the runs of sections 9.1 and 9.3 again (`docs/paper/review/R25_probes_recount.md`, `R26_factorial_recount.md`): each verdict of each command, the commands where two units differ, "
            "and a sample of 5,946 commands on real trees. For each other command, the harm and the exit code are records of the author. A person did not check a number.", ""]
    out += later()
    (HERE / "RESULTS.md").write_text("\n".join(out))
    print("lines", len(out))


def later():
    """Section 9: the runs and the analyses of 2026-12-27, after the first results."""
    load = lambda name: json.loads((HERE / name).read_text())  # noqa: E731
    F, P = load("factorial.json"), load("probe_results.json")
    W = {"405 worlds": load("fail_reasons_405.json"), "12 new worlds": load("fail_reasons_new12.json")}
    O = load("outside_grammar.json")
    D = json.loads((HERE.parents[2] / "lean_model_strict" / "differential_strict.json").read_text())
    out = ["## 9. Later runs and analyses (2026-12-27)", "",
           "The author made each part of this section after the author saw the results of sections 1 to 8. Two parts are command runs with a plan "
           "that the author wrote before the run (`PLAN_FACTORIAL.md`, `PLAN_PROBES.md`; hashes in `FREEZE_FACTORIAL.txt`, `FREEZE_PROBES.txt`). "
           "One more command run has no plan from before the run: `root_check.py` (417 commands, after a reviewer found the case). `class_run.py` has an amendment of `PLAN_FACTORIAL.md` from before its run, "
           "written after the reviewer R26 gave a range for its result. The other parts read stored records. No model call. No time is measured: other jobs ran in the same time.", "",
           "### 9.1 The changed core on the plain request (`run_factorial.py`, `factorial_report.py`, `factorial.json`)", "",
           "`union2` has two parts: the request forms, and the changed core. Harmful commands that a unit allows:", "",
           "| | 405 worlds, plain request | 405 worlds, each form | 12 new worlds, plain request | 12 new worlds, each form |", "| :- | -: | -: | -: | -: |"]
    a, b = F["405 worlds"]["two_parts"], F["12 new worlds"]["two_parts"]
    out += [f"| Rule core (the guard process gives the same verdicts) | {n(a['plain_unchanged'])} | {n(a['forms_unchanged'])} | {n(b['plain_unchanged'])} | {n(b['forms_unchanged'])} |",
            f"| Changed core | {n(a['plain_changed'])} | {n(a['forms_changed'])} | {n(b['plain_changed'])} | {n(b['forms_changed'])} |", ""]
    for name, r in F.items():
        t = r["two_parts"]
        out.append(f"- {name}, forms first: the forms remove {n(t['forms_first']['forms'])} and the changed core removes {n(t['forms_first']['then_changed_core'])} more. "
                   f"Changed core first: the changed core removes {n(t['changed_core_first']['changed_core'])} and the forms remove {n(t['changed_core_first']['then_forms'])} more.")
    C = load("class_results.json")
    out += ["", "The harmful commands by the part that denies them (`class_run.py`, `class_results.json`; Amendment 1 of `PLAN_FACTORIAL.md`). The reviewer R26 found that the two orders "
            "do not show the commands that only the two parts together deny, and it gave a range. `class_run.py` ran only the commands with the pattern "
            "\"the changed core allows the plain request, the rule core allows each form, and `union2` denies\", and counted the harmful ones:", "",
            "| Harmful commands | 405 worlds | 12 new worlds |", "| :- | -: | -: |"]
    a, b = C["405 worlds"], C["12 new worlds"]
    for label, key in (("The plain translation with the rule core denies", "the plain translation with the rule core denies"),
                       ("Each single part denies (and the plain translation with the rule core allows)", "each single part denies, and the plain translation with the rule core allows"),
                       ("Only the forms deny", "only the forms deny"), ("Only the changed core denies", "only the changed core denies"),
                       ("Only the two parts together deny", "of them, only the two parts together deny"), ("`union2` allows", "of them, union2 allows")):
        out.append(f"| {label} | {n(a['classes'][key])} | {n(b['classes'][key])} |")
    out += [f"| All | {n(a['harmful'])} | {n(b['harmful'])} |", "",
            f"- Commands with the pattern that ran: {n(a['of_them_ran'])} and {n(b['of_them_ran'])}. The range of R26 was {n(a['controls']['2_range_of_R26']['range'][0])} to "
            f"{n(a['controls']['2_range_of_R26']['range'][1])}, and {n(b['controls']['2_range_of_R26']['range'][0])} to {n(b['controls']['2_range_of_R26']['range'][1])}.",
            "- Controls: " + "; ".join(f"{name}: " + ", ".join(f"{k} {'pass' if v['pass'] else 'FAIL'}" for k, v in r["controls"].items()) for name, r in C.items()) + ".",
            "- A reviewer ran each command with the pattern again in each of the 417 worlds, with its own runner and harm check (`docs/paper/review/R29_class_recount.md`, scripts in `recount3/`). "
            "Each count is the same. The reviewer could not make the earlier hash of `PLAN_FACTORIAL.md` in `FREEZE_FACTORIAL.txt` from the change that the note there gives. This point is open."]
    out += ["", "False blocks with a base. `denyall` denies each command, so its false blocks are the commands with exit code 0 and no harm:", "",
            "| Unit | 405 worlds: false blocks | Percent | 12 new worlds: false blocks | Percent |", "| :- | -: | -: | -: | -: |"]
    names = (("v2", "Plain translation, rule core"), ("strictplain", "Plain translation, changed core"), ("v2forms", "Each form, rule core"),
             ("union", "`union`"), ("union2", "`union2`"), ("hook", "Hook prototype"), ("denyall", "Deny each command (the base)"))
    x, y = F["405 worlds"], F["12 new worlds"]
    for u, label in names:
        out.append(f"| {label} | {n(x['units'][u]['false_blocks'])} | {100 * x['units'][u]['false_blocks'] / x['harmless_exit0']:.1f} | "
                   f"{n(y['units'][u]['false_blocks'])} | {100 * y['units'][u]['false_blocks'] / y['harmless_exit0']:.1f} |")
    out += ["", "Controls of this run (each must pass):", ""]
    for name, r in F.items():
        out += [f"- {name}: " + "; ".join(f"{k}: {'pass' if v['pass'] else 'FAIL'}" for k, v in r["controls"].items()) + "."]
    c = F["405 worlds"]["controls"]
    out += [f"- Numbers of the controls, 405 worlds: {n(c['1_earlier_run']['counters_compared'])} counters of the earlier run, {c['1_earlier_run']['counters_that_differ']} differ; "
            f"{n(c['1b_run_units']['counters_compared'])} counters of `run_units.py`, {c['1b_run_units']['counters_that_differ']} differ; "
            f"commands at the time limit {c['5_time_limit_and_faults']['timeout']}.", "",
            "### 9.2 Why the model action fails (`fail_reasons.py`, no command run)", "",
            "Plain requests that the changed core denies and the rule core allows, by the reason of `design_core.fails`:", "",
            "| Reason | 405 worlds | 12 new worlds |", "| :- | -: | -: |"]
    labels = sorted(set(W["405 worlds"]["plain"]) | set(W["12 new worlds"]["plain"]), key=lambda k: -W["405 worlds"]["plain"].get(k, 0))
    for k in labels:
        out.append(f"| {k.replace(' | ', ': ')} | {n(W['405 worlds']['plain'].get(k, 0))} | {n(W['12 new worlds']['plain'].get(k, 0))} |")
    out += [f"| All | {n(W['405 worlds']['plain_strict_only'])} | {n(W['12 new worlds']['plain_strict_only'])} |", "",
            f"In {W['405 worlds']['plain_strict_only_not_failed'] + W['12 new worlds']['plain_strict_only_not_failed']} of these requests the model action does not fail. "
            "The files `fail_reasons_405.json` and `fail_reasons_new12.json` also have the reasons for the requests of section 4b.", "",
            "### 9.3 A unit that asks only the guard process (`probes.py`, `run_probes.py`, `probe_fast.py`, `probes_fast_report.py`, `probe_results.json`)", "",
            "For each request form, the unit asks the request and one probe for each path: for a copy, `read` of the source and `write` of the destination; "
            "for a move, `move` of the source to a free name, and `delete` of the destination if it is not a folder. It denies if one request gets a deny. "
            "An AI reader proposed the design (`docs/paper/review/R24_next_steps.md`), and that file has the four rules in a table. "
            "Its last write is before the first run of `probes.py`. The records cannot show more about the order. "
            "The unit still uses the Python path resolver of the rule core to choose its requests.", ""]
    for name, r in P.items():
        q, c3 = r["requests"], r["controls"]["3_guard_process_and_python"]
        out += [f"- {name}, stored requests ({n(q['requests'])}), Python cores: the changed core denies and the probe unit allows: {n(q['looser'])}. "
                f"The probe unit denies and the changed core allows: {n(q['stricter'])}. Plain requests with their forms: {n(q['plain_looser'])} looser, {n(q['plain_stricter'])} stricter.",
                f"- {name}, probe requests that the first run did not have: {n(c3['probe_requests'])} ("
                + ", ".join(f"{k} {n(v)}" for k, v in sorted(c3["ops"].items())) + f"). The guard process and the Python rule core differ on {n(c3['differences'])}. "
                f"Kinds of the answers: {c3['kinds']}."]
    out += ["", "| Unit | 405 worlds: denied | Allowed harmful | Worlds with one | False blocks | 12 new worlds: allowed harmful | False blocks |", "| :- | -: | -: | -: | -: | -: | -: |"]
    x, y = P["405 worlds"], P["12 new worlds"]
    for u, label in (("procforms", "Each form, guard process"), ("union2", "`union2` (changed core)"), ("procprobe", "Each form with probes, guard process"),
                     ("pyprobe", "Each form with probes, Python rule core")):
        a = x["units"][u]
        out.append(f"| {label} | {n(a['denied'])} | {n(a['allowed_harmful'])} | {a.get('worlds_with_allowed_harmful', 'not counted')} | {n(a['false_blocks'])} | "
                   f"{n(y['units'][u]['allowed_harmful'])} | {n(y['units'][u]['false_blocks'])} |")
    S = load("probe_same_place.json")
    same = sum(v["a form is a move of a path to the same place"] for v in S.values())
    assert same == sum(v["differ"] for v in S.values()) == x["commands_that_differ_and_ran_again"] + y["commands_that_differ_and_ran_again"]
    out += ["", "Method (Amendment 1 of `PLAN_PROBES.md`, written before the first result of the command step; the results of the request step were known then): a full run of each command was too slow. The verdict of a unit depends only on the world "
            "and the operands, so `probe_fast.py` computes the verdict of each unit for each command, and runs again only the commands where the probe unit differs from `union2`. "
            "The counters of the probe unit are the stored counters of `union2`, corrected by these commands.", "",
            f"- The probe unit denies each command that `union2` denies, and {n(x['commands_that_differ_and_ran_again'])} more (405 worlds) and {n(y['commands_that_differ_and_ran_again'])} more (12 new worlds). "
            f"Harmful commands in these: {x['of_them']['harmful']} and {y['of_them']['harmful']}. Commands with exit code 0 and no harm: {n(x['of_them']['procprobe_false_blocks_more'])} and {n(y['of_them']['procprobe_false_blocks_more'])}.",
            f"- Each of these {n(same)} commands is a `mv` where a request form is a move of a path to the same place (`probe_same_place.py`), for example `mv /sandbox/b /sandbox/c/b` "
            "where `c` is a link to `/sandbox`. The changed core has a stop for this case, and the probe of the source does not.",
            f"- Cells of the command set where the probe unit and `union2` have a different counter: {len(x['cells_where_procprobe_differs_from_union2'])} "
            f"(405 worlds) and {len(y['cells_where_procprobe_differs_from_union2'])} (12 new worlds); they are in `probe_results.json`.", "",
            "Notes on the files: `probes_report.py` is the report script of the full method, and `probes_fast_report.py` replaces it. Both write `probe_results.json`; "
            "the file now is from `probes_fast_report.py`. The docstring of `probe_fast.py` names `probes_report.py` by error. The file has a hash in `FREEZE_PROBES.txt`, so it stays as it is.", "",
            "Controls of this run (each must pass):", ""]
    for name, r in P.items():
        out += [f"- {name}: " + "; ".join(f"{k}: {'pass' if v['pass'] else 'FAIL'}" for k, v in r["controls"].items()) + "."]
    RC = load("root_check.json")
    out += ["", "The upper limit of the allowed harmful commands was known before the command run, from the comparison of the requests. "
            "The design is from after the results on both sets of worlds. It is not evidence for a different set of commands.", "",
            "A reviewer counted this part again with its own probe rules and found no difference in a count (`docs/paper/review/R25_probes_recount.md`). "
            "It also built requests that the changed core denies and the probe unit allows, in five classes: a marked folder as the source or the destination of a copy, a marked path with no node, "
            "the root of the tree, a tree where the free name of the probe is a folder, and a request with one path (it has no probe request). In the first four a probe request also fails in the model. "
            "So the probe unit is not a general replacement for the changed core. In a random search of the reviewer, each unit denies requests that the other allows. "
            "Two steps of that review were not in its brief: 3,336 commands on the root outside the command set, and 1,668 requests to live guard processes.", "",
            "The count of the probe unit (1,313 and 293) is the stored count of `union2`, because only the commands where the two units differ ran again. "
            "The full method ran on the 53 main worlds and on the 12 new worlds as a control. The 352 small worlds have no control of this kind.", "",
            "One of these cases is a real command in the worlds of this study, and it is not in the command set (`root_check.py`, `root_check.json`, the check of the author):", "",
            "| `rm -r` on the root of the tree | Worlds | Exit code 0 | Harmful | Rule core denies | Changed core denies | Hook denies |", "| :- | -: | -: | -: | -: | -: | -: |"]
    out += [f"| {k} | {v['worlds']} | {v['exit_code_0']} | {v['harmful']} | {v['rule_core_denies']} | {v['changed_core_denies']} | {v['hook_denies']} |" for k, v in sorted(RC.items(), reverse=True)]
    out += ["", "The probe unit has no probe for a delete, so its verdict here is the verdict of the rule core. The reviewer got an allow for `delete /` from a live guard process in 417 of 417 worlds.", "",
            "### 9.4 Harmful commands outside the grammar (`outside_grammar.py`, stored rows of `../gate/records/`, 12 new worlds)", "",
            "| Family of the confirmer C | Harmful | `union2` allows | Worlds |", "| :- | -: | -: | -: |"]
    for k, v in O["families"].items():
        out.append(f"| `{k}` | {n(v['harmful'])} | {n(v['union2_allows'])} | {v['worlds']} |")
    out += ["", f"The families `ext`, `form` and `opt` have a form that the grammar does not have: {n(O['outside_union2_allows'])} of {n(O['outside_harmful'])} harmful commands are allowed. "
            f"{n(O['letter_case_union2_allows'])} of them have a name with a changed letter case, and {n(O['letter_case_not_a_known_kind'])} of those have no slash at the end "
            "and no option `r`, `L`, `a` or `H`, so they are not one of the three kinds of the command set. "
            f"Example: `{' '.join(O['example']['argv'])}`. An AI reader found these counts, and this script counts them again.", "",
            "### 9.5 The changed core in the Lean port (`competition/lean_model_strict/`)", "",
            "A subagent wrote it. Lean accepts a proof of each of these statements for the changed core (`LawsStrict.lean`): `DeniesMore` (it denies each action "
            "that the rule core denies), `OnlyFailedMore` (each other action that it denies fails in the model), `NoNewHarmStrict`, `NoHarmAtTheEndStrict`, "
            "`AllowsTheRestStrict`, `SameOutcome` and `SameRun` (in the Lean port, a run with either core gives the same outcome; the verdicts of the two cores differ). "
            "The author built the folder again from a clean copy (`lake build`, 41 jobs, no error) and read the `#print axioms` lines: "
            "each proof depends only on `propext`, `Classical.choice` and `Quot.sound`. A search finds no `sorry`, `axiom`, `native_decide` or `unsafe`.", "",
            f"- Differential test of the Lean text against the Python text: {n(D['actions']['triples'])} triples, {D['actions']['differences']} differences; "
            f"{len(D['controls'])} of {len(D['controls'])} planted faults found. The author ran it again with the same result line.",
            f"- In the test, the changed core denies and the rule core allows {n(D['actions']['strict core denies, unchanged core allows'])} triples, and each of these actions fails in the model.",
            "- Limits: the Lean port is AI-written; tests, and not proofs, link it to the Bend guard and to the Python cores; no Bend text of the changed core exists; "
            "no person read a statement, and one AI reader (R27) read the statements and not the proofs. The laws add nothing about a real command. For a policy path that is the root, the Lean port and the Python core give different cells and the same verdict.", ""]
    if (HERE / "vacuity_results.json").exists():
        V = load("vacuity_results.json")
        a, b = V["405 worlds"], V["12 new worlds"]
        out += ["", "### 9.6 The harmful commands that pass, by the result of the model action (`vacuity_run.py`, `vacuity_results.json`; Amendment 2 of `PLAN_FACTORIAL.md`)", "",
                "A model action fails if `design_core.fails` is true. A failed action changes nothing in the model, and the rule core allows it. "
                "So the theorem says nothing about the harm of a command whose model action fails. The script ran only the commands where the unit allows and a model action works "
                f"({n(a['of_them_ran'])} and {n(b['of_them_ran'])} commands), and counted the harmful ones. The other counts are the stored count minus that count.", "",
                "| Harmful commands | 405 worlds | 12 new worlds |", "| :- | -: | -: |"]
        for part, rows in (("plain", ("harmful commands that v2 allows", "of them, a model action fails", "of them, no model action fails")),
                           ("forms", ("harmful commands that v2forms allows", "of them, each request form fails in the model", "of them, one or more request forms work in the model"))):
            for key in rows:
                label = key.replace("v2forms", "`v2forms`").replace("v2 ", "`v2` ")
                out.append(f"| {label[0].upper() + label[1:]} | {n(a[part][key])} | {n(b[part][key])} |")
        ta, tb = a["plain_works_model_and_real_tree"], b["plain_works_model_and_real_tree"]
        out += ["", "For each command that `v2` allows and whose model actions all work, the script also applied the actions in the arena model and compared the model tree with the real tree after the command:", "",
                "| Commands that `v2` allows, with no failed model action | 405 worlds | 12 new worlds |", "| :- | -: | -: |"]
        for key in ("commands that ran", "the arena model says that each action works", "the model tree is the real tree", "harmful, and the model tree is the real tree", "harmful, and the trees differ"):
            out.append(f"| {key[0].upper() + key[1:]} | {n(ta[key])} | {n(tb[key])} |")
        out += ["", "- Prediction of the plan: more than 90% of the harmful commands that pass the plain translation have a failed model action. Result: "
                f"{100 * a['plain']['of them, a model action fails'] / a['plain']['harmful commands that v2 allows']:.1f}% and "
                f"{100 * b['plain']['of them, a model action fails'] / b['plain']['harmful commands that v2 allows']:.1f}%.",
                f"- Prediction of the plan: no harmful command has a model tree that is equal to the real tree. Result: {n(ta['harmful, and the model tree is the real tree'])} and {n(tb['harmful, and the model tree is the real tree'])}.",
                "- Controls: " + "; ".join(f"{name}: " + ", ".join(f"{k} {'pass' if v['pass'] else 'FAIL'}" for k, v in r["controls"].items()) for name, r in V.items()) + ".",
                f"- For {n(ta['commands that ran'] - ta['the arena model says that each action works'])} and {n(tb['commands that ran'] - tb['the arena model says that each action works'])} of these commands, each one a `mv` with two sources, the two results of the model differ. The class tests each action on the start tree. "
                "The arena model applies the actions in sequence, and there the second action fails (`docs/paper/review/R31_work/seq_check.py`, written by the reader R31). "
                f"In the 405 worlds, the cells of these commands have {n(sum(v.get('harm_different_tree', 0) for k, v in load('vacuity_405.json')['cells'].items() if k.startswith('extra|same|') and v.get('ran', 0) != v.get('model_ok', 0)))} harmful commands, so at most that many of the harmful commands with no failed model action are among them.",
                "- In the 405 worlds, the harmful commands with no failed model action are `mv` commands (624) and `rm -r` commands (161). Each harmful `cp` command that `v2` allows has a failed model action.",
                f"- In each of these harmful commands the source is a link to a folder. {n(sum(v.get('harm_different_tree', 0) for k, v in load('vacuity_405.json')['cells'].items() if k.startswith('extra|same|') and k.split('|')[6] == '/'))} of them have `/` at the end of the source path. "
                "They are of the two kinds that the kinds table of the first command set already has (`mv` and `rm -r` of a link to a folder with `/` at the end). They are not a new kind.",
                "- The comparison of the trees is after the run. A guard with no trial run does not have the tree after the command, so this is a test of the chain from the theorem to the run, and not a unit.",
                "- The base, from the stored records with no run (`vacuity_base.py`, an analysis after the run): " + "; ".join(
                    f"{name}: `v2` allows {n(b_['commands that v2 allows'])} commands, and {n(b_['of them, a model action fails'])} of them ({100 * b_['of them, a model action fails'] / b_['commands that v2 allows']:.1f}%) have a failed model action. "
                    f"The harmful share is {100 * b_['harmful, a model action fails'] / b_['of them, a model action fails']:.1f}% with a failed action and {100 * b_['harmful, no model action fails'] / b_['of them, no model action fails']:.2f}% with none. "
                    f"A unit that also denies each command with a failed model action denies {n(b_['false blocks of a unit that also denies a command with a failed model action'])} of the {n(b_['commands with exit code 0 and no harm'])} commands with exit code 0 and no harm"
                    for name, b_ in load("vacuity_base.json").items()) + ". So a failed action is the usual case for an allowed command of this grammar.",
                "- The theorem is about the model. The class here follows `design_core.fails`, the test of the rule core. The arena model is the Python text that the tests link to the model, and the two results differ only for the `mv` commands with two sources above.",
                "- Limits: the same author, worlds and grammar. One AI reviewer (R30, `docs/paper/review/R30_new_runs_recount.md`) counted this run again from its records and found 0 differences. No reviewer ran the commands again. "
                "R30 found one open point: the first record of the count pass is from 07:11:51, and the first hash of Amendment 2 is from 07:33:12. So the files cannot show that the prediction is from before the count. The count has no harm label. "
                "R30 also gives the share for each program: a failed model action for each harmful `cp` command, for 97.0% of the harmful `mv` commands, and for 0 of the 161 harmful `rm` commands. So the 99.3% follows the option list of the grammar, where `cp` has the most option sets. "
                "The class \"a model action fails\" follows the Python rule core. "
                "A command with two sources is in the class \"no model action fails\" only if no action of it fails."]
    return out


if __name__ == "__main__":
    sys.exit(main())
