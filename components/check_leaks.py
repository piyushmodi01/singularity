"""Leak checks. Usage: python3 components/check_leaks.py [-v]
1. No file outside the private folders names the design system this one replaced.
2. No file mentions the removed fill concepts (surfaces, nested and panel fills).
3. Every file in the publish allow-list (components/leaklib.py), including the starter zip, is free of internal names."""
import re, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import leaklib
root = HERE.parent
SKIP_DIRS = {'library', 'node_modules', '.git', '__pycache__', 'qa', 'case-study', 'projects'}
SKIP_FILES = {'check_leaks.py', 'leaklib.py', 'private-' + 'notes.md', 'index.md', 'ai-' + 'log.md', 'plan.md', 'plan-figma.md', 'plan-packages.md', 'package-lock.json'}
SURF_OK = {'check_components.py', 'seeded_test.py'}
EXT = {'.md', '.json', '.css', '.js', '.mjs', '.py', '.html', '.ts', '.vue', '.txt', '.svg', '.csv', '.yml', '.yaml'}
NAME = leaklib.PATTERNS['name 1']
LEFT = re.compile(r'\bsurfaces?\b|bg[-./]nested|bg[-./]panel|card--nested|sg-surface|\bs-panel\b|min_surface', re.I)


def files():
    for p in root.rglob('*'):
        if not p.is_file() or p.suffix not in EXT:
            continue
        rel = p.relative_to(root)
        if set(rel.parts) & SKIP_DIRS or p.name in SKIP_FILES:
            continue
        yield p, rel


rows = {'name': [], 'surface': []}
n = 0
for p, rel in files():
    n += 1
    try:
        t = p.read_text(errors='ignore')
    except OSError:
        continue
    for i, l in enumerate(t.splitlines(), 1):
        if NAME.search(l):
            rows['name'].append(f'{rel}:{i}')
        if LEFT.search(l) and p.name not in SURF_OK:
            rows['surface'].append(f'{rel}:{i}')
allow_hits = leaklib.scan(root)
n_allow = sum(1 for _ in leaklib.allowed(root))
rows['allow'] = allow_hits
if '-v' in sys.argv:
    for h in rows['name'] + rows['surface'] + rows['allow']:
        print(h)
ok = 0
for k, label in (('name', 'no file outside the private folders names the replaced system'), ('surface', 'no file mentions surfaces or the nested and panel fills'),
                 ('allow', 'no published file (allow-list, %d files) holds an internal name' % n_allow)):
    good = not rows[k]
    ok += good
    if not good:
        print(f'FAIL {label}: {len(rows[k])} hits, e.g. ' + ', '.join(rows[k][:6]))
print(f'{ok}/3 leak checks pass ({n} files scanned, {n_allow} in the publish list)')
sys.exit(0 if ok == 3 else 1)
