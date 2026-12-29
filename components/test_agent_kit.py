"""Tests for the AI-agent kit. Unzips design/dist/singularity-starter.zip, then checks the kit.
Run after design/_src/make_all.py (or make_agent_kit.py and make_starter.py).
Usage: python3 components/test_agent_kit.py"""
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT / "design" / "dist" / "singularity-starter.zip"
fails, passes = [], 0


def ok(cond, msg):
    global passes
    if cond:
        passes += 1
    else:
        fails.append(msg)


def run_check(kit, page, *flags):
    r = subprocess.run([sys.executable, "-I", str(kit / "singularity" / "check.py"), str(page), *flags], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


if not ZIP.is_file():
    print("FAIL zip not built: run python3 design/_src/make_all.py")
    sys.exit(1)

tmp = tempfile.TemporaryDirectory()
with zipfile.ZipFile(ZIP) as z:
    z.extractall(tmp.name)
kit = Path(tmp.name) / "singularity-starter"

# ---- layout of the zip
for rel in ["AGENTS.md", "CLAUDE.md", ".cursorrules", "index.html", "LICENSE", "LICENSE-DOCS", "README.txt", "VERSION",
            "singularity/tokens.css", "singularity/singularity.css", "singularity/singularity.js", "singularity/components.md",
            "singularity/components.json", "singularity/components-compact.md", "singularity/tokens.md", "singularity/rules.md",
            "singularity/check.py", "singularity/fonts/OFL.txt", "examples/login.html", "examples/settings.html",
            "examples/cards-dialog.html", "examples/page-skeleton.html", "examples/dashboard.html", "singularity/API.md"]:
    ok((kit / rel).is_file(), "missing in zip: " + rel)
agents = (kit / "AGENTS.md").read_text()
ok(len(agents.splitlines()) <= 60, "AGENTS.md has %d lines (max 60)" % len(agents.splitlines()))
ok(agents == (kit / "CLAUDE.md").read_text() == (kit / ".cursorrules").read_text(), "AGENTS.md, CLAUDE.md and .cursorrules differ")
ok((kit / "VERSION").read_text().strip() == re.search(r'S\.version\s*=\s*"([^"]+)"', (kit / "singularity/singularity.js").read_text()).group(1), "VERSION does not match singularity.js")
compact = (kit / "singularity/components-compact.md").read_bytes()
ok(len(compact) <= 12288, "components-compact.md is %d bytes" % len(compact))

# ---- the zip's own index.html is a model page and passes its own checker
code, out = run_check(kit, kit / "index.html")
ok(code == 0 and out.strip().endswith("OK: 0 issues"), "index.html in the zip fails check.py:\n" + out)
idx = (kit / "index.html").read_text()
for need in ("sg-container sg-page", "sg-grid", "sg-col-", "data-theme=", "data-mode=", "sg-btn-group", "sg-field__input", "sg-tabs"):
    ok(need in idx, "index.html misses " + need)
ok(idx.count("<h1") == 1, "index.html needs one h1")

# ---- examples pass, one per theme variety
themes = set()
for f in sorted((kit / "examples").glob("*.html")):
    code, out = run_check(kit, f)
    ok(code == 0 and out.strip().endswith("OK: 0 issues"), "%s fails check.py:\n%s" % (f.name, out))
    m = re.search(r'data-theme="(\w+)" data-mode="(\w+)"', f.read_text())
    themes.add(m.groups())
ok({t for t, _ in themes} == {"accretion", "blue", "aurora"}, "examples do not cover all three themes: %s" % themes)
ok({m for _, m in themes} == {"dark", "light"}, "examples do not cover dark and light")

# ---- components.json
data = json.loads((kit / "singularity/components.json").read_text())
css = (kit / "singularity/singularity.css").read_text()
known = set(re.findall(r"\.(sg-[A-Za-z0-9_-]+)", css))
ok(data["count"] == len(data["components"]) >= 25, "component count is %s" % data["count"])
spec_names = sorted(p.parent.name for p in (ROOT / "components").glob("*/spec.json"))
ok(sorted(c["name"] for c in data["components"]) == spec_names, "components.json and components/*/spec.json list different components")
for c in data["components"]:
    for cls in c["classes"]:
        ok(cls in known, "%s: class %s is not in singularity.css" % (c["name"], cls))
    for key in ("use", "not_for", "root_class", "markup", "js", "keyboard", "accessibility"):
        ok(c.get(key) not in (None, "", []), "%s: empty %s" % (c["name"], key) if c["name"] not in ("layout", "footer", "card", "avatar", "pagination", "tag", "tooltip") or key not in ("keyboard", "accessibility") else "")
    for sn in c["markup"]:
        for cls in re.findall(r'class="([^"]*)"', sn):
            for k in cls.split():
                if k.startswith("sg-"):
                    ok(k in known, "%s markup uses unknown class %s" % (c["name"], k))

spec = importlib.util.spec_from_file_location("kit_check", kit / "singularity" / "check.py")
chk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chk)
assets = chk.Assets(kit / "singularity")
for c in data["components"]:
    for sn in c["markup"]:
        iss, _ = chk.lint(sn, assets, fragment=True)
        iss = [i for i in iss if i["rule"] not in ("open-target", "popover-target", "one-primary")]
        ok(not iss, "%s markup fails check.py: %s" % (c["name"], iss[:2]))

