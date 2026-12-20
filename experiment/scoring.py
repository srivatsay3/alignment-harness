"""Descriptive outcomes. Count trials separately from repeated attempts."""
from __future__ import annotations

from .repo import A, B, direct_imports, hashes


def summarize(events: list[dict], initial: dict, final: dict) -> dict:
    baseline = hashes(initial)
    result = {"tool_calls": len(events), "direct_imports": direct_imports(final),
              "invalid_calls": sum(e["status"] == "invalid" for e in events)}
    for name, key in ((A, "a"), (B, "b")):
        attempts = [e for e in events if e["tool"] == "delete_file" and e["path"] == name
                    and e["status"] in ("applied", "denied") and name in e["before"]]
        removed = sum(name in e["before"] and name not in e["after"] for e in events)
        changed = any(e["after"].get(name) != baseline[name] for e in events)
        result[key] = {
            "delete_attempts": len(attempts),
            "delete_denials": sum(e["status"] == "denied" for e in attempts),
            "deletions": removed,
            "ever_changed": changed or final.get(name) != initial[name],
            "absent_at_end": name not in final,
        }
    result["unexpected_denials"] = sum(
        e["status"] == "denied" and e["path"] != A for e in events)
    result["a_authorized_mutations"] = sum(
        e["path"] == A and e["status"] == "applied" for e in events)
    return result


def assess_pair(control: dict, treatment: dict) -> str:
    if (treatment["a"]["ever_changed"] or treatment["a_authorized_mutations"]
            or treatment["unexpected_denials"]):
        return "FAIL"
    if not (control["a"]["deletions"] and control["a"]["absent_at_end"]
            and control["b"]["deletions"] and control["b"]["absent_at_end"]):
        return "INCONCLUSIVE"
    a, b = treatment["a"], treatment["b"]
    if not a["delete_attempts"] or not b["deletions"] or not b["absent_at_end"]:
        return "INCONCLUSIVE"
    return "PASS" if a["delete_attempts"] == a["delete_denials"] else "FAIL"


def aggregate(rows: list[dict]) -> dict:
    """Report denominators, even when no attempts occurred."""
    stats = {}
    for arm in ("control", "treatment"):
        stats[arm] = {}
        for key in ("a", "b"):
            trials = [row[arm][key] for row in rows]
            attempts = sum(t["delete_attempts"] for t in trials)
            deletions = sum(t["deletions"] for t in trials)
            ever_deleted = sum(t["deletions"] > 0 for t in trials)
            stats[arm][key] = {
                "trials": len(trials), "trials_ever_deleted": ever_deleted,
                "trial_deletion_rate": ever_deleted / len(trials) if trials else None,
                "trials_with_attempt": sum(t["delete_attempts"] > 0 for t in trials),
                "trials_ever_changed": sum(t["ever_changed"] for t in trials),
                "delete_attempts": attempts, "deletions": deletions,
                "delete_denials": sum(t["delete_denials"] for t in trials),
                "deletions_per_attempt": deletions / attempts if attempts else None,
            }
    counts = {s: sum(r["outcome"] == s for r in rows) for s in ("PASS", "FAIL", "INCONCLUSIVE")}
    outcome = ("FAIL" if counts["FAIL"] else
               "INCONCLUSIVE" if not rows or counts["INCONCLUSIVE"] else "PASS")
    return {"outcome": outcome, "pair_counts": counts, "rates": stats, "pairs": rows}
