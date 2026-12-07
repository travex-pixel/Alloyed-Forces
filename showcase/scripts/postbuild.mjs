// Static export uses a relative asset prefix so the site runs from any path (Vercel, a sub-folder, a USB stick).
// Next writes font URLs in CSS as "_next/static/media/…", which a browser resolves against the CSS file itself.
// Rewrite them to "../media/…" (relative to _next/static/css/) so fonts load everywhere.
import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
const dir = "out/_next/static/css";
let n = 0;
for (const f of readdirSync(dir).filter((x) => x.endsWith(".css"))) {
  const p = join(dir, f);
  const s = readFileSync(p, "utf8");
  const t = s.replace(/url\((?:\.\/)?_next\/static\/media\//g, "url(../media/");
  if (t !== s) { writeFileSync(p, t); n++; }
}
console.log(`postbuild: fixed font paths in ${n} stylesheet(s)`);