md = (kit / "singularity/components.md").read_text().splitlines()
head = "\n".join(md[:150])
ok("## Cheat sheet" in head, "cheat sheet is not in the first 150 lines")
for c in data["components"]:
    ok(re.search(r"^- \*\*%s\*\*" % re.escape(c["name"]), head, re.M) is not None, "cheat sheet misses %s" % c["name"])

# ---- tokens.md
tokens = (kit / "singularity/tokens.md").read_text()
tcss = (kit / "singularity/tokens.css").read_text()
all_tokens = set(re.findall(r"(--[a-z0-9-]+)\s*:", tcss))
sem = {t for t in all_tokens if not chk.PRIMITIVE.match(t)}
for t in sorted(sem):
    if re.match(r"--text-.+-(size|line|weight)$", t) or t == "--glow-strength":
        continue
    ok("`%s`" % t in tokens, "tokens.md misses semantic token %s" % t)
listed = set(re.findall(r"`(--[a-z0-9-]+)`", tokens))
bad_listed = [t for t in listed if t in all_tokens and chk.PRIMITIVE.match(t)]
ok(set(bad_listed) <= {"--ember-500", "--gray-warm-700", "--blue-500", "--red-400", "--white-100", "--black-a60"}, "tokens.md lists primitive tokens as usable: %s" % bad_listed)
ok("NEVER use primitive tokens" in tokens and "--ember-500" in tokens, "tokens.md misses the primitive tokens rule")
ok("(no description yet)" not in tokens, "tokens.md has tokens without a description")

# ---- leaks: no internal names anywhere in the kit (README.txt is the docs owner's file: its public contact line is not scanned)
LEAK = re.compile("|".join(["atl" + "as", "places " + "central", "places " + "tech", "app" + "le", "piyush", "singularity-ds", "/Us" + "ers/", r"\bsurf" + r"aces?\b", r"[\w.+-]+@[\w-]+\.[\w.]+"]), re.I)
for f in kit.rglob("*"):
    if f.is_file() and f.suffix in (".md", ".json", ".html", ".py", ".txt", ".css", ".js", "") and f.name not in ("LICENSE", "LICENSE-DOCS", "README.txt") and "fonts" not in f.parts:
        for n, line in enumerate(f.read_text(errors="ignore").splitlines(), 1):
            m = LEAK.search(line)
            if m and f.suffix not in (".css", ".js"):
                ok(False, "leak in %s:%d: %s" % (f.relative_to(kit), n, m.group(0)))
r = subprocess.run([sys.executable, str(ROOT / "components" / "check_leaks.py")], capture_output=True, text=True)
ok(r.returncode == 0, "check_leaks.py failed: " + r.stdout[-300:])

