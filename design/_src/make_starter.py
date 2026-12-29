import pathlib, zipfile, json, textwrap, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from docs_copy import PROMPT, VERSION, SITE, EMAIL, NOT_YET
ROOT = pathlib.Path(__file__).resolve().parents[2]
DIST = ROOT / "design" / "dist"
OUT = DIST / "singularity-starter.zip"
TOP = "singularity-starter"
SPEC = lambda n, i=0: json.loads((ROOT / "components" / n / "spec.json").read_text())["examples"][i]["html"]

README = """Singularity starter __VERSION__ (draft: the API may change before 1.0)
A small design system in plain HTML, CSS and JS. Free. Code under MIT, docs under CC BY 4.0. No install.

1. TRY IT   Unzip, open the singularity-starter folder, double-click index.html.
   If the page looks styled, it works.
2. USE IT   Copy the "singularity" folder next to your page. Then add
   in <head>:       <link rel="stylesheet" href="singularity/tokens.css">
                    <link rel="stylesheet" href="singularity/singularity.css">
   end of <body>:   <script src="singularity/singularity.js"></script>
   on <html>:       data-theme="accretion" (or blue, aurora)  data-mode="dark" (or light)
3. BUILD WITH AN AI AGENT
   AI agent = a coding assistant: Claude Code, Cursor, Copilot, Codex or ChatGPT.
   Open it IN the singularity-starter folder (the one with AGENTS.md), then paste:
   __PROMPT__

WORDS
   token  A named value such as --space-16, used instead of a raw colour or size.
__GAPLINE__
   check  singularity/check.py needs python3 (python3 --version). Optional.

Licence: code MIT (LICENSE), docs and .md files CC BY 4.0 (LICENSE-DOCS). Font Instrument Sans: SIL OFL (singularity/fonts/OFL.txt).
Site: __SITE__   Need help adopting it? __EMAIL__
"""

INDEX = """<!doctype html>
<html lang="en" data-theme="accretion" data-mode="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Singularity starter</title>
  <link rel="stylesheet" href="singularity/tokens.css">
  <link rel="stylesheet" href="singularity/singularity.css">
  <style>
    h1 { margin: 0 0 var(--space-12); font-size: var(--text-heading-1-size); line-height: var(--text-heading-1-line); font-weight: var(--text-heading-1-weight); letter-spacing: -0.03em; }
    .lead { margin: 0; color: var(--text-muted); }
  </style>
</head>
<body>
  <a class="sg-skip" href="#main">Skip to content</a>
  <main class="sg-container sg-page" id="main">
    <div class="sg-grid">
      <div class="sg-col-full">
        <div class="sg-readable sg-stack sg-stack--section">
          <header>
            <h1>Singularity starter</h1>
            <p class="lead">If this page looks styled, the files are linked correctly. Edit this file to build your page.</p>
          </header>

          <div class="sg-btn-group">
            <button type="button" class="sg-btn sg-btn--primary" id="save"><span class="sg-btn__label">Save changes</span></button>
            <button type="button" class="sg-btn sg-btn--secondary"><span class="sg-btn__label">Cancel</span></button>
            <button type="button" class="sg-btn sg-btn--ghost" id="mode"><span class="sg-btn__label">Switch light or dark</span></button>
          </div>

          <div class="sg-field">
            <div class="sg-field__control"><input class="sg-field__input" id="name" name="name" placeholder=" " autocomplete="off"><label class="sg-field__label" for="name">Your name</label></div>
            <div class="sg-field__foot"><p class="sg-field__help">Every field has a label.</p></div>
          </div>

          <div class="sg-tabs">
            <div class="sg-tabs__list" aria-label="Sections">
              <button type="button" class="sg-tabs__tab" aria-selected="true">Start</button>
              <button type="button" class="sg-tabs__tab" aria-selected="false">Next</button>
            </div>
            <div class="sg-tabs__panel">Copy the markup of any component from singularity/components.md.</div>
            <div class="sg-tabs__panel" hidden>Open an AI agent in this folder and paste the prompt from README.txt.</div>
          </div>
        </div>
      </div>
    </div>
  </main>

  <script src="singularity/singularity.js"></script>
  <script>
    document.getElementById("mode").addEventListener("click", function () {
      var h = document.documentElement;
      h.setAttribute("data-mode", h.getAttribute("data-mode") === "dark" ? "light" : "dark");
    });
    document.getElementById("save").addEventListener("click", function () {
      Singularity.toast({ kind: "success", title: "Saved" });
    });
  </script>
</body>
</html>
"""

def build():
    files = {
        "README.txt": README.replace("__PROMPT__", "\n   ".join(textwrap.wrap(PROMPT, 72))).replace("__VERSION__", VERSION).replace("__GAPLINE__", textwrap.fill("gap    Something not built yet: " + NOT_YET + ".", 78, initial_indent="   ", subsequent_indent="          ")).replace("__SITE__", SITE).replace("__EMAIL__", EMAIL),
        "LICENSE": (ROOT / "LICENSE").read_text(),
        "LICENSE-DOCS": (ROOT / "LICENSE-DOCS").read_text(),
        "index.html": INDEX,
    }
    blobs = {f"singularity/{n}": (DIST / n).read_bytes() for n in ("tokens.css", "singularity.css", "singularity.js", "API.md")}
    for f in sorted((DIST / "fonts").iterdir()):
        blobs[f"singularity/fonts/{f.name}"] = f.read_bytes()
    kit = ROOT / "design" / "starter-kit" / "build"
    if not (kit / "AGENTS.md").is_file():
        raise SystemExit("make_starter: design/starter-kit/build is missing; run design/_src/make_agent_kit.py first")
    for f in sorted(kit.rglob("*")):
        rel = f.relative_to(kit).as_posix()
        if f.is_file() and rel not in files and rel not in blobs:
            blobs[rel] = f.read_bytes()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in {**{k: v.encode() for k, v in files.items()}, **blobs}.items():
            zi = zipfile.ZipInfo(f"{TOP}/{name}", date_time=(2026, 1, 1, 0, 0, 0))
            zi.external_attr = 0o644 << 16
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data)
    print(f"ok   starter zip {OUT.name} {OUT.stat().st_size // 1024} KB, {len(files) + len(blobs)} files")

if __name__ == "__main__":
    build()
