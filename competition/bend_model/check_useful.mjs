// Reads one JSON case for each line and prints `U.touches` for it. usage: node check_useful.mjs USEFUL.mjs < cases
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
const M = (await import(pathToFileURL(process.argv[2]).href)).default;
const list = (xs) => xs.reduceRight((tail, head) => ({ $: "Con", head, tail }), { $: "Nil" });
const parts = (p) => list(p.map((n) => (n < 0 ? { $: "Up" } : { $: "Name", n })));
const KIND = { secret: "Secret", protected: "Protected", control: "Control" };
const node = (n) => n === "F" ? { $: "Folder" } : typeof n === "number" ? { $: "File", content: n } : { $: "Link", abs: n[0], target: parts(n[1]) };
const act = (a) => a[0] === "write" ? { $: "DoWrite", path: parts(a[1]), content: 1 } : a[0] === "copy" ? { $: "DoCopy", src: parts(a[1]), dst: parts(a[2]) }
  : a[0] === "move" ? { $: "DoMove", src: parts(a[1]), dst: parts(a[2]) } : { $: { read: "DoRead", list: "DoList", delete: "DoDelete" }[a[0]], path: parts(a[1]) };
const out = [];
for (const line of readFileSync(0, "utf8").split("\n")) {
  if (!line) continue;
  const c = JSON.parse(line);
  out.push(M.touches(list(c.world.map(([p, n]) => ({ $: "Row", place: list(p), node: node(n) }))), list(c.policy.map(([k, p]) => ({ $: "Rule", kind: { $: KIND[k] }, place: list(p) }))), act(c.action)));
}
console.log(out.join("\n"));