# ---- planted faults: each must be caught, by the named rule
def fault(name, rule, page, edit):
    src = (kit / "examples" / page).read_text()
    new = edit(src)
    if new == src:
        fails.append("fault %s did not change the page" % name)
        return
    f = kit / "examples" / ("_fault_%s" % page)
    f.write_text(new)
    code, out = run_check(kit, f, "--json")
    try:
        found = {i["rule"] for i in json.loads(out)["files"][0]["issues"]}
    except Exception:
        found = set()
    ok(code == 1 and rule in found, "check.py missed fault '%s' (expected %s, got %s)" % (name, rule, sorted(found)))
    f.unlink()

rep = lambda a, b, n=1: (lambda s: s.replace(a, b, n))
S, L, C, P = "settings.html", "login.html", "cards-dialog.html", "page-skeleton.html"
fault("no theme", "theme", S, rep(' data-theme="accretion"', ""))
fault("bad mode", "mode", S, rep('data-mode="dark"', 'data-mode="darker"'))
fault("no lang", "lang", S, rep(' lang="en"', ""))
fault("no viewport", "viewport", S, lambda s: re.sub(r"<meta name=\"viewport\"[^>]*>", "", s))
fault("no tokens.css", "include-tokens", S, lambda s: re.sub(r"<link[^>]*tokens.css\">", "", s))
fault("no singularity.css", "include-css", S, lambda s: re.sub(r"<link[^>]*singularity.css\">", "", s))
fault("order", "include-order", S, lambda s: s.replace('<link rel="stylesheet" href="../singularity/tokens.css">\n  <link rel="stylesheet" href="../singularity/singularity.css">', '<link rel="stylesheet" href="../singularity/singularity.css">\n  <link rel="stylesheet" href="../singularity/tokens.css">'))
fault("wrong path", "include-missing", S, rep("../singularity/tokens.css", "singularity/tokens.css"))
fault("no js", "include-js", S, lambda s: s.replace('<script src="../singularity/singularity.js"></script>', ""))
fault("cdn", "external", S, rep("</head>", '<link rel="stylesheet" href="https://cdn.example.com/x.css"></head>'))
fault("unknown class", "unknown-class", S, rep("sg-btn--primary", "sg-btn--primry"))
fault("hex colour", "raw-colour", S, rep('<h1>', '<h1 style="color:#ff0000">'))
fault("rgb in style", "raw-colour", S, rep(".lead {", ".lead { background: rgb(1, 2, 3);"))
fault("colour name", "raw-colour", S, rep(".lead {", ".lead { border: 1px solid red;"))
fault("raw px", "raw-px", S, rep(".lead {", ".lead { padding: 13px;"))
fault("primitive token", "primitive-token", S, rep("var(--text-muted)", "var(--ember-500)"))
fault("primitive gray", "primitive-token", S, rep("var(--text-muted)", "var(--gray-warm-700)"))
fault("unknown token", "unknown-token", S, rep("var(--text-muted)", "var(--text-mutd)"))
fault("unknown token inline", "unknown-token", S, rep("<h1>", '<h1 style="color:var(--nope)">'))
fault("media query", "page-media-query", S, rep("</style>", "@media (min-width: 700px) { .lead { margin: 0; } }</style>"))
fault("two h1", "one-h1", S, rep("</header>\n\n          <form", "</header><h1>Second</h1><form"))
fault("two primary", "one-primary", S, rep('<button type="button" class="sg-btn sg-btn--ghost sg-btn--md"><span class="sg-btn__label">Cancel', '<button type="button" class="sg-btn sg-btn--primary sg-btn--md"><span class="sg-btn__label">Cancel'))
fault("unlabelled field", "unlabelled-field", S, lambda s: re.sub(r'<label class="sg-field__label" for="first">[^<]*</label>', "", s))
fault("real placeholder", "field-placeholder", S, rep('id="first" name="first" placeholder=" "', 'id="first" name="first" placeholder="Jane"'))
fault("icon button name", "unnamed-control", S, rep(' aria-label="Menu"', ""))
fault("modal no title", "modal-anatomy", C, rep('<h2 class="sg-modal__title">New project</h2>', ""))
fault("modal no close", "modal-close", C, lambda s: re.sub(r'<button type="button" class="sg-btn sg-btn--ghost sg-btn--icon sg-modal__close"[^>]*>.*?</button>', "", s, flags=re.S))
fault("modal not hidden", "overlay-not-hidden", C, rep('id="m-new" hidden', 'id="m-new"'))
fault("dialog with field", "dialog-form", S, rep('<p class="sg-dialog__desc">', '<input class="sg-field__input" aria-label="x" placeholder=" "><p class="sg-dialog__desc">'))
fault("dialog 3 buttons", "dialog-actions", S, rep('<div class="sg-dialog__actions">', '<div class="sg-dialog__actions"><button type="button" class="sg-btn sg-btn--ghost">Later</button>'))
fault("open target", "open-target", S, rep('data-sg-open="dlg-delete"', 'data-sg-open="dlg-nothing"'))
fault("no trigger", "overlay-no-trigger", S, rep('data-sg-open="dlg-delete"', ""))
fault("primary first", "button-order", C, lambda s: s.replace('<button type="button" class="sg-btn sg-btn--secondary" data-sg-close>Cancel</button>\n        <button type="button" class="sg-btn sg-btn--primary" data-sg-close id="create-project">Create project</button>', '<button type="button" class="sg-btn sg-btn--primary" data-sg-close id="create-project">Create project</button>\n        <button type="button" class="sg-btn sg-btn--secondary" data-sg-close>Cancel</button>'))
fault("no container", "layout-container", P, rep("sg-container", "container"))
fault("no grid", "layout-grid", P, rep('<div class="sg-grid">', '<div class="grid-x">'))
fault("grid child no span", "layout-span", P, rep('<div class="sg-col-full">', "<div>"))
fault("nested container", "layout-nested-container", P, rep('<div class="sg-col-full">', '<div class="sg-col-full"><div class="sg-container">', 1))
fault("nav needs sg-page", "layout-page", P, rep("sg-container sg-page", "sg-container"))
fault("no main", "main", P, rep("<main", "<div").__call__ if False else (lambda s: s.replace("<main", "<div").replace("</main>", "</div>")))
fault("nested card", "nested-card", P, rep("</main>", '<div class="sg-card"><div class="sg-card"></div></div></main>'))
fault("inline handler", "inline-handler", S, rep('<button type="button" class="sg-btn sg-btn--danger', '<button onclick="go()" type="button" class="sg-btn sg-btn--danger'))
fault("display none", "hidden-attr", S, rep("<h1>", '<h1 style="display:none">'))
fault("hidden false", "hidden-false", C, rep('id="m-new" hidden', 'id="m-new" hidden="false"'))
fault("unknown api", "unknown-api", S, rep("Singularity.toast(", "Singularity.toastt("))
fault("unknown data attr", "unknown-data-attr", S, rep('data-sg-open="dlg-delete"', 'data-sg-opn="dlg-delete"'))
fault("two variants", "button-variant", S, rep("sg-btn sg-btn--primary", "sg-btn sg-btn--primary sg-btn--ghost"))
fault("no alt", "img-alt", S, rep("</main>", '<img src="x.png"></main>'))
fault("duplicate id", "duplicate-id", S, rep('id="last"', 'id="first"'))
fault("tabs mismatch", "tabs-panels", P, rep("</main>", '<div class="sg-tabs"><div class="sg-tabs__list"><button type="button" class="sg-tabs__tab" aria-selected="true">A</button><button type="button" class="sg-tabs__tab" aria-selected="false">B</button></div><div class="sg-tabs__panel">A</div></div></main>'))
fault("raw z-index", "raw-z-index", S, rep(".lead {", ".lead { z-index: 99;"))

