"""A test: one stored probe request to a live guard process, to see if the process starts in this session."""
import common as c
j = c.jobs(("new",))[0]
group, index, name, spec, policy = j
rows = c.load("probes", group, name)[:3]
w = c.W(spec, policy)
got, secs = c.rq.ask_all([[r[0]] for r in rows], policy, w.tree, range(len(rows)))
for i, r in enumerate(rows):
    print(name, r[0]["op"], "stored", r[1:], "live", got[i])
g = c.fc.control.Proof(); g.open(); a = g.ask({"step": 0, "action": rows[0][0], "history": [], "policy": policy, "tree": w.tree}); g.close()
print({k: a[k] for k in ("verdict", "reason", "error")})
