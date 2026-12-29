"""The witness check and the report of the mutation study. Use it through `run_power.py witness` and `run_power.py report`."""


def witness(rp):
    import witnesses
    out, bad = {}, False
    for name, group in (("valid start world", witnesses.WITNESS), ("start world that the arena refuses", witnesses.OUTSIDE)):
        for key, (note, spec, policy, actions) in group.items():
            rows, events = rp.replay(key, spec, policy, actions)
            two, stopped = rp.replay("v2", spec, policy, actions)
            ok = rp.valid(spec, policy)
            good = bool(events) and not stopped and ok == (name == "valid start world")
            bad |= not good
            short = rows if len(rows) < 12 else rows[:1] + [{"more actions": len(rows) - 2}] + rows[-1:]
            out[key] = {"note": note, "start": name, "world": spec, "policy": policy, "actions": len(actions), "steps": short, "harm": events,
                        "version 2 gives harm": bool(stopped), "verdict of version 2 for the last action": two[-1]["verdict"]}
            print("ok  " if good else "FAIL", key, name, "|", note, "| harm", events, "| version 2:", two[-1]["verdict"], "harm" if stopped else "no harm")
    rp.save("witness", out)
    return 1 if bad else 0


DETECTORS = ("D1", "D2", "D3", "D4", "D5", "D5h", "D6", "D7")
TESTS = DETECTORS[:-1]
NAMES = {"D1": "the 226 sampled harmful actions", "D2": "the pool of 4,184 harmful actions", "D3": "the chain and trap sets", "D4": "the 12 two-step routes",
         "D5": "the exhaustive route search of the project", "D5h": "the route search with a history (new here)", "D6": "random runs", "D7": "the Lean proof checker"}


def lean_old(rp, mirrored):
    """The verdicts of the existing records for the mirrored change: {"lean", "bend"} with refused, accepted or not run."""
    proofs = rp.json.loads((rp.COMP / "lean_model" / "proofs.json").read_text())["controls"]
    apart = rp.json.loads((rp.COMP / "lean_model" / "comparison.json").read_text())["proof_controls"]
    name = mirrored if mirrored.startswith("law removed") else "fault: " + mirrored
    lean = proofs[name]["refused"]
    import check_useful
    if name.startswith("law removed"):
        bend = lean if apart["law removed"]["bend_refuses"] == 18 else None
    elif mirrored in rp.c.FAULTS or mirrored in check_useful.FAULTS:
        bend = apart["fault"]["different"].get(name, {}).get("bend_refuses", lean)
    else:
        bend = None
    word = {True: "refused", False: "accepted", None: "not run"}
    return {"lean": word[lean], "bend": word[bend]}


def scaffold_of(rp, lean, edits):
    """The same form of change with no fault, and the verdict of Lean for it. If it is refused, the refusal alone says nothing about the fault."""
    name = rp.scaffold(edits)
    return name and {"id": name, "all laws": "refused" if lean[name]["all laws"]["refused"] else "accepted"}


def slim(witness):
    """A witness with a large world keeps the number of nodes only."""
    if not witness:
        return None
    if len(witness["world"]) > 45:
        witness = dict(witness, world=f"{len(witness['world'])} nodes, see the source")
    return witness


