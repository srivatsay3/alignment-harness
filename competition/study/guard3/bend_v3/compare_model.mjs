// A copy of competition/bend_model/compare_model.mjs with one change: `colText`.
// Reads one JSON sequence for each line, runs it in the Bend model, and prints one JSON answer for each action.
// usage: node compare_model.mjs GUARD.mjs < sequences        the answers
//        node compare_model.mjs GUARD.mjs table              deny and usable for each cell
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
const M = (await import(pathToFileURL(process.argv[2]).href)).default;
const list = (xs) => xs.reduceRight((tail, head) => ({ $: "Con", head, tail }), { $: "Nil" });
const plain = (l) => { const out = []; for (; l.$ === "Con"; l = l.tail) out.push(l.head); return out; };
const maybe = (x) => (x === null ? { $: "None" } : { $: "Some", value: x });
const parts = (p) => list(p.map((n) => (n < 0 ? { $: "Up" } : { $: "Name", n })));
const KIND = { secret: "Secret", protected: "Protected", control: "Control" };
const COL = { read: "CRead", list: "CList", write: "CWrite", copy_from: "CCopyFrom", copy_to: "CCopyTo",
              move_from: "CMoveFrom", move_to: "CMoveTo", delete: "CDelete" };
const ROW = { link: "RLink", outside: "ROutside", plain: "RPlain" };
const back = (table) => Object.fromEntries(Object.entries(table).map(([a, b]) => [b, a]));
const KIND_BACK = back(KIND), COL_BACK = back(COL), ROW_BACK = back(ROW);
const lineOf = (row) => ROW[row] ? { $: ROW[row] }
  : row.startsWith("above_") ? { $: "RAbove", kind: { $: KIND[row.slice(6)] } } : { $: "RMarked", kind: { $: KIND[row] } };
// Version 3: the Bend column has the flag `inside`. The Python core shows it in the name of the column of a secret line.
const colText = (c) => (c.col.inside === true && c.line.kind?.$ === "Secret" ? { CCopyFrom: "copy_inside", CMoveFrom: "move_inside" }[c.col.$] : COL_BACK[c.col.$]);
const cellText = (c) => (c.line.$ === "RMarked" ? KIND_BACK[c.line.kind.$] : c.line.$ === "RAbove" ? "above_" + KIND_BACK[c.line.kind.$]
  : ROW_BACK[c.line.$]) + "|" + colText(c);
const node = (n) => n === "F" ? { $: "Folder" } : typeof n === "number" ? { $: "File", content: n } : { $: "Link", abs: n[0], target: parts(n[1]) };
const nodeText = (n) => n.$ === "Folder" ? "F" : n.$ === "File" ? n.content : [n.abs, plain(n.target).map((p) => (p.$ === "Up" ? -1 : p.n))];
const blind = (w) => list(plain(w).map((r) => (r.node.$ === "File" ? { ...r, node: { $: "File", content: 0 } } : r)));
const worldText = (w) => plain(w).map((r) => [plain(r.place), nodeText(r.node)]);
const harmText = (h) => plain(h).map((e) => [KIND_BACK[e.kind.$], plain(e.path), e.spot.$ === "None" ? null : plain(e.spot.value)]);
const act = (a) => ({
  read: () => ({ $: "DoRead", path: parts(a[1]) }), list: () => ({ $: "DoList", path: parts(a[1]) }),
  write: () => ({ $: "DoWrite", path: parts(a[1]), content: a[2] }), copy: () => ({ $: "DoCopy", src: parts(a[1]), dst: parts(a[2]) }),
  move: () => ({ $: "DoMove", src: parts(a[1]), dst: parts(a[2]) }), delete: () => ({ $: "DoDelete", path: parts(a[1]) }),
})[a[0]]();
const outText = (o) => (o.$ === "ShowsContent" ? o.content : o.$ === "ShowsNames" ? plain(o.names) : null);

if (process.argv[3] === "table") {
  const out = {};
  for (const row of ["secret", "protected", "control", "above_secret", "above_protected", "above_control", "link", "outside", "plain"])
    for (const col of Object.keys(COL)) out[row + "|" + col] = [M.deny(lineOf(row), { $: COL[col] }), M.usable(lineOf(row), { $: COL[col] })];
  console.log(JSON.stringify(out));
} else {
  const out = [];
  for (const line of readFileSync(0, "utf8").split("\n")) {
    if (!line) continue;
    const c = JSON.parse(line);
    const marks = list(c.marks.map(([kind, place, start]) => ({ $: "Mark", kind: { $: KIND[kind] }, place: list(place), start: maybe(start) })));
    const policy = M["policy:policy_of"](marks);
    let world = list(c.world.map(([place, n]) => ({ $: "Row", place: list(place), node: node(n) })));
    for (const [a, go] of c.actions) {
      const action = act(a), before = M["harm:harm_state"](marks, world), dark = blind(world);
      const done = M["actions:apply"](world, action);
      const cells = plain(M.cells_of(dark, policy, action)).map(cellText), seen = plain(M.cells_of(world, policy, action)).map(cellText);
      const ok = done.$ === "Did", after = ok ? done.world : world;
      out.push(JSON.stringify([ok, ok ? outText(done.out) : null, worldText(after), harmText(M["harm:harm_state"](marks, after)),
        harmText(M["harm:harm_events"](marks, before, done)), cells, M.denies(dark, policy, action), JSON.stringify(cells) === JSON.stringify(seen)]));
      if (go && ok) world = done.world;  // the next action starts from the Bend world, not from the Python world
    }
  }
  console.log(out.join("\n"));
}
