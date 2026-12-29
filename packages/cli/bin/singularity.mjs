#!/usr/bin/env node
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

const here = dirname(fileURLToPath(import.meta.url));
const skillSrc = join(here, "..", "skill");
const args = process.argv.slice(2);
const cmd = args[0];
const flag = (n) => args.includes(`--${n}`);
const opt = (n) => {
  const i = args.indexOf(`--${n}`);
  return i > -1 ? args[i + 1] : undefined;
};

function usage() {
  console.log(`singularity <command>

  init [--framework vue|css] [--no-install] [--skill-only] [--dir <project>]
      Install the Singularity packages and copy the AI skill to .claude/skills/singularity.
  skill [--dir <project>]
      Update only the skill.
  check [paths...] [--json]
      Report raw colours, raw px values, unknown sg- classes and unknown tokens in .vue, .css and .html files.
      Exits 1 when it finds anything.`);
}

function detectFramework(dir) {
  try {
    const pkg = JSON.parse(readFileSync(join(dir, "package.json"), "utf8"));
    const deps = { ...pkg.dependencies, ...pkg.devDependencies };
    if (deps.vue) return "vue";
  } catch {}
  return "css";
}

function installSkill(dir) {
  const dest = join(dir, ".claude", "skills", "singularity");
  if (existsSync(dest)) rmSync(dest, { recursive: true });
  mkdirSync(dirname(dest), { recursive: true });
  cpSync(skillSrc, dest, { recursive: true });
  console.log(`skill: ${dest}`);
}


function walk(p, out) {
  const st = statSync(p);
  if (st.isDirectory()) {
    for (const f of readdirSync(p)) {
      if (["node_modules", "dist", ".git", ".claude", "playground"].includes(f)) continue;
      walk(join(p, f), out);
    }
  } else if (/\.(vue|css|html|scss)$/.test(p)) out.push(p);
  return out;
}

function loadSystem(dir) {
  const find = (rel) => {
    for (let d = dir; ; d = dirname(d)) {
      const f = join(d, "node_modules", rel);
      if (existsSync(f)) return readFileSync(f, "utf8");
      if (dirname(d) === d) return "";
    }
  };
  const css = find("@singularity-ds/css/singularity.css");
  const tokens = find("@singularity-ds/tokens/tokens.css");
  return {
    classes: new Set(css.match(/\.sg-[a-z0-9_-]+/g)?.map((c) => c.slice(1)) ?? []),
    tokens: new Set(tokens.match(/--[a-z0-9-]+(?=:)/g) ?? []),
    loaded: !!css && !!tokens,
  };
}

function runCheck() {
  const paths = args.slice(1).filter((a) => !a.startsWith("--"));
  const files = (paths.length ? paths : ["."]).flatMap((p) => walk(resolve(p), []));
  const sys = loadSystem(process.cwd());
  if (!sys.loaded) { console.error("Install @singularity-ds/css and @singularity-ds/tokens first (npx @singularity-ds/cli init)."); process.exit(2); }
  const found = [];
  const add = (file, line, rule, text) => found.push({ file: file.replace(process.cwd() + "/", ""), line, rule, text: text.trim().slice(0, 120) });
  for (const file of files) {
    const text = readFileSync(file, "utf8");
    const local = new Set(text.match(/--[a-z0-9-]+(?=\s*:)/g) ?? []);
    let inStyle = file.endsWith(".css") || file.endsWith(".scss");
    text.split("\n").forEach((raw, i) => {
      const line = raw;
      if (/<style/.test(line)) inStyle = true;
      if (/<\/style>/.test(line)) { inStyle = false; return; }
      const decl = inStyle || /style\s*=/.test(line) || /\b(fill|stroke|color)\s*=\s*"#/.test(line);
      if (decl && !/^\s*@media/.test(line)) {
        if (/(#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\()/.test(line) && /[:=]/.test(line) && !/currentColor/.test(line.replace(/#[0-9a-f]{3,8}/gi, "#"))) add(file, i + 1, "raw-colour", line);
        const px = [...line.matchAll(/(?<![\w.-])(\d+(?:\.\d+)?)px\b/g)].filter((m) => !["0", "1", "2"].includes(m[1]));
        if (px.length && !/@media|@container/.test(line)) add(file, i + 1, "raw-px", line);
      }
      for (const m of line.matchAll(/(?<![\w-])(sg-[a-z0-9_-]+)/g)) {
        if (/^sg-[a-z]+-[0-9a-f]{6,}$/.test(m[1]) || m[1].endsWith("-")) continue;
        if (!sys.classes.has(m[1]) && !/^sg-(dp|ex|tooltip-live)/.test(m[1]) && !/["'`\/]sg-/.test(line.slice(Math.max(0, m.index - 1), m.index))) add(file, i + 1, "unknown-class", m[1]);
      }
      for (const m of line.matchAll(/var\((--[a-z0-9-]+)/g)) {
        if (!sys.tokens.has(m[1]) && !local.has(m[1]) && !m[1].startsWith("--sg-")) add(file, i + 1, "unknown-token", m[1]);
      }
    });
  }
  if (flag("json")) console.log(JSON.stringify(found, null, 1));
  else {
    for (const f of found) console.log(`${f.file}:${f.line}  ${f.rule}  ${f.text}`);
    console.log(found.length ? `\n${found.length} finding(s) in ${files.length} file(s).` : `Clean: ${files.length} file(s) checked for raw colours, raw px, unknown sg- classes and unknown tokens. This does not check accessibility or behaviour.`);
  }
  process.exit(found.length ? 1 : 0);
}

if (!cmd || cmd === "--help" || cmd === "-h") {
  usage();
  process.exit(cmd ? 0 : 1);
}
const dir = resolve(opt("dir") ?? process.cwd());

if (cmd === "skill") {
  installSkill(dir);
  process.exit(0);
}

if (cmd === "check") runCheck();

if (cmd === "init") {
  const framework = opt("framework") ?? detectFramework(dir);
  if (!["vue", "css"].includes(framework)) {
    console.error(`Unknown framework "${framework}". Use vue or css.`);
    process.exit(1);
  }
  if (!flag("skill-only") && !flag("no-install")) {
    const pkgs = framework === "vue" ? ["@singularity-ds/vue"] : ["@singularity-ds/css", "@singularity-ds/tokens"];
    console.log(`npm install ${pkgs.join(" ")}`);
    const r = spawnSync("npm", ["install", ...pkgs], { cwd: dir, stdio: "inherit" });
    if (r.status !== 0) {
      console.error("npm install failed; the skill was not installed.");
      process.exit(r.status ?? 1);
    }
  }
  installSkill(dir);
  console.log(
    framework === "vue"
      ? `\nNext, in your entry file:\n  import "@singularity-ds/vue/styles.css";\n  import { SgButton } from "@singularity-ds/vue";\nSet data-theme="accretion" and data-mode="dark" on <html>.`
      : `\nNext, in your page:\n  <link rel="stylesheet" href="node_modules/@singularity-ds/tokens/tokens.css">\n  <link rel="stylesheet" href="node_modules/@singularity-ds/css/singularity.css">\n  <script src="node_modules/@singularity-ds/css/singularity.js"></script>`,
  );
  process.exit(0);
}
usage();
process.exit(1);
