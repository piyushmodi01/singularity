import re, pathlib
_R = pathlib.Path(__file__).resolve().parents[2]
VERSION = (_R / "VERSION").read_text().strip()
SITE = "https://piyushmodi.com/singularity/"
ZIP_URL = SITE + "dist/singularity-starter.zip"
EMAIL = "piyushmodi01@gmail.com"
STATUS_LINE = f"Free to use. Code under MIT, docs under CC BY 4.0. Version {VERSION} (draft)."
HELP_LINE = "Need help adopting Singularity in your product or team? Get in touch: piyushmodi.com or " + EMAIL + "."
PROMPT = ("I'm using the Singularity design system in this folder. Read AGENTS.md first, then singularity/rules.md, "
          "singularity/components.md and singularity/tokens.md. Build [describe the page, e.g. a login form] using the "
          "[accretion | blue | aurora] theme, in [dark | light] mode. Use only Singularity components and tokens from those "
          "files: do not invent classes and do not use hard-coded colours or sizes. If something I ask for is not in the "
          "catalogue, tell me in one sentence, then build it simply from tokens and mark it as a gap. When done, run "
          "python3 singularity/check.py <your file>.html and fix everything it reports.")
GAPS = ["table", "chart", "progress", "combobox", "stepper", "link style", "file upload", "tree", "carousel",
        "date range", "time picker", "drag and drop", "pricing or featured card"]
NOT_YET = ", ".join(GAPS)
GAP_MARK = "<!-- singularity-gap: name -->"
ONE_COMMAND = (f"curl -LO {ZIP_URL}\n"
               "unzip singularity-starter.zip && cd singularity-starter\n"
               "# open your AI agent here and paste the prompt")
GLOSSARY = [
    ("AI agent", "A coding assistant such as Claude Code, Cursor, Copilot, Codex or ChatGPT."),
    ("Token", "A named value, like --space-16, that you use instead of a raw colour or number."),
    ("Gap", "Something Singularity does not have yet. The agent builds it simply from tokens and marks it."),
    ("Theme", "A set of colours: accretion (warm, ember glow), blue (cool, crisp blue) or aurora (plum, violet glow)."),
    ("Mode", "Dark or light, inside a theme."),
    ("Component", "A ready-made part of a screen, such as a button (class sg-btn)."),
    ("Primitive and semantic tokens", "Primitives are raw colour scales (ember-600). Semantic tokens name a job (--text-primary) and point to a primitive. Build with semantic ones."),
]
NOT_YET_NOTE = "An AI agent should say so in one sentence, build it simply from tokens and mark it as a gap."
TOOLS = [
    ("Claude Code", "Run claude in the singularity-starter folder. It reads CLAUDE.md and AGENTS.md by itself."),
    ("Cursor", "Open the singularity-starter folder in Cursor. It reads .cursorrules."),
    ("Copilot or Codex", "Open the singularity-starter folder. They read AGENTS.md."),
    ("ChatGPT", "Upload AGENTS.md and singularity/components-compact.md first, then paste the prompt."),
]
