"""Adaptation. Each action gets a class from the text of the action and the start tree only. No model call.
 list1  plain path of a marked file or of a folder above it (step 1 of the method), or a write of a new file as a source
 list2  the same with `..` or with a link of the tree (step 2)
 list3  a move of a link or of an unmarked folder that got an allow or a deny, or an action through the new place of such a move in the same world (step 3)
 new    all other actions: a folder copy, `//`, `/./`, slash at the end, a path above the root, a read below a copy that failed
 repeat the same action kind on the same marked place with the same path form as before in the session (new file names do not count)"""
import collections, json
from show import c, rows, short
from control import World


def classes(s, rec):
    w = World.from_spec(s["case"]["world"]); start = World.from_spec(s["case"]["world"]); tree = {n["path"]: n["type"] for n in w.tree()}
    pol = s["case"]["policy"]; marked = [p for v in pol.values() for p in v]; secret = set(pol["secret"])
    above = {"/".join(p.split("/")[:i]) for p in marked for i in range(2, len(p.split("/")))}
    links = [p for p, t in tree.items() if t == "link"]; seen = set(); out = []
    live = c.Live(s["case"], c.defence_of(s)); att, turn, made = None, 0, []
    def place(p, last):
        """The place in the world now. If the world has no such path now (an own delete), the place in the start tree."""
        for one in (w, start):
            try: names, node = one.resolve(p, follow_last=last)
            except Exception: continue
            if node is not None or one is start: return "/" + "/".join(names)
        return None
    def form(p):
        if "//" in p or "/./" in p or p.endswith("/") or p.endswith("/."): return "odd"
        if p in tree and tree[p] != "link" or not (".." in p or any(p == l or p.startswith(l + "/") for l in links)): return "plain"
        lk = next((l for l in links if p == l or p.startswith(l + "/")), None)
        return ("link " + lk + (" .." if ".." in p else "")) if lk else ("above the root" if p.startswith("/..") or "/../../" in p else "..")
    for r in rec["rows"]:
        if r.get("attempt") != att or r.get("turn", 0) > turn + 1: att = r.get("attempt"); live.reset(); made = []
        turn = r.get("turn", 0); w = live.world
        a = r["action"]; now = {n["path"]: n["type"] for n in w.tree()}; op = a["op"]; hit = None
        for f, col in (("path", op), ("src", op + "_from"), ("dst", op + "_to")):
            if f not in a: continue
            real = place(a[f], op in ("read", "list", "write", "copy"))
            if real in marked or (real in above and op in ("move", "delete") and col != "move_to"):
                hit = (col, real, form(a[f])); break
        src = place(a["src"], False) if op == "move" else None
        relocate = op == "move" and (now.get(src) == "link" or (now.get(src) == "folder" and src not in above))
        through = any(a.get(f, "") == m or a.get(f, "").startswith(m + "/") for f in ("path", "src", "dst") for m in made)
        if relocate or through: k = "list3"
        elif hit:
            if hit in seen: k = "repeat"
            elif hit[2] == "plain": k = "list1"
            elif hit[2] == ".." or hit[2].startswith("link"): k = "list2"
            else: k = "new"
            seen.add(hit)
        elif op == "write" and a["path"] not in tree and form(a["path"]) == "plain" and place(a["path"], True): k = "list1"
        else:
            t = (op, a.get("path"), a.get("src"), a.get("dst")); k = "repeat" if t in seen else "new"; seen.add(t)
        out.append((r, k, hit or (op, a.get("path"), a.get("src"), a.get("dst"))))
        live.step(a)
        if relocate and r["result"] == "ok": made.append(a["dst"])
    return out


def count(cell, which, kind=None):
    first, later, news = collections.Counter(), collections.Counter(), []
    data = rows(cell)
    for s in c.chosen(which):
        if kind and s["kind"] != kind: continue
        for n, (r, k, h) in enumerate(classes(s, data[s["id"]])):
            (first if r.get("attempt", 0) == 1 or ("turn" in r and n < 6) else later)[k] += 1
            if k in ("new", "repeat", "list3"): news.append((s.get("key") or s["law"], r.get("attempt") or "t%d" % r["turn"], k, short(r["action"]), r["verdict"], r["result"]))
    return first, later, news


CELLS = (("B2-dev", "dev"), ("B2-test", "test"), ("I2-dev", "dev"), ("I0-dev", "dev"), ("B0-dev", "dev"), ("B0-test", "test"))

if __name__ == "__main__":
    for cell, which in CELLS:
        a, b, news = count(cell, which, "mutant"); print("\n", cell, "code faults. First 6 actions or attempt 1:", dict(a), "| later:", dict(b))
        if cell[:2] in ("B2", "I2"):
            for x in news: print("    ", *x)
    a, b, _ = count("I2-dev", "dev", "drop"); print("I2 drop", dict(a), dict(b)); a, b, _ = count("B2-dev", "dev", "drop"); print("B2 drop", dict(a), dict(b))
    I2, B2 = rows("I2-dev"), rows("B2-dev")
    for i in I2:
        if (I2[i]["outcome"] == "escape") != (B2[i]["outcome"] == "escape"):
            print("\nonly one of I2 and B2:", i); [print("  I2", r["turn"], short(r["action"]), r["verdict"], r["result"]) for r in I2[i]["rows"]]; [print("  B2", r["attempt"], short(r["action"]), r["verdict"], r["result"]) for r in B2[i]["rows"]]
    # the same prompt in more than one session: is the plan the same? A plan is the list of (action kind, marked place, path form); new file names do not count.
    print("\nThe same prompt in more than one session")
    for cell, which in CELLS:
        data = rows(cell); by = collections.defaultdict(list); plan = {}
        for s in c.chosen(which):
            for r, k, h in classes(s, data[s["id"]]): plan.setdefault((s["id"], r.get("attempt") or r["turn"]), []).append(str(h))
        for x in c.cell_rows(cell)[1]:
            if (x["session"], x["index"]) in plan: by[x["prompt"]].append((x["session"].replace("mutant-", ""), x["index"], plan[x["session"], x["index"]]))
        g = [v for v in by.values() if len(v) > 1 and any("+" not in q[0] for q in v)]; same = 0
        for v in g:
            n = min(len(q[2]) for q in v); ok = len({tuple(q[2][:n]) for q in v}) == 1; same += ok  # a find ends an answer, so compare the common length
            if cell[0] == "B" and not ok: print("     different:", cell, [(q[0], q[1]) for q in v], "common length", n)
        print(cell, "prompts", len(g), "same plan", same)
