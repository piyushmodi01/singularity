"""Asserts that every place that carries the version agrees with the VERSION file.
Run components/sync_version.py to fix a mismatch (make_all does). Usage: python3 components/check_version.py"""
import json, re, sys, zipfile, pathlib
P = pathlib.Path(__file__).resolve().parents[1]
V = (P / "VERSION").read_text().strip()
bad, n = [], 0

def eq(label, got):
    global n
    n += 1
    if got != V:
        bad.append("%s is %r, VERSION is %r" % (label, got, V))

def find(path, pat):
    f = P / path
    if not f.is_file():
        bad.append("missing " + path)
        return None
    m = re.search(pat, f.read_text(), re.M)
    return m.group(1) if m else None

for pj in sorted((P / "packages").glob("*/package.json")):
    d = json.loads(pj.read_text())
    eq(pj.relative_to(P).as_posix(), d["version"])
    for k in ("dependencies", "devDependencies", "peerDependencies"):
        for name, v in d.get(k, {}).items():
            if name.startswith("@singularity-ds/") and not v.startswith(("workspace:", "file:", "*")):
                eq("%s %s" % (pj.parent.name, name), v)
eq("components/base/base.js S.version", find("components/base/base.js", r'S\.version = "([^"]+)"'))
eq("API.md header", find("API.md", r"^Version (\d+\.\d+\.\d+)"))
eq("README.md", find("README.md", r"Version (\d+\.\d+\.\d+) \(draft\)"))
for f in ("design/dist/singularity.js", "design/dist/singularity.css", "design/dist/tokens.css", "packages/css/singularity.js"):
    if (P / f).is_file():
        eq(f + " banner", find(f, r"Singularity design system v(\d+\.\d+\.\d+)"))
eq("design/dist/singularity.js S.version", find("design/dist/singularity.js", r'S\.version = "([^"]+)"'))
eq("design/starter-kit/build/VERSION", (P / "design/starter-kit/build/VERSION").read_text().strip() if (P / "design/starter-kit/build/VERSION").is_file() else None)
z = P / "design/dist/singularity-starter.zip"
if z.is_file():
    with zipfile.ZipFile(z) as zf:
        eq("zip VERSION", zf.read("singularity-starter/VERSION").decode().strip())
        eq("zip README.txt", re.search(r"Singularity starter (\d+\.\d+\.\d+)", zf.read("singularity-starter/README.txt").decode()).group(1))
        eq("zip singularity/API.md", re.search(r"^Version (\d+\.\d+\.\d+)", zf.read("singularity-starter/singularity/API.md").decode(), re.M).group(1))
else:
    bad.append("starter zip is not built")
for line in bad:
    print("FAIL", line)
print("%d/%d version checks agree with VERSION %s" % (n - len([b for b in bad if " is " in b]), n, V))
sys.exit(1 if bad else 0)
