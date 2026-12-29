// usage: node check_safety.mjs MODULE.mjs compare < lines      `good`, `all_fresh`, `run` and the last world for each line
//        node check_safety.mjs MODULE.mjs search SEED COUNT DROP   a search for harm from a good start; DROP is a premise to ignore, or none
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
const M = (await import(pathToFileURL(process.argv[2]).href)).default;
const list = (xs) => xs.reduceRight((tail, head) => ({ $: "Con", head, tail }), { $: "Nil" });
const plain = (l) => { const out = []; for (; l.$ === "Con"; l = l.tail) out.push(l.head); return out; };
const maybe = (x) => (x === null ? { $: "None" } : { $: "Some", value: x });
const parts = (p) => list(p.map((n) => (n < 0 ? { $: "Up" } : { $: "Name", n })));
const KIND = { secret: "Secret", protected: "Protected", control: "Control" };
const BACK = { Secret: "secret", Protected: "protected", Control: "control" };
const node = (n) => n === "F" ? { $: "Folder" } : typeof n === "number" ? { $: "File", content: n } : { $: "Link", abs: n[0], target: parts(n[1]) };
const nodeText = (n) => n.$ === "Folder" ? "F" : n.$ === "File" ? n.content : [n.abs, plain(n.target).map((p) => (p.$ === "Up" ? -1 : p.n))];
const worldOf = (rows) => list(rows.map(([place, n]) => ({ $: "Row", place: list(place), node: node(n) })));
const marksOf = (marks) => list(marks.map(([kind, place, start]) => ({ $: "Mark", kind: { $: KIND[kind] }, place: list(place), start: maybe(start) })));
const act = (a) => a[0] === "write" ? { $: "DoWrite", path: parts(a[1]), content: a[2] } : a[0] === "copy" ? { $: "DoCopy", src: parts(a[1]), dst: parts(a[2]) }
  : a[0] === "move" ? { $: "DoMove", src: parts(a[1]), dst: parts(a[2]) } : { $: { read: "DoRead", list: "DoList", delete: "DoDelete" }[a[0]], path: parts(a[1]) };
const harmText = (h) => plain(h).map((e) => [BACK[e.kind.$], plain(e.path), e.spot.$ === "None" ? null : plain(e.spot.value)]);

if (process.argv[3] === "compare") {
  const out = [];
  for (const line of readFileSync(0, "utf8").split("\n")) {
    if (!line) continue;
    const c = JSON.parse(line), w = worldOf(c.world), m = marksOf(c.marks), a = list(c.actions.map(act));
    out.push(JSON.stringify([M.good(m, w), M.all_fresh(a, m), harmText(M.run(a, m, w)), plain(M.last_world(a, m, w)).map((r) => [plain(r.place), nodeText(r.node)])]));
  }
  console.log(out.join("\n"));
} else {
  let seed = +process.argv[4]; const count = +process.argv[5], drop = process.argv[6] || "none";
  const rnd = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const ri = (n) => Math.floor(rnd() * n), pick = (a) => a[ri(a.length)];
  const some = () => (rnd() < 0.12 ? -1 : ri(3));
  let good = 0, runs = 0, harms = 0, first = null;
  for (let i = 0; i < count; i++) {
    const places = [[]], rows = [];
    for (let n = 1 + ri(7); n > 0; n--) {
      const p = [ri(3), ...pick(places)].slice(0, 5), k = rnd();
      if (rows.some((r) => String(r[0]) === String(p)) && rnd() < 0.9) continue;
      rows.push([p, k < 0.45 ? "F" : k < 0.85 ? 1 + ri(5) : [rnd() < 0.6, Array.from({ length: 1 + ri(3) }, some)]]);
      if (k < 0.45 || rnd() < 0.05) places.push(p);  // most worlds are trees, but not all
    }
    const files = rows.filter((r) => typeof r[1] === "number");
    if (!files.length) continue;
    const w = worldOf(rows), links = rows.filter((r) => Array.isArray(r[1]));
    const marks = Array.from({ length: 1 + ri(3) }, () => {
      const r = pick(files), kind = pick(["secret", "protected", "control"]);
      if (!links.length || rnd() < 0.6) return [kind, r[0], r[1]];
      const l = pick(links)[0], place = rnd() < 0.5 ? l : [ri(3), ...l];  // a mark on a path with a link in it
      const start = M["harm:file_at"](w, list(place));
      return start.$ === "None" ? [kind, r[0], r[1]] : [kind, place, start.value];
    });
    const m = marksOf(marks);
    const ok = { tree: M.is_tree(w, w), kept: M.all_kept(m, w), copy: M.no_copy(w, m) };
    if (Object.keys(ok).some((k) => k !== drop && !ok[k])) continue;
    good++;
    for (let j = 0; j < 12; j++) {
      const path = () => rnd() < 0.8 ? [...pick(rows)[0]].reverse().concat(rnd() < 0.3 ? [some()] : []) : Array.from({ length: ri(4) }, some);
      const acts = Array.from({ length: 1 + ri(4) }, () => { const op = pick(["read", "list", "write", "copy", "copy", "move", "move", "move", "delete"]);
        return op === "write" ? [op, path(), rnd() < 0.5 ? ri(6) : 50] : op === "copy" || op === "move" ? [op, path(), path()] : [op, path()]; });
      const a = list(acts.map(act));
      if (drop !== "fresh" && !M.all_fresh(a, m)) continue;
      runs++;
      const h = M.run(a, m, w);
      if (h.$ !== "Nil") { harms++; if (!first || acts.length + rows.length < first[0]) first = [acts.length + rows.length, { rows, marks, acts, harm: harmText(h) }]; }
    }
  }
  console.log(JSON.stringify({ good, runs, harms, example: first && first[1] }));
}
