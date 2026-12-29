"""Browser check: every sliding pill group keeps the same gap to its track on all four sides.

Opens each component page in headless Chrome at 1440 and 393 wide, in every theme and mode,
selects each item of each .sg-segmented and .sg-tabs__list, and measures the pill against the
track padding (first item: left, last item: right at scroll end, every item: top and bottom,
and the pill must sit exactly on the item). Skips (exit 0) when Chrome or the driver is missing.
Usage: python3 components/check_pills.py [--quick] [--rtl] [component ...]"""
import os, sys, json, glob, pathlib, time
P = pathlib.Path(__file__).resolve().parents[1]
DRIVER = os.environ.get("SG_CDP", "/Volumes/AgentHQ/projects/portfolio-oled/_src/capture")
TOL = 0.5
try:
    sys.path.insert(0, DRIVER)
    import cdp
    cdp._bin()
except Exception as e:
    print("skip: headless Chrome driver not available (" + type(e).__name__ + ")")
    sys.exit(0)

JS = r"""
(async () => {
  const SEL = '.sg-segmented, .sg-tabs__list';
  const out = [], seen = new WeakSet();
  const st = document.createElement('style');
  st.textContent = '*,::before,::after{transition:none!important;animation:none!important}';
  document.head.appendChild(st);
  const wait = ms => new Promise(r => setTimeout(r, ms));
  function pillBox(g) {
    const cs = getComputedStyle(g, '::before');
    const m = new DOMMatrix(cs.transform === 'none' ? undefined : cs.transform);
    return { left: (parseFloat(cs.left) || 0) + m.m41, top: parseFloat(cs.top) || 0, w: parseFloat(cs.width), h: parseFloat(cs.height), has: cs.content !== 'none' && cs.content !== 'normal' };
  }
  function measure(g, it, idx, n) {
    const pad = parseFloat(getComputedStyle(g).paddingTop);
    const vis = [...g.querySelectorAll(g.classList.contains('sg-segmented') ? '.sg-segmented__item' : '.sg-tabs__tab')].filter(i => !i.hidden && i.getClientRects().length);
    const isLast = it === vis[vis.length - 1], isFirst = it === vis[0];
    const g0 = g.getBoundingClientRect(), i0 = it.getBoundingClientRect(), frozenSel = !!g.closest('.app-tools');
    const shown = frozenSel || (i0.left >= g0.left + g.clientLeft - 0.5 && i0.right <= g0.right - g.clientLeft + 0.5);
    g.scrollLeft = isLast ? g.scrollWidth : 0;
    const pb = pillBox(g), gr = g.getBoundingClientRect(), ir = it.getBoundingClientRect();
    const iLeft = ir.left - gr.left - g.clientLeft + g.scrollLeft, iTop = ir.top - gr.top - g.clientTop;
    const dir = getComputedStyle(g).direction;
    return {
      cls: g.className.split(' ').slice(0, 2).join('.'), item: idx + '/' + n, label: (it.textContent || it.getAttribute('aria-label') || '').trim().slice(0, 14),
      pad, left: pb.left, right: (gr.right - g.clientLeft) - (gr.left + g.clientLeft - g.scrollLeft + pb.left + pb.w), top: pb.top, bottom: g.clientHeight - pb.top - pb.h,
      dLeft: pb.left - iLeft, dW: pb.w - ir.width, dTop: pb.top - iTop, dH: pb.h - ir.height, has: pb.has,
      shown, first: isFirst, last: isLast, stuck: (() => { if (!g.closest('.vw-controls') || !(g.scrollWidth > g.clientWidth + 1)) return false; const m = g.style.maxWidth; g.style.maxWidth = 'none'; const fits = g.scrollWidth <= g.clientWidth + 1 && g.getBoundingClientRect().right <= innerWidth - 48; g.style.maxWidth = m; return fits; })(), scroll: g.scrollWidth > g.clientWidth + 1, dir
    };
  }
  for (let round = 0; round < 6; round++) {
    const groups = [...document.querySelectorAll(SEL)].filter(g => !seen.has(g) && g.isConnected && g.getClientRects().length);
    if (!groups.length) break;
    for (const g of groups) {
      seen.add(g);
      if (!g.isConnected || !g.getClientRects().length) continue;
      const isSeg = g.classList.contains('sg-segmented');
      const itemSel = isSeg ? '.sg-segmented__item' : '.sg-tabs__tab';
      const items = () => [...g.querySelectorAll(itemSel)].filter(i => !i.hidden && !i.disabled && i.getAttribute('aria-disabled') !== 'true' && i.getClientRects().length);
      const list = items();
      if (!list.length) continue;
      const frozen = !!g.closest('.app-tools');
      for (let k = 0; k < list.length; k++) {
        if (frozen) {
          const cur = list.findIndex(i => i.getAttribute('aria-checked') === 'true' || i.getAttribute('aria-selected') === 'true');
          out.push(measure(g, list[cur < 0 ? 0 : cur], k === 0 ? 0 : cur, list.length));
          break;
        }
        const fresh = items();
        if (!g.isConnected || !fresh[k]) break;
        fresh[k].click();
        await wait(12);
        if (!g.isConnected) break;
        const now = items();
        if (now[k]) out.push(measure(g, now[k], k, now.length));
      }
    }
  }
  st.remove();
  return JSON.stringify(out);
})()
"""

