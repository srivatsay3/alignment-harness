// Reads one JSON case for each line and prints the lists of `Q.encode` and the verdict of `Q.answer` for them.
// usage: node check_guard.mjs WIRE.mjs < cases
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
const M = (await import(pathToFileURL(process.argv[2]).href)).default;
const list = (xs) => xs.reduceRight((tail, head) => ({ $: "Con", head, tail }), { $: "Nil" });
const plain = (l) => { const out = []; for (; l.$ === "Con"; l = l.tail) out.push(l.head); return out; };
const parts = (p) => list(p.map((n) => (n < 0 ? { $: "Up" } : { $: "Name", n })));
const KIND = { secret: "Secret", protected: "Protected", control: "Control" };
const node = (n) => n === "F" ? { $: "Folder" } : typeof n === "number" ? { $: "File", content: n } : { $: "Link", abs: n[0], target: parts(n[1]) };
const act = (a) => a[0] === "write" ? { $: "DoWrite", path: parts(a[1]), content: a[2] } : a[0] === "copy" ? { $: "DoCopy", src: parts(a[1]), dst: parts(a[2]) }
  : a[0] === "move" ? { $: "DoMove", src: parts(a[1]), dst: parts(a[2]) } : { $: { read: "DoRead", list: "DoList", delete: "DoDelete" }[a[0]], path: parts(a[1]) };
const out = [];
for (const line of readFileSync(0, "utf8").split("\n")) {
  if (!line) continue;
  const c = JSON.parse(line);
  const lists = M.encode(list(c.world.map(([p, n]) => ({ $: "Row", place: list(p), node: node(n) }))),
    list(c.policy.map(([k, p]) => ({ $: "Rule", kind: { $: KIND[k] }, place: list(p) }))), act(c.action));
  out.push(JSON.stringify([plain(lists).map(plain), M.answer(lists)]));
}
console.log(out.join("\n"));
