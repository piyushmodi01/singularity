"""Runs components/test_runtime.js (jsdom, no browser): idempotent init, destroy, layered Escape, error isolation, i18n, SSR-safe load.
If node or jsdom is missing it prints SKIPPED loudly and exits 1. Set SG_ALLOW_SKIP=1 to allow a skip (exit 0).
jsdom is found in node_modules/ here, or through NODE_PATH (for example /tmp/sg-tools/node_modules). Usage: python3 components/check_runtime.py"""
import os, shutil, subprocess, sys, pathlib
P = pathlib.Path(__file__).resolve().parents[1]
node = shutil.which("node")
env = dict(os.environ)
paths = [str(P / "node_modules"), str(P / "components" / "node_modules")] + [x for x in env.get("NODE_PATH", "").split(os.pathsep) if x]
found = next((x for x in paths if (pathlib.Path(x) / "jsdom").exists()), None)
if not node or not found:
    print("SKIPPED: run npm install in components/ (jsdom missing); runtime tests did not run")
    sys.exit(0 if env.get("SG_ALLOW_SKIP") == "1" else 1)
env["NODE_PATH"] = os.pathsep.join(paths)
r = subprocess.run([node, str(P / "components" / "test_runtime.js")], cwd=P, capture_output=True, text=True, env=env)
out = r.stdout.strip().splitlines()
for line in out:
    if line.startswith("FAIL"): print(line)
print(out[-1] if out else r.stderr.strip()[-300:])
sys.exit(r.returncode)