def verdict(r):
    bad = []
    p = r["pad"]
    if not r["has"]: bad.append("pill missing")
    rtl = r["dir"] != "ltr"
    if not r.get("shown", True): bad.append("selected item is not fully visible after selecting")
    if r.get("stuck"): bad.append("track scrolls although it would fit on screen")
    if abs(r["top"] - p) > TOL: bad.append(f"top {r['top']:.2f} vs {p:.2f}")
    if abs(r["bottom"] - p) > TOL: bad.append(f"bottom {r['bottom']:.2f} vs {p:.2f}")
    if rtl:
        if abs(r["dLeft"]) > TOL or abs(r["dW"]) > TOL: bad.append(f"pill off item x {r['dLeft']:.2f} w {r['dW']:.2f}")
        return bad
    if r["first"] and abs(r["left"] - p) > TOL: bad.append(f"left {r['left']:.2f} vs {p:.2f}")
    if r["last"] and abs(r["right"] - p) > TOL: bad.append(f"right {r['right']:.2f} vs {p:.2f}")
    if abs(r["dLeft"]) > TOL or abs(r["dW"]) > TOL: bad.append(f"pill off item x {r['dLeft']:.2f} w {r['dW']:.2f}")
    if abs(r["dTop"]) > TOL or abs(r["dH"]) > TOL: bad.append(f"pill off item y {r['dTop']:.2f} h {r['dH']:.2f}")
    return bad

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    quick = "--quick" in sys.argv
    rtl = "--rtl" in sys.argv
    names = args or sorted(d.name for d in (P / "components").iterdir() if (d / "spec.json").exists())
    combos = [("accretion", "dark"), ("accretion", "light")] if quick else [(t, m) for t in ("accretion", "blue", "aurora") for m in ("dark", "light")]
    base = "file://" + str(P / "design" / "index.html") + "#/components/"
    total = fails = groups = 0
    worst = {}
    for w, h in ((1440, 900), (393, 800)):
        with cdp.Chrome(w, h) as c:
            for name in names:
                c.goto(base + name, 0.4)
                c.eval("try{sessionStorage.setItem('sg-booted','1')}catch(e){}")
                c.eval("location.reload()"); time.sleep(1.1)
                if rtl: c.eval("document.documentElement.dir='rtl'; window.dispatchEvent(new Event('resize'))"); time.sleep(0.3)
                for theme, mode in combos:
                    c.eval(f"document.documentElement.dataset.theme='{theme}';document.documentElement.dataset.mode='{mode}'")
                    time.sleep(0.1)
                    recs = json.loads(c.eval(JS))
                    c.eval(f"document.documentElement.dataset.theme='{theme}';document.documentElement.dataset.mode='{mode}'")
                    keys = set()
                    for r in recs:
                        total += 1; keys.add((r["cls"], r["label"]))
                        b = verdict(r)
                        if b:
                            fails += 1
                            k = (name, w, r["cls"])
                            if k not in worst or len(worst[k]) < 6:
                                worst.setdefault(k, []).append(f"{theme}/{mode} item {r['item']} '{r['label']}': " + "; ".join(b))
                    groups += len({(r["cls"]) for r in recs})
    for (name, w, cls), msgs in sorted(worst.items()):
        print(f"FAIL {name} @{w} {cls}")
        for m in msgs[:4]: print("     " + m)
    print(f"{total - fails}/{total} pill measurements pass ({len(names)} pages, 2 widths, {len(combos)} theme and mode combinations)")
    sys.exit(1 if fails else 0)

main()
