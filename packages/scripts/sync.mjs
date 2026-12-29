// Copies the built docs-site assets into the packages. Source of truth stays in
// components/*, tokens/*; run `python3 components/build.py` first when those change.
import { cpSync, mkdirSync, readdirSync, copyFileSync, rmSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const dist = join(root, "design", "dist");
const tokens = join(root, "packages", "tokens");
const css = join(root, "packages", "css");

copyFileSync(join(dist, "tokens.css"), join(tokens, "tokens.css"));
copyFileSync(join(root, "tokens", "tokens.json"), join(tokens, "tokens.json"));
copyFileSync(join(dist, "singularity.css"), join(css, "singularity.css"));
copyFileSync(join(dist, "singularity.js"), join(css, "singularity.js"));

rmSync(join(css, "fonts"), { recursive: true, force: true });
cpSync(join(dist, "fonts"), join(css, "fonts"), { recursive: true });
rmSync(join(css, "components"), { recursive: true, force: true });
mkdirSync(join(css, "components"), { recursive: true });
const skip = new Set(["singularity.css", "tokens.css", "home.css", "site.css", "show.css", "viewer.css"]);
for (const f of readdirSync(dist)) {
  if (f.endsWith(".css") && !skip.has(f)) copyFileSync(join(dist, f), join(css, "components", f));
}
console.log("synced tokens + css packages");
