"""Shared by components/check_leaks.py and scripts/export_public.py: the allow-list of files that are published,
and the scan for names that must not appear in them. Standard library only."""
import re, zipfile, pathlib

ALLOW_FILES = ["LICENSE", "LICENSE-DOCS", "README.md", "CHANGELOG.md", "CONTRIBUTING.md", "MAINTAINING.md", "SECURITY.md", "CODE_OF_CONDUCT.md",
               "API.md", "VERSION", "package.json", ".gitignore", "design/index.html", "design/tests.html"]
ALLOW_DIRS = ["tokens", "components", "packages", "skills/singularity", "skills/singularity-new-component", "design/_src",
              "design/dist", "design/starter-kit/src", ".github", "docs"]
ALLOW_ASSETS = ["design/assets/hero/hero-nasa.jpg", "design/assets/hero/hero-nasa.mp4", "design/assets/logo/singularity-mark.svg",
                "design/assets/logo/singularity-mark-ember.svg", "design/assets/logo/singularity-mark-favicon.svg"]
SKIP_PARTS = {"__pycache__", "node_modules", ".DS_Store", ".git"}
SKIP_NAMES = re.compile(r"^(ai-" + "log\\.md|private-" + "notes\\.md|plan.*\\.md|research\\.md|index\\.md|.*\\.pyc)$")
SKIP_PREFIX = ("packages/", )
TEXT = {".md", ".json", ".css", ".js", ".mjs", ".py", ".html", ".ts", ".vue", ".txt", ".svg", ".csv", ".yml", ".yaml", ".cjs", ""}

PATTERNS = {
    "name 1": re.compile(r"\batl" + r"as\b", re.I),
    "name 2": re.compile(r"places (?:central|tech)", re.I),
    "name 3": re.compile(r"\bapp" + r"le\b", re.I),
    "name 4": re.compile(r"red[ -]oa" + "k", re.I),
    "name 5": re.compile("de" + "loitte", re.I),
    "name 6": re.compile("math" + "works", re.I),
    "name 7": re.compile("/Us" + "ers/"),
    "name 8": re.compile("private-" + "notes"),
    "name 9": re.compile(r"\bai-" + "log"),
}


def clean_text(rel, text):
    """Lines of .gitignore that name a private file are not published."""
    if rel == ".gitignore":
        return "".join(l + "\n" for l in text.splitlines() if not any(rx.search(l) for rx in PATTERNS.values()))
    return text


def _skip(rel):
    parts = rel.split("/")
    if set(parts) & SKIP_PARTS or SKIP_NAMES.match(parts[-1]):
        return True
    if rel.startswith("packages/") and (len(parts) > 2 and parts[2] in ("dist", "node_modules")):
        return True
    return False


def allowed(root):
    """Yield (path, rel) for every file in the allow-list that exists under root."""
    root = pathlib.Path(root)
    seen = set()
    for f in ALLOW_FILES + ALLOW_ASSETS:
        p = root / f
        if p.is_file() and f not in seen:
            seen.add(f)
            yield p, f
    for d in ALLOW_DIRS:
        for p in sorted((root / d).rglob("*")) if (root / d).is_dir() else []:
            rel = p.relative_to(root).as_posix()
            if p.is_file() and not _skip(rel) and rel not in seen:
                seen.add(rel)
                yield p, rel


def _texts(p, rel):
    if p.suffix == ".zip":
        with zipfile.ZipFile(p) as z:
            for n in z.namelist():
                if pathlib.Path(n).suffix in TEXT and "fonts/" not in n:
                    yield rel + "!" + n, z.read(n).decode("utf-8", "ignore")
    elif p.suffix in TEXT:
        yield rel, clean_text(rel, p.read_text(errors="ignore"))


def scan(root, files=None):
    """Return a list of 'file:line: kind' hits for the allow-list (or the given (path, rel) pairs)."""
    hits = []
    for p, rel in (files if files is not None else allowed(root)):
        for name, text in _texts(p, rel):
            for i, line in enumerate(text.splitlines(), 1):
                for kind, rx in PATTERNS.items():
                    if rx.search(line):
                        hits.append("%s:%d: %s" % (name, i, kind))
    return hits
