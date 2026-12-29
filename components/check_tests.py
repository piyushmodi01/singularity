"""Browser check: opens design/tests.html in headless Chrome and fails if any behaviour test fails.
Skips (exit 0) when headless Chrome or the driver is missing. Usage: python3 components/check_tests.py"""
import os, sys, json, time, pathlib
P = pathlib.Path(__file__).resolve().parents[1]
DRIVER = os.environ.get("SG_CDP", "/Volumes/AgentHQ/projects/portfolio-oled/_src/capture")
try:
    sys.path.insert(0, DRIVER)
    import cdp
    cdp._bin()
except Exception as e:
    print("skip: headless Chrome driver not available (" + type(e).__name__ + ")")
    sys.exit(0)
with cdp.Chrome(1200, 900) as c:
    c.goto("file://" + str(P / "design" / "tests.html"), 0.5)
    for _ in range(200):
        time.sleep(0.2)
        if c.eval("document.body.getAttribute('data-done')") == "true": break
    else:
        print("FAIL behaviour tests did not finish"); sys.exit(1)
    r = json.loads(c.eval("JSON.stringify(window.__testResults)"))
for f in r["failures"]:
    print("FAIL", f["group"], "|", f["name"], "|", f["msg"][:200])
print(f"{r['pass']}/{r['total']} behaviour tests pass")
sys.exit(1 if r["failures"] else 0)