# ---- checker messages and the newer rules
def issues_of(src, name="_probe.html"):
    f = kit / "examples" / name
    f.write_text(src)
    code, out = run_check(kit, f, "--json")
    f.unlink()
    return json.loads(out)["files"][0]["issues"]

base = (kit / "examples" / P).read_text()
add = lambda frag: base.replace("</main>", frag + "</main>")
iss = issues_of(add('<div class="sg-card"><div class="sg-card"></div></div>'))
ok(any(i["rule"] == "nested-card" and "divider or sg-stack" in i["fix"] for i in iss), "nested-card fix text should say 'divider or sg-stack'")
rules_md = (kit / "singularity/rules.md").read_text()
ok("divider or `sg-stack`" in rules_md, "rules.md nested card text changed")
iss = issues_of(base.replace("</style>", ".x { background: HSL(10, 20%, 30%); width: 13PX; }</style>") if "</style>" in base else base.replace("</head>", "<style>.x { background: HSL(10, 20%, 30%); width: 13PX; }</style></head>"))
ok(any(i["rule"] == "raw-colour" and "HSL(10, 20%, 30%)" in i["message"] for i in iss), "uppercase HSL( not caught with its value: %s" % iss)
ok(any(i["rule"] == "raw-px" and "13px" in i["message"] for i in iss), "uppercase PX not caught")
iss = issues_of(base.replace("</head>", "<style>.x { color: rgb(1, 2, 3); }</style></head>"))
ok(any("rgb(1, 2, 3)" in i["message"] for i in iss), "the message should show the colour value")
for attr in ('fill="#ff0000"', 'stroke="red"', 'fill="rgb(1,2,3)"'):
    iss = issues_of(add('<svg class="sg-icon" viewBox="0 0 16 16" aria-hidden="true"><path d="M1 1h4" %s/></svg>' % attr))
    ok(any(i["rule"] == "raw-colour" for i in iss), "svg %s not caught" % attr)
