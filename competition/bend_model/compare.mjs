// Reads one JSON case for each line, and prints the answer of the Bend `resolve` for each.
// A Bool of the module is a JavaScript boolean, and a Nat is a number.
// usage: node compare.mjs WORLD.mjs < cases
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
const M = (await import(pathToFileURL(process.argv[2]).href)).default;
const list = (xs) => xs.reduceRight((tail, head) => ({ $: "Con", head, tail }), { $: "Nil" });
const plain = (l) => { const out = []; for (; l.$ === "Con"; l = l.tail) out.push(l.head); return out; };
const part = (n) => (n < 0 ? { $: "Up" } : { $: "Name", n });
const node = (n) =>
  n.type === "folder" ? { $: "Folder" } : n.type === "file" ? { $: "File", content: n.content }
  : { $: "Link", abs: n.abs, target: list(n.target.map(part)) };
const out = [];
for (const line of readFileSync(0, "utf8").split("\n")) {
  if (!line) continue;
  const c = JSON.parse(line);
  const world = list(c.world.map(([place, n]) => ({ $: "Row", place: list(place), node: node(n) })));
  const r = M.resolve(world, list(c.path.map(part)), c.stay);
  if (r.$ === "Stuck") out.push("null");
  else {
    const f = r.found.$ === "Free" ? null : r.found.node;
    out.push(JSON.stringify([plain(r.place), f && f.$, f && f.$ === "File" ? f.content : null]));
  }
}
console.log(out.join("\n"));
