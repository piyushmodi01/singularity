"""Browser check: every component adapts to the screen, the input, the language direction and the user's settings.

Opens each component page in headless Chrome (viewer states and examples) and asserts, per size, theme and mode:
 - no sideways page scroll; no element wider than its container; deliberate scrollers (tabs, segmented, tables, code)
   reach their last item with the same end padding as the start
 - no text clipped without ellipsis or line clamp; no control clipped by a parent
 - every control is at least 24px, and 44px when the pointer is coarse (touch emulation)
 - no overlapping siblings; overlays (popover, menu, select, tooltip, dialog, modal, toast, datepicker, nav menu) stay inside
   the viewport and respect safe-area insets, at every size including a short landscape phone
 - stress content: 60 and 200 character strings without spaces, empty text, one item, fifty items
 - right to left; 200 percent zoom and 200 percent text; reduced motion removes animation; forced colours keep states visible
Static part: no left/right layout properties in component CSS, every width query is a token breakpoint or a documented
component threshold, every spec has a `responsive` line.
Skips (exit 0) when Chrome or the driver is missing. Usage: python3 components/check_responsive.py [--quick] [--static] [--verbose] [component ...]"""
import os, sys, json, re, time, pathlib, collections
P = pathlib.Path(__file__).resolve().parents[1]
DRIVER = os.environ.get("SG_CDP", "/Volumes/AgentHQ/projects/portfolio-oled/_src/capture")
QUICK = "--quick" in sys.argv
STATIC_ONLY = "--static" in sys.argv
VERBOSE = "--verbose" in sys.argv
FILT = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")]
INJECT = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--inject=")), "")
JOBS = int(next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--jobs=")), "4"))
ONLY = [a for a in sys.argv[1:] if not a.startswith("--")]
JS = (P / "components" / "check_responsive.js").read_text()
NAMES = sorted(d.name for d in (P / "components").iterdir() if (d / "spec.json").exists())
T = json.loads((P / "tokens" / "tokens.json").read_text())
LAY = T["shape"]["layout"]


def static_checks():
    bad = []
    n = 0
    phys = re.compile(r"(?<![-\w])(?:left|right)\s*:|(?:margin|padding|border)-(?:left|right)\b|text-align\s*:\s*(?:left|right)|float\s*:\s*(?:left|right)|\bborder-(?:top|bottom)-(?:left|right)-radius\b")
    for name in NAMES:
        css = (P / "components" / name / f"{name}.css").read_text()
        for i, line in enumerate(css.splitlines(), 1):
            n += 1
            if "physical:" in line: continue
            for m in phys.finditer(line):
                bad.append(f"physical property in {name}.css:{i}: {m.group(0).strip()} (use inline/block or start/end)")
    bps = {float(v) for v in LAY["breakpoint"].values() if v}
    comp = {float(k) for k in LAY.get("component.queries", {})}
    files = [P / "components" / n / f"{n}.css" for n in NAMES] + [P / "design" / "dist" / x for x in ("home.css", "site.css", "viewer.css")]
    for fpath in files:
        if not fpath.exists(): continue
        for m in re.finditer(r"@media[^{]*\((?:min|max)-width:\s*([\d.]+)(rem|px|em)\)", fpath.read_text()):
            n += 1
            v = float(m.group(1))
            ok = lambda s: any(abs(v - x) < 0.0101 for x in s)
            if m.group(2) != "rem": bad.append(f"{fpath.name}: width query in {m.group(2)}, use rem")
            elif not ok(bps) and not ok(comp):
                bad.append(f"{fpath.name}: width query {m.group(0)} is not a token breakpoint or a documented component query")
    for f in (P / "design" / "dist").glob("*.js"):
        for m in re.finditer(r"matchMedia\(\s*[\"']\(\s*(?:max|min)-width:\s*([\d.]+)px", f.read_text()):
            n += 1
            bad.append(f"{f.name}: matchMedia with a px width {m.group(1)}px, use a token breakpoint in rem")
    for name in NAMES:
        n += 1
        s = json.loads((P / "components" / name / "spec.json").read_text())
        r = s.get("responsive", "")
        if not (isinstance(r, str) and 20 <= len(r) <= 260): bad.append(f"{name}: spec.json needs a one-sentence `responsive` line (20 to 260 characters)")
    return n, bad


def combos():
    W = [(320, 800), (393, 800), (600, 800), (768, 900), (1024, 900), (1440, 900), (1920, 1000)]
    DEV = [(393, 852), (430, 932), (744, 1133), (820, 1180), (1024, 1366), (1280, 800), (852, 393)]
    R = []
    def add(label, w, h, theme="accretion", mode="dark", **kw):
        R.append(dict(label=label, w=w, h=h, theme=theme, mode=mode, **kw))
    base = dict(overflow=True, overlap=True, targets=True, overlays=True)
    if QUICK:
        for w, h in ((393, 800), (1440, 900)): add("base", w, h, **base)
        add("light", 393, 800, mode="light", **base)
        add("coarse", 393, 800, coarse=True, **base)
        add("rtl", 393, 800, rtl=True, **base)
        add("short", 852, 393, insets=dict(t=0, r=47, b=21, l=47), **base)
        add("rm+fc", 393, 800, motion=True, forced=True)
        add("zoom200", 720, 450, zoom=2, overflow=True, overlap=True, targets=True)
        return R
    for w, h in W:
        for mode in ("dark", "light"):
            add("base", w, h, mode=mode, stress=(mode == "dark" and w in (320, 393, 768, 1440)), **base)
    for theme in ("blue", "aurora"):
        for mode in ("dark", "light"):
            for w, h in ((393, 800), (1440, 900)): add("base", w, h, theme=theme, mode=mode, overflow=True, overlap=True, targets=True)
    for w, h in DEV:
        kw = dict(insets=dict(t=0, r=47, b=21, l=47)) if (w, h) == (852, 393) else {}
        add("device", w, h, stress=(w, h) == (852, 393), **base, **kw)
    for w, h in ((320, 800), (393, 852), (744, 1133), (768, 900), (820, 1180)): add("coarse", w, h, coarse=True, **base)
    for w, h in ((320, 800), (393, 800), (768, 900), (1440, 900)): add("rtl", w, h, rtl=True, stress=True, **base)
    for w, h in ((720, 450), (640, 450), (320, 400)): add("zoom200", w, h, zoom=2, overflow=True, overlap=True, targets=True, overlays=True)
    for w, h in ((393, 800), (1024, 900)): add("text200", w, h, textzoom=True, overflow=True, overlap=True, targets=True, overlays=True)
    for w, h in ((393, 800), (1440, 900)):
        for mode in ("dark", "light"):
            add("rm", w, h, mode=mode, motion=True)
            add("fc", w, h, mode=mode, forced=True)
    return R


ROUTE_JS = r"""
(() => {
  const d = document.documentElement, out = [];
  if (d.scrollWidth > innerWidth + 1) {
    let worst = null;
    document.querySelectorAll('#view *, .app-nav *, .app-main > *').forEach(e => {
      const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
      if (r.right > innerWidth + 1 && r.width > 0 && cs.position !== 'fixed' && !e.closest('.sg-tabs__list, .sg-segmented, .sg-subnav, .tblwrap, pre, .vw-scroll, .vw-canvas--scroll, .app-tools') && (!worst || r.right > worst.r)) worst = { r: r.right, n: e.tagName.toLowerCase() + '.' + String(e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className).split(' ')[0] };
    });
    out.push('sideways scroll: page ' + d.scrollWidth + ' > ' + innerWidth + (worst ? ' by ' + worst.n + ' to ' + Math.round(worst.r) : ''));
  }
  const errs = (window.__errs || []).splice(0);
  errs.forEach(m => out.push('js error: ' + m));
  return JSON.stringify(out);
})()
"""


def route_names():
    src = (P / "design" / "index.html").read_text()
    return [r.replace("__", "/") for r in re.findall(r'<template id="p-([^"]+)"', src) if not r.startswith("_")]


def routes_one(cdp, w, h, names, themes):
    base = "file://" + str(P / "design" / "index.html")
    out, n = [], 0
    with cdp.Chrome(w, h) as c:
        c.cmd("Page.addScriptToEvaluateOnNewDocument", source="window.__errs=[];addEventListener('error',e=>__errs.push(String(e.message)));addEventListener('unhandledrejection',e=>__errs.push(String(e.reason)))")
        c.goto(base + "#/", 0.3)
        c.eval("try{sessionStorage.setItem('sg-booted','1')}catch(e){}")
        c.eval("location.reload()"); time.sleep(1.0)
        for theme, mode in themes:
            c.eval(f"(()=>{{const d=document.documentElement;d.dataset.theme='{theme}';d.dataset.mode='{mode}'}})()")
            for name in names:
                c.eval(f"location.hash='#/{name}'")
                time.sleep(0.2)
                n += 1
                found = json.loads(c.eval(ROUTE_JS))
                if found:
                    time.sleep(0.4)
                    found = json.loads(c.eval(ROUTE_JS))
                for msg in found:
                    out.append((("route", name, re.sub(r"[-\d.]+", "#", msg)[:90]), (f"{w}x{h} {theme}/{mode}", msg)))
    return n, 0, out


def config_one(cdp, cfg, names):
    base = "file://" + str(P / "design" / "index.html")
    out, total, runs = [], 0, 0
    tag = f"{cfg['label']} {cfg['w']}x{cfg['h']} {cfg['theme']}/{cfg['mode']}"
    with cdp.Chrome(cfg["w"], cfg["h"]) as c:
        c.goto(base + "#/components/" + names[0], 0.3)
        c.eval("try{sessionStorage.setItem('sg-booted','1')}catch(e){}")
        c.eval("location.reload()"); time.sleep(0.8)
        for _ in range(100):
            if c.eval("!!(window.Singularity && Singularity.modal && Singularity.toast && Singularity.tooltip && Singularity.popover)"): break
            time.sleep(0.1)
        c.cmd("Emulation.setDeviceMetricsOverride", width=cfg["w"], height=cfg["h"], deviceScaleFactor=cfg.get("zoom", 1), mobile=False)
        feats = [{"name": "prefers-reduced-motion", "value": "reduce" if cfg.get("motion") else "no-preference"}, {"name": "forced-colors", "value": "active" if cfg.get("forced") else "none"}]
        c.cmd("Emulation.setEmulatedMedia", features=feats)
        if cfg.get("coarse"): c.cmd("Emulation.setTouchEmulationEnabled", enabled=True, maxTouchPoints=5)
        if cfg.get("insets"):
            i = cfg["insets"]
            try: c.cmd("Emulation.setSafeAreaInsetsOverride", insets=dict(top=i["t"], right=i["r"], bottom=i["b"], left=i["l"]))
            except Exception: pass
        c.eval(JS)
        if INJECT: c.eval("document.head.appendChild(Object.assign(document.createElement('style'),{textContent:" + json.dumps(INJECT) + "}))")
        c.eval(f"(()=>{{const d=document.documentElement;d.dataset.theme='{cfg['theme']}';d.dataset.mode='{cfg['mode']}';d.dir='{'rtl' if cfg.get('rtl') else 'ltr'}';d.style.fontSize='{'200%' if cfg.get('textzoom') else ''}'}})()")
        for name in names:
            c.eval(f"location.hash='#/components/{name}'")
            for _ in range(40):
                time.sleep(0.05)
                if c.eval(f"!!document.querySelector('[data-viewer=\"{name}\"]')"): break
            time.sleep(0.12)
            opts = {k: cfg.get(k, False) for k in ("overflow", "overlap", "targets", "coarse", "motion", "forced", "stress", "overlays")}
            opts["noPage"] = bool(cfg.get("textzoom"))
            opts.update(comp=name, quick=QUICK, insets=cfg.get("insets"), many=bool(cfg.get("stress")))
            try:
                r = json.loads(c.eval(f"__sgAudit.run({json.dumps(opts)})"))
            except Exception as e:
                out.append((("harness", name, str(e)[:120]), (tag, str(e)[:200]))); continue
            total += r["n"]; runs += 1
            for kind, el, detail in r["out"]:
                out.append(((kind, name, el + " | " + re.sub(r"[-\d.]+", "#", detail.split(": ", 1)[-1])[:70]), (tag, detail)))
    return total, runs, out


def main():
    n_static, sbad = static_checks()
    fails = collections.OrderedDict()
    for b in sbad: fails.setdefault(("static", "-", b), []).append("static")
    total = n_static
    runs = 0
    if not STATIC_ONLY:
        try:
            sys.path.insert(0, DRIVER)
            import cdp
            cdp._bin()
        except Exception as e:
            print("skip browser part: headless Chrome driver not available (" + type(e).__name__ + ")")
            if sbad: report(fails, total, 0)
            sys.exit(1 if sbad else 0)
        names = ONLY or NAMES
        cfgs = [c for c in combos() if not FILT or any(f in f"{c['label']}{c['w']}{c['mode']}{c['theme']}" for f in FILT)]
        def safe(fn, label):
            def run():
                err = ""
                for _ in range(2):
                    try: return fn()
                    except Exception as e: err = type(e).__name__ + ": " + str(e)[:120]
                return 0, 0, [(("harness", "-", err), (label, err))]
            return run
        jobs = [safe(lambda c=c: config_one(cdp, c, names), f"{c['label']} {c['w']}x{c['h']}") for c in cfgs]
        if not ONLY and (not FILT or "routes" in FILT):
            rn = route_names()
            widths = [(393, 800)] if QUICK else [(320, 800), (393, 800), (768, 900), (1440, 900), (1920, 1000)]
            themes = [("accretion", "dark")] if QUICK else [(t, m) for t in ("accretion", "blue", "aurora") for m in ("dark", "light")]
            jobs += [safe(lambda w=w, h=h: routes_one(cdp, w, h, rn, themes), f"routes {w}") for w, h in widths]
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=JOBS) as ex:
            for t, r, out in ex.map(lambda f: f(), jobs):
                total += t; runs += r
                for key, val in out: fails.setdefault(key, []).append(val)
    report(fails, total, runs)
    sys.exit(1 if fails else 0)


def report(fails, total, runs):
    by = collections.defaultdict(list)
    for (kind, comp, el), ctx in fails.items(): by[(comp, kind)].append((el, ctx))
    for (comp, kind), items in sorted(by.items()):
        print(f"FAIL {comp}: {kind} ({len(items)})")
        for el, ctx in items[: (40 if VERBOSE else 3)]:
            first = ctx[0]
            print("     " + el.split(" | ")[0] + "  " + (first[0] + ": " + first[1] if isinstance(first, tuple) else first) + (f"  (+{len(ctx) - 1} more)" if len(ctx) > 1 else ""))
    print(f"{total} assertions, {runs} page audits, {sum(len(v) for v in fails.values())} failures in {len(fails)} groups")


main()
