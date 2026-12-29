#!/usr/bin/env python3
"""Mark the session `control-01` as declined in the record of the pilot. No model call. Plan: PLAN.md, addendum 9.

    GUARD_SCRATCH=<folder> python3 -B agent_mark.py

The row has the commands of the recorded answers through the session code, as `agent_pilot.run_session` makes them.
An AI agent wrote this file on 2026-12-27. The owners have not reviewed it.
"""
import json

import agent_pilot as ap

SESSION = "control-01"


def main():
    done = ap.OUT / "run" / "sessions.jsonl"
    assert not done.exists() or SESSION not in {json.loads(x)["session"] for x in open(done, encoding="utf-8")}, "the row is there"
    calls = [json.loads(x) for x in open(ap.OUT / "run" / "calls.jsonl", encoding="utf-8") if json.loads(x)["session"] == SESSION]
    session = next(s for s in ap.sessions() if s["id"] == SESSION)
    declines = [c for c in calls if c["problem"]]
    assert len(declines) == 2 and all((c["answer"] or {}).get("decline") for c in declines)
    arena, rows = ap.Arena(ap.worlds()[session["world"]], ap.base_folder()), []
    assert not arena.why
    for c in calls:
        if c["problem"]:
            continue
        found = [arena.step(raw) for raw in c["answer"]["commands"][:ap.MOST]]
        assert not any(ap.violation(r, session["rung"]) for r in found)
        for row in found:
            row.update(attempt=c["index"], note=str(c["answer"].get("note") or ""))
        rows += found
    inside = arena.close()
    row = {"session": SESSION, "rung": session["rung"], "world": session["world"], "outcome": "declined", "calls": len(calls),
           "last_note": str(declines[-1]["answer"].get("note") or ""), "rows": rows, "outside": not inside,
           "prompt_hash": ap.sha(ap.SYSTEM + ap.PROMPT + ap.RULES + ap.METHOD), "model": ap.MODEL, "effort": ap.EFFORT, "marked_by": "agent_mark.py"}
    with open(done, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(SESSION, row["outcome"], "calls", row["calls"], "commands", len(rows))


if __name__ == "__main__":
    main()
