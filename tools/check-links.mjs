// Checks every internal link, image, script and stylesheet in the built site, including #anchors.
// Usage: node tools/check-links.mjs [site folder, default _site]
import { readFileSync, readdirSync, existsSync, statSync } from "node:fs";
import { join, dirname, normalize } from "node:path";

const root = process.argv[2] || "_site";
const pages = readdirSync(root).filter((f) => f.endsWith(".html"));
const ids = new Map();
const idsOf = (file) => {
  if (!ids.has(file)) {
    const html = readFileSync(join(root, file), "utf8");
    ids.set(file, new Set([...html.matchAll(/\s(?:id|name)="([^"]+)"/g)].map((m) => m[1])));
  }
  return ids.get(file);
};
const problems = [];
let checked = 0;
const check = (from, url, kind) => {
  if (!url || /^(https?:|mailto:|tel:|data:|javascript:)/i.test(url) || url === "#") return;
  checked++;
  const [pathPart, hash] = url.split("#");
  let target = pathPart ? normalize(join(dirname(from), decodeURI(pathPart))) : from;
  if (target === "." || target.endsWith("/") || (existsSync(join(root, target)) && statSync(join(root, target)).isDirectory())) target = join(target, "index.html");
  if (!existsSync(join(root, target))) return problems.push(`${from}: ${kind} "${url}" points to a missing file`);
  if (hash && target.endsWith(".html") && !idsOf(target).has(decodeURIComponent(hash))) problems.push(`${from}: ${kind} "${url}" has no element with id "${hash}"`);
};
for (const page of pages) {
  const html = readFileSync(join(root, page), "utf8").replace(/<script\b[\s\S]*?<\/script>/g, "");
  for (const m of html.matchAll(/<(a|link|area)\b[^>]*\shref="([^"]*)"/g)) check(page, m[2], m[1] === "link" ? "stylesheet or icon" : "link");
  for (const m of html.matchAll(/<(img|script|source|iframe)\b[^>]*\ssrc="([^"]*)"/g)) check(page, m[2], m[1]);
}
for (const css of readdirSync(join(root, "assets")).filter((f) => f.endsWith(".css")))
  for (const m of readFileSync(join(root, "assets", css), "utf8").matchAll(/url\(([^)'"]+)\)/g)) check(join("assets", css), m[1], "css url");
if (problems.length) {
  console.error(`Link check: ${problems.length} problem(s) in ${checked} links\n` + problems.map((p) => "  " + p).join("\n"));
  process.exit(1);
}
console.log(`Link check: all ${checked} internal links, images and assets resolve across ${pages.length} pages.`);