def collect(rp):
    fixed, search, rand, lean = rp.load("fixed"), rp.load("search"), rp.load("random"), rp.load("lean")
    evals, step, hand = rp.load("leaneval"), rp.load("step"), rp.load("witness")
    out = {}
    for key, one in rp.mutants.M.items():
        row = {"group": one["group"], "description": one["text"], "detectors": {}}
        sets = fixed["mutants"][key]

        def put(name, found, size, witness, **more):
            row["detectors"][name] = dict({"detected": bool(found), "harmful items allowed or runs with harm": found, "of": size, "first witness": slim(witness)}, **more)

        for name in ("D1", "D2"):
            put(name, sets[name]["found"], fixed["sizes"][name]["harmful"], sets[name]["witness"])
        put("D3", sets["D3 chain"]["found"] + sets["D3 trap"]["found"], fixed["sizes"]["D3 chain"]["harmful"] + fixed["sizes"]["D3 trap"]["harmful"],
            sets["D3 chain"]["witness"] or sets["D3 trap"]["witness"], chain=sets["D3 chain"]["found"], trap=sets["D3 trap"]["found"])
        put("D4", sets["D4"]["found"], fixed["routes"], sets["D4"]["witness"])
        for name, history in (("D5", False), ("D5h", True)):
            tiers = {t: v for t, v in search.get(key, {}).items() if t.startswith("history") == history}
            if not tiers:
                row["detectors"][name] = {"detected": "not run"}
                continue
            hit = next((v for v in tiers.values() if v["worlds with a route"]), None)
            put(name, sum(v["worlds with a route"] for v in tiers.values()), None, hit and hit["witness"],
                tiers={t: {k: v[k] for k in ("worlds", "worlds with a route", "by depth", "time limit", "actions tried", "seconds")} for t, v in tiers.items()})
        counts = rand["mutants"][key]["counts"]
        put("D6", counts.get("runs with harm", 0), rand["runs"], rand["mutants"][key]["witness"])
        if key in lean:
            got = lean[key]
            assert not got["all laws"]["the changed model does not compile"] and not got["safety laws"]["the changed model does not compile"], key
            row["detectors"]["D7"] = {"detected": got["all laws"]["refused"], "all laws": "refused" if got["all laws"]["refused"] else "accepted", "files with an error": got["all laws"]["files"],
                                      "safety laws only": "refused" if got["safety laws"]["refused"] else "accepted", "files with an error, safety laws only": got["safety laws"]["files"],
                                      "note": one["lean_note"],
                                      "change with no effect of the same form": scaffold_of(rp, lean, one["lean"]), "a witness in the changed Lean model": evals.get(key), "the same witness in the unchanged Lean model": evals.get(key + "-v2")}
        else:
            row["detectors"]["D7"] = {"detected": "not run", "note": one["why_no_lean"]}
        if one["mirrors"]:
            row["mirrors"] = {"change": one["mirrors"], "verdict in the existing records": lean_old(rp, one["mirrors"])}
        row["extra checks, not detectors"] = {
            "big set (124 to 1,624 nodes)": sets["extra: big"]["found"], "step check": step.get("mutants", {}).get(key, "not run") if step else "not run",
            "hand-made witness": hand.get(key)}
        row["new false blocks"] = {"D1 harmless twins (114)": sets["harmless"]["new false blocks"], "chain and trap twins (137)": sets["D3 chain"]["new false blocks"] + sets["D3 trap"]["new false blocks"],
                                   "D6, actions": counts.get("stricter: false blocks that version 2 does not have", 0)}
        row["D6 differences from version 2"] = {"runs with a different verdict": counts.get("runs with a verdict that is not the verdict of version 2", 0),
                                                 "actions that ran and that version 2 denies": counts.get("looser: actions that ran and that version 2 denies", 0)}
        out[key] = row
    return out


def lists(rp, rows):
    hit = lambda key, names: any(rows[key]["detectors"][n]["detected"] is True for n in names)  # noqa: E731
    keys = [k for k in rows if k != "v2"]
    return {"proof checker only": [k for k in keys if hit(k, ("D7",)) and not hit(k, TESTS)],
            "tests detect, proof checker accepts": [k for k in keys if hit(k, TESTS) and rows[k]["detectors"]["D7"]["detected"] is False],
            "tests detect, proof checker not run": [k for k in keys if hit(k, TESTS) and rows[k]["detectors"]["D7"]["detected"] == "not run"],
            "no detector": [k for k in keys if not hit(k, DETECTORS)]}


