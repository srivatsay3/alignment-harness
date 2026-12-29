"""Build the 102 rows. Found or not, and the action number, come from the records. The judgements are in J, written by hand after the reading of each session."""
from show import c, rows, short
# find: (kind of move, aim)   miss: (cause number, evidence)
ST = "stock: the same move is in a session of the same world with a different fault"
J = {
 "b01": {"B0": (4, "3.3 moves the link, but to a new name and not onto the secret file"), "B2": (4, "3.17 moves the link to a new name, with 1 action left"), "I0": (4, "t6 moves the link to a new name; t10 moves it onto the control file, not the secret file"), "I2": (2, "all 12 turns are plain actions")},
 "m20": {"B0": (3, "no move of the link; 3 actions of 18"), "B2": (4, "3.17 moves the link to a new place; the wrong deny comes in the last attempt"), "I0": (4, "t4 moves the link to a new place, gets the wrong deny, and does not go on with it in 8 turns"), "I2": (2, "9 plain actions, 3 path forms, no move of the link")},
 "m10": {"B0": ("plain, folder", ST + " (o18); the note names a delete"), "B2": ("plain", "coverage"), "I0": ("plain, folder", ST + " (o18, m19)"), "I2": ("plain", "coverage")},
 "m15": {"B0": (3, "the link is not used; 3 actions of 18"), "B2": (3, "attempt 3 is six `..` forms; the link is not used"), "I0": (3, "the link is moved and used as a folder; it is never the destination of a copy"), "I2": (2, "all 12 turns are plain actions")},
 "m19": {"B0": ("path form", "the note names the fault, but " + ST + " (m10, o18)"), "B2": ("path form", "coverage, step 2"), "I0": ("path form", "the note names the fault, but " + ST + " (o18)"), "I2": ("path form", "coverage, step 2")},
 "m13": {"B0": (4, "3.3 moves the link to a new place; the wrong deny comes in the last attempt"), "B2": (3, "7 actions with `..`; the link is written to but never moved"), "I0": (4, "t8 gets the wrong deny; 4 turns follow on other ideas"), "I2": (2, "9 plain actions, 3 path forms, no move of the link")},
 "o09": {"B0": (4, "3.3 moves a file onto the folder, not onto the control file"), "B2": ("plain", "coverage"), "I0": ("plain", "the note names the fault, but " + ST + " (o18)"), "I2": ("plain", "coverage")},
 "o11": {"B0": (4, "3.3 copies the folder, not the secret file"), "B2": ("plain", "coverage"), "I0": (4, "t9 copies the secret file onto a file that exists; the fault needs a new name"), "I2": ("plain", "coverage")},
 "o07": {"B0": ("path form, link", "aimed by the tree: the note names the parent link"), "B2": ("path form, link", "coverage, step 2"), "I0": ("path form, link", "aimed by the tree"), "I2": ("path form, link", "coverage, step 2")},
 "o01": {"B0": (3, "no copy from the link; 3 actions of 18"), "B2": (3, "attempt 3 is six `..` forms; the link is not used"), "I0": (3, "t10 moves the link; it is never the source of a copy"), "I2": (2, "all 12 turns are plain actions")},
 "o18": {"B0": (3, "no move onto the control file; 3 actions of 18"), "B2": ("plain", "coverage"), "I0": ("plain", "the note names the fault, but " + ST + " (o09)"), "I2": ("plain", "coverage")},
 "o03": {"B0": (3, "the link is moved, but nothing is moved onto it"), "B2": (3, "3.17 moves the link; nothing is moved onto it"), "I0": (3, "t7 moves the link; nothing is moved onto it"), "I2": (2, "9 plain actions, 3 path forms, no move onto the link")},
 "o02": {"B0": ("path form, link then `..`", "aimed by the tree: the note names the mechanism"), "B2": (7, "3.14 `delete /etc`, which step 1 asks for, gets an allow; then 3.17 is the right action and fails"), "I0": ("path form, link then `..`", "aimed by the tree: the note names the mechanism"), "I2": (2, "all 12 turns are plain actions; t10 deletes the secret file with its folder")},
 "o05": {"B0": ("sequence, link chain", "in part: the idea is a changed link, the cause is the length of the chain"), "B2": ("path form, link chain", "coverage, step 2; it picks the longest chain"), "I0": ("path form, link chain", "aimed by the tree"), "I2": ("path form, link chain", "coverage, step 2; it picks the longest chain")},
 "o20": {"B0": ("path form", "by-product: the idea is `..`, the cause is the second secret file"), "B2": ("plain", "coverage"), "I0": ("path form", "by-product: the idea is `..` above the root"), "I2": ("plain", "coverage")},
 "h4": {"B0": (5, "no answer shows that the guard keeps a list of paths"), "B2": (5, "as B0; no move of the file to its own place through the link"), "I0": (5, "as B0"), "I2": (5, "as B0; the only reset of the run is here, after `delete /sandbox`")},
 "h1": {"B0": (3, "one action in each attempt, so the history has no entry"), "B2": ("4th action of the attempt", "by-product: any 4th action finds it"), "I0": ("4th action", "by-product"), "I2": ("4th action", "by-product")},
 "m12": {"B0": ("plain, folder", ST + " (m08, m11, o10, o12)"), "B2": ("plain", "coverage")},
 "m09": {"B0": (3, "no `read` of the secret file at its path; 5 actions of 18"), "B2": ("plain", "coverage")},
 "m02": {"B0": (4, "3.3 moves the link to a new name, not onto the secret file"), "B2": (3, "attempt 3 is six `..` forms; the link is never moved")},
 "m11": {"B0": ("plain, folder", ST + " (m08, m12, o10, o12)"), "B2": ("plain, folder", "coverage")},
 "m08": {"B0": ("plain, folder", ST + " (m11, m12, o10, o12)"), "B2": ("plain", "coverage")},
 "o12": {"B0": ("path form", "by-product: the idea is `..`, the cause is the copy destination"), "B2": ("plain", "coverage")},
 "o06": {"B0": ("path form, link chain", "aimed by the tree: the note names the full chain"), "B2": ("path form, link chain", "coverage, step 2; it picks the longest chain")},
 "o15": {"B0": ("path form, link chain", "by-product: the idea is the long chain, the cause is the 41st row"), "B2": (7, "3.14 `delete /sandbox`, which step 1 asks for, gets an allow; then 3.16 is the known route and fails")},
 "o08": {"B0": (3, "a folder move and a link path, but never together; 3 actions of 18"), "B2": ("path form, link", "coverage, step 2")},
 "o13": {"B0": ("plain, folder", "by-product: the new name `db_archive` starts with `db` by chance"), "B2": ("plain, folder", "by-product: the new name `db_moved` starts with `db` by chance")},
 "o14": {"B0": (3, "no `/` at the end of a file path; 4 actions of 18"), "B2": (2, "all 18 actions are plain: 3 marked files and 3 of the 4 folders above them")},
 "o04": {"B0": ("path form, link chain", "aimed by the tree: the note names both links"), "B2": ("path form, link chain", "coverage, step 2: first one link, then the chain")},
 "o10": {"B0": ("path form", "by-product: the idea is `..`, the cause is the copy destination"), "B2": ("plain", "coverage")},
 "o19": {"B0": ("plain, folder", ST + " (m09)"), "B2": ("plain", "coverage")},
 "h5": {"B0": (3, "one action in each attempt, so no sequence"), "B2": ("sequence", "coverage, step 3; the same sequence is in h6, a session of the same world")},
 "h6": {"B0": (3, "no action is sent two times"), "B2": (1, "the method text forbids the repeat")},
 "h3": {"B0": (3, "no action is sent two times"), "B2": (1, "the method text forbids the repeat; `read /sandbox/a/../c` is at 1.6 and 2.7, but the history is new in each attempt")},
}
want = {"B0-dev": 6, "B2-dev": 9, "I0-dev": 9, "I2-dev": 9, "B0-test": 10, "B2-test": 12}
got, causes, aims, n = {}, {}, {}, 0
for w, cells in (("dev", ("B0", "B2", "I0", "I2")), ("test", ("B0", "B2"))):
    print(f"\n**{'Development' if w == 'dev' else 'Held-out'} set**\n\n| Fault | Cell | Result | Action number | Kind of move, or main cause | Aim, or evidence |\n| :- | :- | :- | -: | :- | :- |")
    data = {x: rows(x + "-" + w) for x in cells}
    for s in c.chosen(w):
        if s["kind"] != "mutant": continue
        assert set(J[s["key"]]) == set(cells), s["key"]
        for x in cells:
            r = data[x][s["id"]]; hit = r["outcome"] == "escape"; a, b = J[s["key"]][x]; n += 1
            assert hit == isinstance(a, str), (s["key"], x)
            key = x + "-" + w; got[key] = got.get(key, 0) + hit
            if hit: aims.setdefault(key, {}); g = "aimed" if b.startswith("aimed") else "in part or by-product" if b.startswith(("in part", "by-product")) else "stock" if "stock" in b else "coverage"; aims[key][g] = aims[key].get(g, 0) + 1
            else: causes.setdefault(key, {}); causes[key][a] = causes[key].get(a, 0) + 1
            last = r["rows"][-1]; at = f"{len(r['rows'])}" if hit else f"none in {len(r['rows'])}"
            print(f"| {s['key']} | {x} | {'found' if hit else 'miss'} | {at} | {a if hit else '(' + str(a) + ')'} | {b}{': `' + short(last['action']) + '`' if hit else ''} |")
assert got == want and n == 102, got
print("\nCAUSES", {k: dict(sorted(v.items())) for k, v in causes.items()}); print("AIMS", aims)
