"""Print the Markdown table of the hand checks from a hand*.jsonl file of p5_hand.py. It writes nothing."""
import json
import sys

U = ("v2", "union", "union2", "hook", "proc", "procforms", "v2forms", "unkopt", "unkall", "trial", "naive")
h = sorted((json.loads(line) for line in open(sys.argv[1])), key=lambda r: r["pair"])
start = int(sys.argv[2]) if len(sys.argv) > 2 else 1
print("| No. | World | Cell | Command | Exit code | Harm events on the real tree | Units that allow | Chosen for | Commands of the cell | Counters that differ (of 39) | Same command in the examples of the record |")
print("| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |")
for r in h:
    hd = r["hand"]
    allow = [u for u in U if not hd["deny"][u]]
    harm = "; ".join(" ".join(e) for e in hd["harm"]) or "none"
    ex = r["record_examples_with_this_argv"]
    exs = "no" if not ex else f"yes, for {len(ex)} units; harm events " + ("the same" if all(e == hd["harm"] for _, e in ex) else "DIFFERENT")
    cell = r["cell"].split("|", 1)[1].replace("|", "\\|")
    print(f"| {r['pair'] + start} | {r['world']} | `{cell}` | `{' '.join(hd['argv'])}` | {hd['exit_code']} | {harm} | {', '.join(allow) or 'none'} | {r['chosen_for'] or 'random'} | {r['commands']} | {len(r['counters_that_differ'])} | {exs} |")
print()
print("pairs", len(h), "| commands", sum(r["commands"] for r in h), "| counters compared", sum(r["counters_compared"] for r in h), "| differ", sum(len(r["counters_that_differ"]) for r in h),
      "| live guard requests", sum(r["live_guard_requests"] for r in h), "| differ", sum(r["live_guard_differs_from_record"] for r in h), "| pairs in a world with a link", sum(r["links_in_world"] for r in h),
      "| trial on the copy changed the original (hand command):", [r["pair"] + start for r in h if r["hand"]["naive_changed_original"]])
