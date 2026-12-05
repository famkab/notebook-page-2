// Runs axe-core (WCAG 2.1 A and AA) on every built page, in day and night mode.
// Serious and critical findings fail the check; moderate and minor ones are listed as warnings.
// Usage: node tools/check-a11y.mjs [site folder, default _site]   (uses Chrome; set CHROME_PATH to point at it if needed)
import { createServer } from "node:http";
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { join, extname } from "node:path";
import { createRequire } from "node:module";
import { chromium } from "playwright-core";

const root = process.argv[2] || "_site";
const axeSource = readFileSync(createRequire(import.meta.url).resolve("axe-core/axe.min.js"), "utf8");
const types = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2", ".txt": "text/plain" };
const server = createServer((req, res) => {
  let p = decodeURIComponent(req.url.split("?")[0]);
  if (p.endsWith("/")) p += "index.html";
  const file = join(root, p);
  if (!existsSync(file)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": types[extname(file)] || "application/octet-stream" });
  res.end(readFileSync(file));
}).listen(0);
const base = `http://localhost:${server.address().port}/`;
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : { channel: "chrome" });
const pages = readdirSync(root).filter((f) => f.endsWith(".html")).sort();
const failures = [], warnings = [];
for (const theme of ["light", "dark"]) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, reducedMotion: "reduce" });
  await ctx.addInitScript((t) => { try { localStorage.setItem("fa-theme", t); } catch (e) {} }, theme);
  const page = await ctx.newPage();
  for (const file of pages) {
    await page.goto(base + file, { waitUntil: "load" });
    await page.addScriptTag({ content: axeSource });
    const result = await page.evaluate(() => window.axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"] } }));
    for (const v of result.violations) {
      const line = `${file} (${theme}): ${v.id} [${v.impact}] ${v.help} — ${v.nodes.length} element(s), e.g. ${v.nodes[0].target.join(" ")}`;
      (["serious", "critical"].includes(v.impact) ? failures : warnings).push(line);
    }
  }
  await ctx.close();
}
await browser.close(); server.close();
if (warnings.length) console.log(`Accessibility warnings (${warnings.length}):\n` + warnings.map((w) => "  " + w).join("\n"));
if (failures.length) { console.error(`Accessibility check: ${failures.length} serious or critical finding(s)\n` + failures.map((f) => "  " + f).join("\n")); process.exit(1); }
console.log(`Accessibility check: no serious or critical findings across ${pages.length} pages in day and night mode.`);