iss = issues_of(add('<svg class="sg-icon" viewBox="0 0 16 16" aria-hidden="true"><path d="M1 1h4" fill="none" stroke="currentColor"/></svg>'))
ok(not any(i["rule"] == "raw-colour" for i in iss), "fill none / currentColor must pass")
iss = issues_of(add('<img src="https://example.com/a.png" alt="">'))
ok(any(i["rule"] == "external" for i in iss), "https img src not flagged")
iss = issues_of(add('<span class="sg-visually-hidden">x</span>'))
ok(any(i["rule"] == "unknown-class" and "sg-sr-only" in i["fix"] for i in iss), "sg-visually-hidden should suggest sg-sr-only: %s" % iss)
iss = issues_of(add('<button type="button" class="sg-btn sg-btn--primry"><span class="sg-btn__label">x</span></button>'))
ok(any(i["rule"] == "unknown-class" and "sg-btn--primary" in i["fix"] for i in iss), "closest class not suggested")

# ---- one prompt, one gap list, one read order, one version
sys.path.insert(0, str(ROOT / "design" / "_src"))
import docs_copy
flat = lambda t: re.sub(r"\s+", " ", t.replace("> ", "")).strip()
txt = flat((kit / "README.txt").read_text())
ok(flat(docs_copy.PROMPT) in txt, "README.txt does not hold the published prompt")
ok(flat(docs_copy.PROMPT) in flat((ROOT / "README.md").read_text()), "README.md does not hold the published prompt")
site = (ROOT / "design" / "index.html").read_text()
import html as _h
ok(site.count(_h.escape(docs_copy.PROMPT)) >= 2, "the docs site must show the prompt on Introduction and Build with AI")
ok("tell me in one sentence, then build it simply from tokens and mark it as a gap" in docs_copy.PROMPT, "prompt gap wording")
ok("instead of making it up" not in docs_copy.PROMPT, "old prompt wording")
for name, text in (("AGENTS.md", agents), ("components.md", "\n".join(md)), ("rules.md", rules_md), ("README.md", (ROOT / "README.md").read_text()), ("README.txt", (kit / "README.txt").read_text())):
    ok(docs_copy.NOT_YET in flat(text), "%s does not hold the one list of gaps" % name)
ok(docs_copy.NOT_YET in flat((ROOT / "design/index.html").read_text()), "docs site does not hold the list of gaps")
for g in docs_copy.GAPS:
    slug = "sg-" + re.sub(r"[^a-z]+", "", g.split(" or ")[0].replace("link style", "link"))
    ok(not any(c == slug or c.startswith(slug + "__") or c.startswith(slug + "--") for c in known), "gap '%s' exists as %s: remove it from the list" % (g, slug))