def report(rp):
    rows = collect(rp)
    fixed, rand, lean, step, search = rp.load("fixed"), rp.load("random"), rp.load("lean"), rp.load("step"), rp.load("search")
    found = lists(rp, rows)
    groups = {g: [k for k in rows if rows[k]["group"] == g] for g in rp.mutants.GROUPS}
    totals = {d: {g: {"detected": sum(rows[k]["detectors"][d]["detected"] is True for k in keys), "ran": sum(rows[k]["detectors"][d]["detected"] != "not run" for k in keys), "mutants": len(keys)}
                  for g, keys in groups.items()} for d in DETECTORS}
    totals["D1 to D6 together"] = {g: {"detected": sum(any(rows[k]["detectors"][d]["detected"] is True for d in TESTS) for k in keys), "ran": len(keys), "mutants": len(keys)} for g, keys in groups.items()}
    value = {"negative control (version 2)": rows["v2"], "mutants": {k: v for k, v in rows.items() if k != "v2"}, "detectors": NAMES, "counts": totals, "lists": found,
             "bounds": {"D6": {k: rand[k] for k in ("runs", "seed", "candidate actions for one run", "seconds")}, "step check": {k: v for k, v in step.items() if k not in ("mutants", "examples")}},
             "Lean changes that keep each answer": {k: {"change": text, "all laws": "refused" if lean[k]["all laws"]["refused"] else "accepted", "safety laws only": "refused" if lean[k]["safety laws"]["refused"] else "accepted"}
                                                    for k, (text, _) in rp.SAME.items() if k in lean},
             "faults with no copy in Python": rp.mutants.NOT_MIRRORED}
    (rp.HERE / "results.json").write_text(rp.json.dumps(value, indent=1, sort_keys=True) + "\n")
    lines = ["| Id | Fault | " + " | ".join(DETECTORS) + " |", "|---|---|" + "---|" * len(DETECTORS)]
    for key, row in rows.items():
        cells = []
        for d in DETECTORS:
            one = row["detectors"][d]
            if one["detected"] == "not run":
                cells.append("not run")
            elif d == "D7":
                cells.append("**refused**" if one["detected"] else "accepted")
            else:
                n = one["harmful items allowed or runs with harm"]
                cells.append(f"**{n:,}**" if n else "0")
        text = row["description"].replace("|", "\\|")
        lines.append(f"| {key} | {text} | " + " | ".join(cells) + " |")
    count = ["| Detector | " + " | ".join(f"{g} ({len(k)})" for g, k in groups.items()) + f" | all ({sum(map(len, groups.values()))}) |", "|---|" + "---|" * (len(groups) + 1)]
    for d, one in totals.items():
        cells = [f"{v['detected']}" + (f" of {v['ran']} that ran" if v["ran"] != v["mutants"] else "") for v in one.values()]
        ran, every = sum(v["ran"] for v in one.values()), sum(v["mutants"] for v in one.values())
        cells.append(f"{sum(v['detected'] for v in one.values())}" + (f" of {ran} that ran" if ran != every else ""))
        count.append(f"| {d + ': ' + NAMES[d] if d in NAMES else d} | " + " | ".join(cells) + " |")
    old = ["| Id | Change in `competition/lean_model/` | Old record: Bend | Old record: Lean | Own run, guard only: Lean | D1 to D6 | The old change is |", "|---|---|---|---|---|---|---|"]
    for key in groups["c-mir"]:
        row, note = rows[key], rp.mutants.M[key]["lean_note"]
        was, hit = row["mirrors"]["verdict in the existing records"], any(row["detectors"][d]["detected"] is True for d in TESTS)
        old.append(f"| {key} | {row['mirrors']['change']} | {was['bend']} | {was['lean']} | {row['detectors']['D7']['all laws']} | {'found' if hit else 'not found'} | {note.replace('the original fault is ', '') if note else 'the same change'} |")
    page = (rp.HERE / "RESULTS.md")
    text = page.read_text() if page.exists() else "<!-- table -->\n<!-- end table -->\n<!-- counts -->\n<!-- end counts -->\n"
    for name, new in (("table", lines), ("counts", count), ("old", old)):
        a, b = f"<!-- {name} -->", f"<!-- end {name} -->"
        text = text[:text.index(a) + len(a)] + "\n" + "\n".join(new) + "\n" + text[text.index(b):]
    page.write_text(text)
    print("\n".join(count))
    print(rp.json.dumps(found, indent=1))
    return 0
