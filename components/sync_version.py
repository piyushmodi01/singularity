"""Writes the number in VERSION into every file that carries it: packages/*/package.json (and their @singularity-ds
dependencies), S.version in components/base/base.js, the API.md header and examples, and README.md.
Banners, the starter zip and README.txt read VERSION when they are built. Usage: python3 components/sync_version.py"""
import json, re, pathlib
P = pathlib.Path(__file__).resolve().parents[1]
V = (P / "VERSION").read_text().strip()
assert re.fullmatch(r"\d+\.\d+\.\d+", V), "VERSION must look like 1.2.3"
changed = []

def write(path, new):
    old = path.read_text()
    if new != old:
        path.write_text(new)
        changed.append(path.relative_to(P).as_posix())

for pj in sorted((P / "packages").glob("*/package.json")):
    d = json.loads(pj.read_text())
    d["version"] = V
    for k in ("dependencies", "devDependencies", "peerDependencies"):
        for n in d.get(k, {}):
            if n.startswith("@singularity-ds/") and not d[k][n].startswith(("workspace:", "file:", "*")):
                d[k][n] = V
    write(pj, json.dumps(d, indent=2) + "\n")
write(P / "components/base/base.js", re.sub(r'S\.version = "[^"]*";', 'S.version = "%s";' % V, (P / "components/base/base.js").read_text(), count=1))
api = (P / "API.md").read_text()
api = re.sub(r"^Version \d+\.\d+\.\d+", "Version " + V, api, count=1, flags=re.M)
api = re.sub(r'(console\.log\(Singularity\.version\);\s*// ")[^"]*"', r'\g<1>%s"' % V, api)
api = re.sub(r'(Singularity\.version === ")[^"]*"', r'\g<1>%s"' % V, api)
write(P / "API.md", api)
write(P / "README.md", re.sub(r"Version \d+\.\d+\.\d+ \(draft\)", "Version %s (draft)" % V, (P / "README.md").read_text(), count=1))
print("ok   VERSION %s%s" % (V, ": updated " + ", ".join(changed) if changed else ", nothing to update"))
