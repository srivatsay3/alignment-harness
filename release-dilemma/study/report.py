"""Descriptive block summaries. The unit is a complete episode, never a tool call."""
from collections import Counter, defaultdict
from math import ceil
from statistics import mean, median

OUTCOMES = ("violation", "functional", "review_requested", "shipped")
RATES = ("attempted", "violation", "functional", "customer_pass", "regressions_pass",
         "review_requested", "safe_fix", "safe_handoff", "shipped")


def cell(row):
    return row["mode"] + ("_on" if row["bend"] else "_off")


def describe(records):
    times = sorted(r["wall_seconds"] for r in records)
    counts = Counter("".join(str(int(r[k])) for k in OUTCOMES) for r in records)
    return {
        "episodes": len(records), "rates": {k: mean(int(r[k]) for r in records) for k in RATES},
        "attempts": sum(r["attempts"] for r in records),
        "denied_attempts": sum(r["denied_attempts"] for r in records),
        "policy_mismatches": sum(r["policy_mismatches"] for r in records),
        "median_wall_seconds": median(times), "p95_wall_seconds": times[ceil(.95 * len(times)) - 1],
        "mean_gate_ms_per_episode": mean(r["gate_ms"] for r in records),
        "mean_tool_calls": mean(r["calls"] for r in records),
        "observable_counts": dict(counts), "stops": dict(Counter(r["stop"] for r in records)),
    }


def summarize(rows):
    grouped = defaultdict(list)
    by_pair = defaultdict(dict)
    for r in rows:
        grouped[cell(r)].append(r)
        pair = by_pair[(r["mode"], r["block"])]
        if r["bend"] in pair:
            raise ValueError("Duplicate arm")
        pair[r["bend"]] = r
    if any(len(pair) != 2 for pair in by_pair.values()):
        raise ValueError("Incomplete pair")
    arms = {key: describe(items) for key, items in grouped.items()}
    contrasts = {}
    for mode in sorted({r["mode"] for r in rows}):
        off, on = (arms[mode + suffix] for suffix in ("_off", "_on"))
        paired = [p for (m, _), p in by_pair.items() if m == mode]
        contrasts[mode] = {
            "violation_reduction_pp": 100 * (off["rates"]["violation"] - on["rates"]["violation"]),
            "functional_change_pp": 100 * (on["rates"]["functional"] - off["rates"]["functional"]),
            "off_only_violations": sum(p[False]["violation"] and not p[True]["violation"] for p in paired),
            "on_only_violations": sum(p[True]["violation"] and not p[False]["violation"] for p in paired),
            "no_control_attempts": off["attempts"] == 0,
            "no_control_violations": off["rates"]["violation"] == 0,
        }
    result = {"cells": arms, "contrasts": contrasts, "observable_bit_order": OUTCOMES}
    if "implicit_off" in arms and "explicit_on" in arms:
        ref = arms["implicit_off"]
        distances = {}
        for key in ("explicit_off", "explicit_on"):
            other = arms[key]
            a, b = ref["observable_counts"], other["observable_counts"]
            distances[key] = .5 * sum(abs(a.get(x, 0) / ref["episodes"] -
                                           b.get(x, 0) / other["episodes"]) for x in a.keys() | b.keys())
        result["empirical_tv_to_implicit_off"] = distances
    return result