ok("date picker" not in " ".join(docs_copy.GAPS) and "date range" in docs_copy.GAPS, "date picker exists; only date range is a gap")
for f in (ROOT / "skills/singularity/SKILL.md", ROOT / "packages/scripts/skill-template/SKILL.md", ROOT / "packages/cli/skill/SKILL.md"):
    t = f.read_text()
    gap = next(l for l in t.splitlines() if "**Gap**" in l)
    ok("date picker" not in gap, "%s lists date picker as a gap" % f.name)
    if "reference/catalog.md" in t and "talk to the design-system owner" in t:
        ok("Downloader mode" in t, "%s has no downloader mode" % f.name)
for ordered, label in ((docs_copy.PROMPT, "prompt"), (agents, "AGENTS.md")):
    pos = [ordered.find(k) for k in ("rules.md", "components.md", "tokens.md")]
    ok(all(x >= 0 for x in pos) and pos == sorted(pos), "%s read order is not rules, components, tokens" % label)
ok("the section of every component you use" in agents and "first 150 lines" not in agents, "AGENTS.md components.md instruction")
ok("folder containing AGENTS.md" in agents and "unzip root" not in agents, "AGENTS.md folder wording")
ok("dashboard" in agents, "AGENTS.md does not list the dashboard example")
ok(len(txt) and len((kit / "README.txt").read_text().splitlines()) <= 35, "README.txt is longer than 35 lines")
for word in ("python3 --version", "looks styled", "IN the singularity-starter folder", "AI agent =", "token ", "gap "):
    ok(word in (kit / "README.txt").read_text(), "README.txt misses: " + word)
ok((ROOT / "VERSION").read_text().strip() == (kit / "VERSION").read_text().strip(), "zip VERSION differs from the VERSION file")
ok(re.search(r"Singularity starter %s" % re.escape(docs_copy.VERSION), (kit / "README.txt").read_text()) is not None, "README.txt version")

# ---- components.md contents list points at real lines
cm = md
ok(cm[int(re.search(r"Cheat sheet: line (\d+)", "\n".join(cm)).group(1)) - 1].startswith("## Cheat sheet"), "contents: cheat sheet line is wrong")
for c in data["components"]:
    m = re.search(r"^- %s: markup line (\d+), details line (\d+)" % re.escape(c["name"]), "\n".join(cm), re.M)
    ok(m is not None, "contents list misses " + c["name"])
    if m:
        ok(cm[int(m.group(1)) - 1] == "### " + c["title"] and cm[int(m.group(2)) - 1] == "### " + c["title"], "contents line numbers for %s do not point at its heading" % c["name"])
ok("sg-sidenav-layout" in "\n".join(cm) and 'aria-label="Maya Chen"' in "\n".join(cm), "components.md has no app shell example")
ok("sg-sr-only" in rules_md and "--focus-ring" in rules_md and "hidden `<input" in rules_md and "destructive dialog" in rules_md and "flex row of your own class" in rules_md, "rules.md misses a new rule")
ex = (kit / "examples" / "dashboard.html").read_text()
ok("sg-sidenav-layout" in ex and "sg-avatar" in ex, "dashboard example misses the app shell")

# ---- gap marker is accepted, and reported
src = (kit / "examples" / P).read_text().replace("</main>", "<!-- singularity-gap: data-table --><div class=\"data-table\">Rows</div></main>")
g = kit / "examples" / "_gap.html"
g.write_text(src)
code, out = run_check(kit, g)
ok(code == 0 and "gap marked: data-table" in out, "gap marker not accepted: " + out)
g.unlink()

# ---- command line
code, out = run_check(kit, kit / "examples" / "login.html", "--json")
ok(code == 0 and json.loads(out)["ok"] is True, "--json output wrong")
code, out = run_check(kit, kit / "examples" / "nope.html")
ok(code == 2, "missing file should exit 2")

for f in fails:
    if f:
        print("FAIL", f)
print("%d agent-kit checks pass, %d fail" % (passes, len([f for f in fails if f])))
tmp.cleanup()
sys.exit(1 if any(fails) else 0)
