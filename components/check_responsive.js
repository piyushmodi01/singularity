/* In-page audit used by check_responsive.py. Defines window.__sgAudit.run(opts) and returns [[kind, component, where, element, detail], ...]. */
(function () {
  var S = window.Singularity;
  var A = (window.__sgAudit = { n: 0 });
  var px = function (v) { return parseFloat(v) || 0; };
  var sleep = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  var SCROLLERS = ".sg-tabs__list, .sg-segmented, .vw-scroll, .sg-table, .table-wrap, pre, .sg-subnav";
  var OVERLAP_OK = ".sg-avatar, .sg-avatar-group, .sg-avatars, [data-overlap-ok]";

  function vis(el) {
    if (!el.getClientRects().length) return false;
    var cs = getComputedStyle(el);
    if (cs.visibility === "hidden" || cs.display === "none") return false;
    return !el.closest("[hidden]");
  }
  function hidden(el) {
    var r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    return (r.width <= 1 && r.height <= 1) || (cs.opacity === "0" && cs.position === "absolute") || cs.clip === "rect(0px, 0px, 0px, 0px)";
  }
  function nm(el) {
    var s = el.tagName.toLowerCase(), c = [].slice.call(el.classList).filter(function (x) { return x.indexOf("sg-") === 0; }).slice(0, 2);
    if (c.length) s += "." + c.join("."); else if (el.id) s += "#" + el.id;
    return s;
  }
  function f(n) { return Math.round(n); }
  function clipAncestor(el, scope) {
    for (var p = el.parentElement; p && p !== scope.parentElement; p = p.parentElement) {
      var cs = getComputedStyle(p);
      if (cs.overflowX !== "visible") return { el: p, cs: cs };
    }
    return null;
  }

  function checkOverflow(scope, stage, out) {
    var b = stage.getBoundingClientRect(), lo = b.left - 0.5, hi = b.right + 0.5;
    scope.querySelectorAll("*").forEach(function (el) {
      A.n++;
      if (!vis(el) || hidden(el) || (el.closest("svg") && el.tagName.toLowerCase() !== "svg")) return;
      var cs = getComputedStyle(el), r = el.getBoundingClientRect();
      if (!r.width && !r.height) return;
      if (cs.position === "fixed") {
        if (el.closest(".sg-modal, .sg-dialog, .sg-toasts, .sg-popover__scrim, .sg-modal__scrim, .sg-dialog__scrim")) return;
        var sb = stage.getBoundingClientRect();
        if (r.left < sb.left - 0.5 || r.right > sb.right + 0.5 || r.top < sb.top - 0.5 || r.bottom > sb.bottom + 0.5) out.push(["overlay-outside-stage", nm(el), "box " + f(r.left) + "," + f(r.top) + "," + f(r.right) + "," + f(r.bottom) + " stage " + f(sb.left) + "," + f(sb.top) + "," + f(sb.right) + "," + f(sb.bottom)]);
        return;
      }
      if (clipAncestor(el, scope)) return;
      if (r.left < lo || r.right > hi) { out.push(["overflow", nm(el), "x " + f(r.left) + ".." + f(r.right) + " outside stage " + f(b.left) + ".." + f(b.right)]); return; }
      var p = el.parentElement;
      if (p && p !== scope && cs.position !== "absolute") {
        var pcs = getComputedStyle(p);
        if (pcs.display === "inline" || pcs.display === "contents" || cs.display === "inline") return;
        var pr = p.getBoundingClientRect();
        if (pr.width && r.width && (r.left < pr.left - 1 || r.right > pr.right + 1)) out.push(["wider-than-container", nm(el), "x " + f(r.left) + ".." + f(r.right) + " in parent " + nm(p) + " " + f(pr.left) + ".." + f(pr.right)]);
      }
    });
  }

  function checkScrollers(scope, out, skipEnds) {
    scope.querySelectorAll("*").forEach(function (el) {
      A.n++;
      if (!vis(el)) return;
      var cs = getComputedStyle(el);
      if ((cs.overflowX === "auto" || cs.overflowX === "scroll") && el.scrollWidth > el.clientWidth + 1) {
        if (!el.matches(SCROLLERS)) { out.push(["unintended-scroller", nm(el), "scrollWidth " + el.scrollWidth + " > " + el.clientWidth]); return; }
        var kids = [].slice.call(el.children).filter(function (k) { return vis(k) && getComputedStyle(k).position !== "absolute" && getComputedStyle(k).position !== "fixed"; });
        if (kids.length < 2 || skipEnds) return;
        var rtl = cs.direction === "rtl", bl = px(cs.borderLeftWidth), br = px(cs.borderRightWidth), prev = el.scrollLeft, sb = el.style.scrollBehavior;
        el.style.scrollBehavior = "auto";
        el.scrollLeft = 0;
        var a = el.getBoundingClientRect(), first = kids[0].getBoundingClientRect();
        var startGap = rtl ? (a.right - br) - first.right : first.left - (a.left + bl);
        el.scrollLeft = rtl ? -el.scrollWidth : el.scrollWidth;
        var last = kids[kids.length - 1].getBoundingClientRect();
        var endGap = rtl ? last.left - (a.left + bl) : (a.right - br) - last.right;
        el.scrollLeft = prev; el.style.scrollBehavior = sb;
        if (Math.abs(startGap - endGap) > 1.5) out.push(["scroller-end-padding", nm(el), "start gap " + startGap.toFixed(1) + " end gap " + endGap.toFixed(1)]);
      }
    });
  }

  function checkText(scope, out) {
    var w = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT), n;
    while ((n = w.nextNode())) {
      if (!n.nodeValue.trim()) continue;
      var el = n.parentElement;
      A.n++;
      if (!vis(el) || hidden(el) || el.closest("svg, script, style, pre, code")) continue;
      var rg = document.createRange(); rg.selectNodeContents(n);
      var r = rg.getBoundingClientRect();
      if (!r.width) continue;
      var ok = false;
      for (var p = el; p && p !== scope.parentElement; p = p.parentElement) {
        var cs = getComputedStyle(p);
        if (cs.textOverflow === "ellipsis" || (cs.webkitLineClamp && cs.webkitLineClamp !== "none")) ok = true;
        if (cs.overflowX === "auto" || cs.overflowX === "scroll") break;
        if (cs.overflowX === "hidden" || cs.overflowX === "clip") {
          var pr = p.getBoundingClientRect();
          if (!ok && (r.right > pr.right - px(cs.borderRightWidth) + 1 || r.left < pr.left + px(cs.borderLeftWidth) - 1)) out.push(["text-clipped", nm(p), "'" + n.nodeValue.trim().slice(0, 24) + "' x " + f(r.left) + ".." + f(r.right) + " in " + f(pr.left) + ".." + f(pr.right)]);
          break;
        }
      }
    }
    scope.querySelectorAll("*").forEach(function (el) {
      var cs = getComputedStyle(el);
      if ((cs.overflowY === "hidden" || cs.overflowY === "clip") && el.clientHeight > 0 && el.scrollHeight > el.clientHeight + 1 && vis(el) && !hidden(el) && !el.closest("[data-collapsed], .sg-accordion__panel")) {
        var direct = [].some.call(el.childNodes, function (c) { return c.nodeType === 3 && c.nodeValue.trim(); });
        if (direct && !(cs.webkitLineClamp && cs.webkitLineClamp !== "none") && cs.textOverflow !== "ellipsis") out.push(["text-clipped-vertical", nm(el), "scrollHeight " + el.scrollHeight + " > " + el.clientHeight]);
      }
    });
  }

  var CTRL = "button, a[href], input:not([type=hidden]), select, textarea, summary, [role=button], [role=tab], [role=radio], [role=checkbox], [role=switch], [role=menuitem], [role=option], [role=link], [role=menuitemradio], [role=menuitemcheckbox]";
  function hitSize(el, r, min) {
    if (r.width >= min && r.height >= min) return [r.width, r.height];
    el.scrollIntoView({ block: "center", inline: "center", behavior: "instant" });
    r = el.getBoundingClientRect();
    var cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    var hit = document.elementFromPoint(cx, cy);
    if (!hit || !(el.contains(hit))) return [Infinity, Infinity];
    function ext(dx, dy) {
      var k = 0;
      for (var s = 1; s <= 40; s++) {
        var h = document.elementFromPoint(cx + dx * s, cy + dy * s);
        if (h && el.contains(h)) k = s; else break;
      }
      return k;
    }
    return [ext(-1, 0) + ext(1, 0) + 1, ext(0, -1) + ext(0, 1) + 1];
  }
  function checkTargets(scope, coarse, out) {
    var min = coarse ? 44 : 24, seen = new Set();
    scope.querySelectorAll(CTRL).forEach(function (el) {
      A.n++;
      if (!vis(el)) return;
      var target = el;
      if (el.matches("input[type=checkbox], input[type=radio]") && el.closest("label")) target = el.closest("label");
      if (el.closest(".sg-skip")) return;
      if (seen.has(target)) return; seen.add(target);
      var cs = getComputedStyle(target);
      if (cs.display === "inline" && target.closest("p, li, span:not([class]), .sg-field__help, .sg-field__error, .sg-card__body, td")) return;
      if (hidden(target) && target === el) { var lab = el.closest("label"); if (!lab) return; }
      if (target.disabled || target.getAttribute("aria-disabled") === "true" || target.getAttribute("aria-busy") === "true") return;
      if (el.matches("input:not([type=checkbox]):not([type=radio]), textarea, select") && el.closest(".sg-field__control")) target = el.closest(".sg-field__control");
      var r = target.getBoundingClientRect();
      if (!r.width && !r.height) return;
      var s = hitSize(target, r, min);
      var floorW = target.matches(".sg-datepicker__day") ? Math.min(min, 24) : min;
      if (s[0] < floorW - 0.5 || s[1] < min - 0.5) out.push(["hit-target", nm(target), (coarse ? "coarse " : "") + f(s[0]) + "x" + f(s[1]) + " < " + min + " '" + (target.textContent || target.getAttribute("aria-label") || "").trim().slice(0, 16) + "'"]);
      for (var p = target.parentElement; p && p !== scope.parentElement; p = p.parentElement) {
        var pc = getComputedStyle(p);
        if (pc.overflowX === "auto" || pc.overflowX === "scroll") break;
        if (pc.overflowX === "hidden" || pc.overflowX === "clip") {
          var pr = p.getBoundingClientRect();
          if (r.right > pr.right + 2 || r.left < pr.left - 2) out.push(["control-clipped", nm(target), "x " + f(r.left) + ".." + f(r.right) + " in " + nm(p) + " " + f(pr.left) + ".." + f(pr.right)]);
          break;
        }
      }
    });
  }

  function checkOverlap(scope, out) {
    var parents = [scope].concat([].slice.call(scope.querySelectorAll("*")));
    parents.forEach(function (p) {
      if (!vis(p) || p.matches(OVERLAP_OK) || p.closest(OVERLAP_OK) || p.closest("svg")) return;
      var kids = [].slice.call(p.children).filter(function (k) {
        if (!vis(k) || hidden(k)) return false;
        var cs = getComputedStyle(k);
        return cs.position !== "absolute" && cs.position !== "fixed" && cs.position !== "sticky" && cs.display !== "inline" && cs.display !== "contents";
      });
      if (kids.length < 2) return;
      A.n++;
      var rects = kids.map(function (k) { return k.getBoundingClientRect(); });
      for (var i = 0; i < kids.length; i++) for (var j = i + 1; j < kids.length; j++) {
        var a = rects[i], b = rects[j];
        if (!a.width || !a.height || !b.width || !b.height) continue;
        var ox = Math.min(a.right, b.right) - Math.max(a.left, b.left), oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (ox > 1 && oy > 1) out.push(["overlap", nm(kids[i]) + " / " + nm(kids[j]), "in " + nm(p) + " by " + f(ox) + "x" + f(oy)]);
      }
    });
  }

  function dur(s) { return s.split(",").map(function (x) { x = x.trim(); return x.slice(-2) === "ms" ? parseFloat(x) / 1000 : parseFloat(x) || 0; }); }
  function checkMotion(scope, out) {
    var all = [scope].concat([].slice.call(scope.querySelectorAll("*")));
    all.forEach(function (el) {
      ["", "::before", "::after"].forEach(function (ps) {
        A.n++;
        var cs = getComputedStyle(el, ps || null);
        if (ps && (cs.content === "none" || cs.content === "normal" || cs.display === "none")) return;
        var an = cs.animationName.split(",").map(function (x) { return x.trim(); }), ad = dur(cs.animationDuration);
        an.forEach(function (x, i) { if (x !== "none" && x !== "sg-spin" && (ad[i % ad.length] || 0) > 0.011) out.push(["motion-animation", nm(el) + ps, x + " " + ad[i % ad.length] + "s"]); });
        var tp = cs.transitionProperty, td = dur(cs.transitionDuration);
        if (tp !== "none" && Math.max.apply(null, td) > 0.011) out.push(["motion-transition", nm(el) + ps, tp.slice(0, 40) + " " + Math.max.apply(null, td) + "s"]);
      });
    });
    if (getComputedStyle(document.documentElement).scrollBehavior === "smooth") out.push(["motion-scroll", "html", "scroll-behavior smooth"]);
  }

  function sig(el) {
    var c = getComputedStyle(el), mark = el.querySelector(".sg-menu__mark"), kid = el.firstElementChild;
    var extra = mark ? getComputedStyle(mark, "::after").content + getComputedStyle(mark, "::after").borderRightWidth : "";
    if (kid && el.tagName === "TD") extra += getComputedStyle(kid).backgroundColor + getComputedStyle(kid).color + getComputedStyle(kid).boxShadow;
    return [c.color, c.backgroundColor, c.borderTopColor, c.borderTopWidth, c.borderBottomColor, c.borderBottomWidth, c.outlineStyle, c.outlineWidth, c.textDecorationLine, c.fontWeight, c.boxShadow === "none" ? "" : "shadow", getComputedStyle(el, "::before").content !== "none" ? getComputedStyle(el, "::before").backgroundColor : "", extra].join("|");
  }
  function checkForced(scope, out) {
    var SEL = '[aria-selected="true"], [aria-checked="true"], [aria-current="page"], [aria-current="true"], [aria-pressed="true"], [aria-expanded="true"]:not([aria-haspopup]), input:checked';
    scope.querySelectorAll(SEL).forEach(function (el) {
      A.n++;
      if (!vis(el)) return;
      var target = el.matches("input") && el.closest("label") ? el.closest("label") : el;
      var group = target.parentElement;
      var sibs = [].slice.call(group.children).filter(function (s) { return s !== target && s.tagName === target.tagName && vis(s) && s.className === target.className.replace(/\s*is-current/, ""); });
      if (el.matches("input")) {
        var pc = getComputedStyle(el, "::before"), ps = getComputedStyle(el.nextElementSibling || el);
        var boxes = [].slice.call(target.querySelectorAll(".sg-choice__box, .sg-choice__mark, .sg-choice__track, .sg-choice__thumb"));
        if (!boxes.length) return;
        var on = boxes.map(function (b) { return sig(b) + getComputedStyle(b, "::after").content + getComputedStyle(b, "::after").borderTopWidth + getComputedStyle(b, "::after").backgroundColor; }).join("#");
        var inp = el.checked; el.checked = !inp;
        var off = boxes.map(function (b) { return sig(b) + getComputedStyle(b, "::after").content + getComputedStyle(b, "::after").borderTopWidth + getComputedStyle(b, "::after").backgroundColor; }).join("#");
        el.checked = inp;
        if (on === off) out.push(["forced-colors-state", nm(target), "checked looks the same as unchecked"]);
        return;
      }
      if (!sibs.length) return;
      var s0 = sig(target), tl = getComputedStyle(group, "::before"), same = sibs.every(function (s) { return sig(s) === s0; });
      var pill = getComputedStyle(group, "::before");
      if (same && !(pill.content !== "none" && pill.content !== "normal" && pill.borderTopWidth !== "0px")) out.push(["forced-colors-state", nm(target), "selected looks the same as its siblings"]);
    });
    var tgt = scope.querySelectorAll(CTRL);
    for (var i = 0; i < tgt.length && i < 400; i++) {
      var el = tgt[i];
      if (!vis(el) || el.disabled || hidden(el) || el.matches("input[type=checkbox], input[type=radio]")) continue;
      A.n++;
      try { el.focus({ focusVisible: true, preventScroll: true }); } catch (e) { el.focus(); }
      if (document.activeElement !== el) continue;
      var cs = getComputedStyle(el), real = cs.outlineStyle !== "none" && px(cs.outlineWidth) >= 2;
      var viaShadow = cs.boxShadow !== "none", viaBorder = false;
      el.blur();
      if (!real && !viaShadow && !el.matches('.sg-field__input, .sg-tokenfield__input, .sg-select__trigger, .sg-datepicker input')) out.push(["forced-colors-focus", nm(el), "real keyboard focus draws no outline"]);
    }
  }

  function clearAnim(on) {
    var st = document.getElementById("__sg_noanim");
    if (on && !st) { st = document.createElement("style"); st.id = "__sg_noanim"; st.textContent = "*,::before,::after{transition:none!important;animation:none!important}html{scroll-behavior:auto!important}"; document.head.appendChild(st); }
    if (!on && st) st.remove();
  }

  function runChecks(scope, stage, o, out) {
    if (o.overflow) { checkOverflow(scope, stage, out); checkScrollers(scope, out, o.skipEnds); checkText(scope, out); }
    if (o.overlap) checkOverlap(scope, out);
    if (o.targets) checkTargets(scope, o.coarse, out);
    if (o.motion) checkMotion(scope, out);
    if (o.forced) checkForced(scope, out);
  }

  var LONG = function (n) { var s = ""; while (s.length < n) s += "Abcdefghij"; return s.slice(0, n); };
  function mutateText(root, fn) {
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n, list = [];
    while ((n = w.nextNode())) { if (n.nodeValue.trim() && n.parentElement.closest("[class*=sg-]") && !n.parentElement.closest("svg, script, style, code, kbd, [aria-hidden=true]")) list.push(n); }
    list.forEach(function (t) { t.nodeValue = fn(t.nodeValue); });
  }
  function resize(root, mode) {
    var groups = [];
    root.querySelectorAll("*").forEach(function (p) {
      if (p.children.length < 2) return;
      var k = [].slice.call(p.children);
      var cls = k[0].className;
      if (typeof cls !== "string" || cls.indexOf("sg-") < 0) return;
      if (k.every(function (c) { return c.tagName === k[0].tagName && c.className === cls; })) groups.push(p);
    });
    groups.forEach(function (p) {
      var k = [].slice.call(p.children);
      if (mode === "one") k.slice(1).forEach(function (c) { c.remove(); });
      else { var last = k[k.length - 1]; for (var i = k.length; i < 50; i++) { var c = last.cloneNode(true); c.removeAttribute("id"); c.querySelectorAll("[id]").forEach(function (x) { x.removeAttribute("id"); }); p.appendChild(c); } }
    });
    return groups.length;
  }

  async function overlays(comp, o, out) {
    var vw = innerWidth, vh = innerHeight, ins = o.insets || { t: 0, r: 0, b: 0, l: 0 };
    function inside(el, what, strictInsets) {
      A.n++;
      if (!el || !vis(el)) { out.push(["overlay-missing", what, "did not appear"]); return null; }
      var r = el.getBoundingClientRect(), t = strictInsets ? ins : { t: 0, r: 0, b: 0, l: 0 };
      if (r.left < t.l - 0.5 || r.right > vw - t.r + 0.5 || r.top < t.t - 0.5 || r.bottom > vh - t.b + 0.5) out.push(["overlay-outside-viewport", what, "box " + f(r.left) + "," + f(r.top) + "," + f(r.right) + "," + f(r.bottom) + " viewport " + vw + "x" + vh + (strictInsets ? " insets " + JSON.stringify(ins) : "")]);
      return r;
    }
    function scrollOk(panel, what) {
      A.n++;
      var body = [panel].concat([].slice.call(panel.querySelectorAll("*"))).filter(function (e) { var c = getComputedStyle(e); return (c.overflowY === "auto" || c.overflowY === "scroll") && e.scrollHeight > e.clientHeight + 1; });
      var last = [].slice.call(panel.querySelectorAll(".sg-btn, .sg-menu__item")).filter(vis).pop();
      if (last) { var lr = last.getBoundingClientRect(); if (lr.bottom > vh + 0.5 && !body.length) out.push(["overlay-unreachable", what, "last control below viewport and nothing scrolls"]); }
    }
    var unc = document.createElement("style");
    unc.textContent = ".stage, .stage--contain{transform:none!important;overflow:visible!important;contain:none!important;filter:none!important}";
    document.head.appendChild(unc);
    var ex = document.querySelectorAll(".ex .stage");
    for (var i = 0; i < ex.length; i++) {
      var st = ex[i];
      var triggers = [].slice.call(st.querySelectorAll("[data-sg-popover], .sg-select__trigger, [data-sg-open], [data-sg-tooltip], .sg-nav__toggle, .sg-datepicker__toggle")).filter(vis);
      for (var j = 0; j < triggers.length; j++) {
        var t = triggers[j], what = comp + " " + nm(t);
        if (t.disabled || t.getAttribute("aria-disabled") === "true") continue;
        t.scrollIntoView({ block: "center", inline: "center", behavior: "instant" });
        await sleep(60);
        if (t.hasAttribute("data-sg-tooltip")) {
          if (S.tooltip) { S.tooltip.show(t); await sleep(40); inside(document.getElementById("sg-tooltip-live"), what + " tooltip", true); S.tooltip.hide && S.tooltip.hide(); }
          continue;
        }
        t.click(); await sleep(80);
        if (t.hasAttribute("data-sg-open")) {
          var m = document.getElementById(t.getAttribute("data-sg-open"));
          var panel = m && m.querySelector(".sg-modal__panel, .sg-dialog__panel");
          if (panel) { inside(panel, what + " panel", true); scrollOk(panel, what); }
          if (m && !m.hidden) { var cb = m.querySelector("[data-sg-close], .sg-modal__close, .sg-btn"); document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true })); await sleep(30); if (!m.hidden && S.modal) S.modal.close(m); if (!m.hidden && S.dialog && S.dialog.close) S.dialog.close(m); m.hidden = true; }
        } else if (t.classList.contains("sg-nav__toggle")) {
          var nav = t.closest(".sg-nav");
          if (nav) { nav.removeAttribute("style"); await sleep(30); }
          var menu = nav && nav.querySelector(".sg-nav__menu, .sg-nav__links");
          if (menu && nav.dataset.open === "true") { inside(menu, what + " menu", true); scrollOk(menu, what); t.click(); await sleep(40); }
        } else {
          var id = t.getAttribute("data-sg-popover") || t.getAttribute("aria-controls");
          var pop = id && document.getElementById(id);
          if (!pop && t.closest("[data-sg-datepicker]")) pop = t.closest("[data-sg-datepicker]").querySelector(".sg-datepicker__panel, .sg-popover, .sg-datepicker__calendar");
          if (pop) {
            inside(pop, what + " panel", true);
            scrollOk(pop, what);
            if (o.many) { var mn = pop.querySelector(".sg-menu"); if (mn) { for (var q = mn.children.length; q < 50; q++) mn.appendChild(mn.children[0].cloneNode(true)); window.dispatchEvent(new Event("resize")); await sleep(60); inside(pop, what + " panel with 50 items", true); scrollOk(pop, what + " (50 items)"); } }
          }
          document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true })); await sleep(40);
          if (t.getAttribute("aria-expanded") === "true") { t.click(); await sleep(40); }
        }
        await sleep(20);
      }
    }
    unc.remove();
    if (comp === "toast" && S.toast) {
      var kinds = [["success", "Saved", "Your changes are live."], ["danger", LONG(60), LONG(200)], ["info", "One line", ""]], made = [];
      kinds.forEach(function (k) { made.push(S.toast({ title: k[1], message: k[2], kind: k[0], duration: 0, action: { label: "Undo", onClick: function () {} } })); });
      await sleep(400);
      made.forEach(function (k, ix) { if (k && k.el && k.el.isConnected) { inside(k.el, "toast " + ix, true); var tr = k.el.getBoundingClientRect(); if (k.el.scrollWidth > k.el.clientWidth + 1) out.push(["toast-overflow", "toast " + ix, "content wider than the toast"]); } });
      var reg = document.querySelector(".sg-toasts");
      if (reg) { var rr = reg.getBoundingClientRect(); A.n++; if (rr.height > vh + 0.5) out.push(["overlay-outside-viewport", "toast stack", "taller than the viewport " + f(rr.height) + " > " + vh]); }
      made.forEach(function (k) { if (k && k.dismiss) k.dismiss(); });
      await sleep(300);
      document.querySelectorAll(".sg-toasts").forEach(function (n) { n.remove(); });
    }
  }

  A.run = async function (o) {
    S = window.Singularity;
    var out = [], comp = o.comp;
    clearAnim(!o.motion);
    A.n = 0;
    var errs = [];
    var onerr = function (e) { errs.push(String(e.message || e)); };
    window.addEventListener("error", onerr);
    var main = document.getElementById("view");
    A.n++;
    function page(where) {
      var d = document.documentElement;
      if (o.noPage) return;
      A.n++;
      if (d.scrollWidth > innerWidth + 1) out.push(["page-hscroll", where, "scrollWidth " + d.scrollWidth + " > " + innerWidth]);
    }
    var viewer = document.querySelector("[data-viewer]");
    var scopes = [];
    if (viewer) {
      var canvas = viewer.querySelector(".vw-canvas"), stage = viewer.querySelector(".vw-stage");
      var groups = [].slice.call(viewer.querySelectorAll(".vw-options [data-sel]"));
      var states = [[null, 0]];
      groups.forEach(function (g) { var items = g.querySelectorAll("[data-value]"); for (var k = 0; k < items.length; k++) states.push([g, k]); });
      var cap = o.quick ? 6 : 60;
      for (var si = 0; si < states.length && si < cap; si++) {
        var s = states[si];
        if (s[0]) { var it = s[0].querySelectorAll("[data-value]")[s[1]]; if (!it) continue; it.click(); await sleep(25); }
        var cv = viewer.querySelector(".vw-canvas"), stg = viewer.querySelector(".vw-stage"), o2 = Object.assign({}, o);
        var where = "viewer " + (s[0] ? s[0].getAttribute("data-sel") + "#" + s[1] : "default"), sub = [];
        runChecks(cv, stg, o2, sub);
        sub.forEach(function (x) { out.push([x[0], x[1], where + ": " + x[2]]); });
        page(where);
      }
      if (o.stress) {
        var txt = viewer.querySelectorAll("[data-text]");
        for (var ti = 0; ti < txt.length; ti++) {
          var inp = txt[ti], keep = inp.value;
          var variants = [["long60", LONG(60)], ["long200", LONG(200)], ["empty", ""]];
          for (var vi = 0; vi < variants.length; vi++) {
            inp.value = variants[vi][1]; inp.dispatchEvent(new Event("input", { bubbles: true })); await sleep(25);
            var cv2 = viewer.querySelector(".vw-canvas"), stg2 = viewer.querySelector(".vw-stage"), sub2 = [];
            runChecks(cv2, stg2, Object.assign({}, o, { targets: false, motion: false, forced: false, skipEnds: variants[vi][0] === "empty" }), sub2);
            sub2.forEach(function (x) { out.push([x[0], x[1], "viewer text '" + inp.getAttribute("data-text") + "' " + variants[vi][0] + ": " + x[2]]); });
            page("viewer " + variants[vi][0]);
          }
          inp.value = keep; inp.dispatchEvent(new Event("input", { bubbles: true })); await sleep(25);
        }
      }
    }
    var exs = [].slice.call(document.querySelectorAll(".ex .stage"));
    for (var ei = 0; ei < exs.length; ei++) {
      var e = exs[ei], title = (e.parentElement.querySelector("h3") || {}).textContent || "example " + ei, sub3 = [];
      runChecks(e, e, o, sub3);
      sub3.forEach(function (x) { out.push([x[0], x[1], "example '" + title + "': " + x[2]]); });
      page("example '" + title + "'");
      if (o.stress) {
        var modes = [["long60", function (r) { mutateText(r, function () { return LONG(60); }); }], ["long200", function (r) { mutateText(r, function () { return LONG(200); }); }], ["empty", function (r) { mutateText(r, function () { return ""; }); }], ["one", function (r) { resize(r, "one"); }], ["many", function (r) { resize(r, "many"); }]];
        for (var mi = 0; mi < modes.length; mi++) {
          var clone = e.cloneNode(true);
          clone.querySelectorAll("[id]").forEach(function (x) { x.removeAttribute("id"); });
          e.parentNode.insertBefore(clone, e.nextSibling);
          try { S.initAll(clone); } catch (err) {}
          modes[mi][1](clone);
          await sleep(60);
          var sub4 = [];
          runChecks(clone, clone, Object.assign({}, o, { targets: false, motion: false, forced: false, skipEnds: modes[mi][0] === "empty" }), sub4);
          sub4.forEach(function (x) { out.push([x[0], x[1], "example '" + title + "' " + modes[mi][0] + ": " + x[2]]); });
          page("example '" + title + "' " + modes[mi][0]);
          clone.remove();
        }
      }
    }
    if (o.overlays) await overlays(comp, o, out);
    page("end");
    window.removeEventListener("error", onerr);
    errs.forEach(function (m) { out.push(["js-error", comp, m]); });
    clearAnim(false);
    return JSON.stringify({ out: out, n: A.n });
  };
})();
