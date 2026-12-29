(function () {
  var S = (window.Singularity = window.Singularity || {});
  var sheetMq = S.mq("(max-width: 39.99rem)");
  var EDGE_MARGIN = 8, DEFAULT_GAP = 8, MIN_MAX_HEIGHT = 96;
  var openList = [];

  function rtl(el) { return getComputedStyle(el).direction === "rtl"; }

  /* position:fixed is normally relative to the viewport, but an ancestor with transform, perspective, filter, contain or
     will-change:transform becomes the containing block for fixed children instead. So measure that ancestor's box and
     position inside it, otherwise a popover in a transformed card lands offset by the card's own position. */
  function fixedBox(el) {
    for (var p = el.parentElement; p && p !== document.documentElement; p = p.parentElement) {
      var cs = getComputedStyle(p);
      if ((cs.transform && cs.transform !== "none") || (cs.perspective && cs.perspective !== "none") || (cs.filter && cs.filter !== "none") || /paint|layout|strict|content/.test(cs.contain || "") || /transform/.test(cs.willChange || "")) {
        var r = p.getBoundingClientRect();
        return { x: r.left + p.clientLeft, y: r.top + p.clientTop, w: p.clientWidth, h: p.clientHeight };
      }
    }
    return null;
  }

  function safe(name) { return parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--sg-safe-" + name)) || 0; }

  S.position = function (anchor, el, o) {
    o = o || {};
    var gap = o.gap == null ? DEFAULT_GAP : o.gap, margin = EDGE_MARGIN, pad = o.margin == null ? margin : o.margin;
    var vw = document.documentElement.clientWidth, vh = document.documentElement.clientHeight;
    var ar = anchor.getBoundingClientRect(), box = getComputedStyle(el).position === "fixed" ? fixedBox(el) : null;
    if (box) { vw = box.w; vh = box.h; }
    var padT = Math.max(pad, box ? 0 : safe("top")), padB = Math.max(pad, box ? 0 : safe("bottom")), padL = Math.max(pad, box ? 0 : safe("left")), padR = Math.max(pad, box ? 0 : safe("right"));
    var ox = box ? box.x : 0, oy = box ? box.y : 0;
    var a = { left: ar.left - ox, right: ar.right - ox, top: ar.top - oy, bottom: ar.bottom - oy, width: ar.width, height: ar.height };
    el.style.maxHeight = ""; el.style.minWidth = ""; el.style.maxWidth = "";
    if (o.sameWidth) el.style.minWidth = Math.min(a.width, vw - padL - padR) + "px";
    if (el.offsetWidth > vw - padL - padR) { el.style.maxWidth = Math.max(vw - padL - padR, 0) + "px"; el.style.minWidth = Math.min(parseFloat(getComputedStyle(el).minWidth) || 0, vw - padL - padR) + "px"; }
    var t = el.getBoundingClientRect();
    var want = o.placement || "bottom", align = o.align || "start";
    var dir = rtl(el);
    var side = want === "start" ? (dir ? "right" : "left") : want === "end" ? (dir ? "left" : "right") : want;
    var opp = { top: "bottom", bottom: "top", left: "right", right: "left" };
    function room(s) {
      return s === "top" ? a.top - gap - padT : s === "bottom" ? vh - a.bottom - gap - padB : s === "left" ? a.left - gap - padL : vw - a.right - gap - padR;
    }
    function need(s) { return s === "top" || s === "bottom" ? t.height : t.width; }
    if (o.flip !== false && room(side) < need(side) && room(opp[side]) > room(side)) side = opp[side];
    var vertical = side === "top" || side === "bottom", top, left;
    if (vertical) {
      top = side === "bottom" ? a.bottom + gap : a.top - gap - t.height;
      var rs = dir && align !== "center";
      var al = align === "center" ? "center" : (align === "start") !== rs ? "start" : "end";
      left = al === "center" ? a.left + a.width / 2 - t.width / 2 : al === "start" ? a.left : a.right - t.width;
    } else {
      left = side === "right" ? a.right + gap : a.left - gap - t.width;
      top = align === "center" ? a.top + a.height / 2 - t.height / 2 : align === "end" ? a.bottom - t.height : a.top;
    }
    if (vertical) {
      var avail = room(side);
      if (t.height > avail) { el.style.maxHeight = Math.max(avail, MIN_MAX_HEIGHT) + "px"; t = el.getBoundingClientRect(); if (side === "top") top = a.top - gap - t.height; }
    } else if (top + t.height > vh - padB) {
      top = Math.max(padT, vh - padB - t.height);
    }
    if (t.height > vh - padT - padB) { el.style.maxHeight = Math.max(vh - padT - padB, 0) + "px"; t = el.getBoundingClientRect(); }
    left = Math.max(padL, Math.min(vw - t.width - padR, left));
    top = Math.max(padT, Math.min(vh - padB - t.height, top));
    el.style.top = top + "px"; el.style.left = left + "px";
    el.style.insetInlineStart = ""; el.style.right = "auto"; el.style.bottom = "auto";
    var name = side === "left" ? (dir ? "end" : "start") : side === "right" ? (dir ? "start" : "end") : side;
    el.setAttribute("data-placement", name);
    return name;
  };

  function sheet(el) { return sheetMq.matches && !el.classList.contains("sg-popover--static") && !el.closest("[data-sg-contained]"); }
  function focusable(el) {
    return S.$$('a[href],button:not([disabled]),input:not([disabled]),select,textarea,[tabindex]:not([tabindex="-1"])', el)[0];
  }
  function triggerOf(pop) { return pop._sgTrigger || document.querySelector('[data-sg-popover="' + pop.id + '"]'); }
  function place(pop) {
    var tr = triggerOf(pop);
    if (!tr || sheet(pop)) { ["top", "left", "right", "bottom", "maxHeight", "minWidth"].forEach(function (k) { pop.style[k] = ""; }); return; }
    S.position(tr, pop, { placement: pop.getAttribute("data-sg-placement") || tr.getAttribute("data-sg-placement") || "bottom", align: pop.getAttribute("data-sg-align") || tr.getAttribute("data-sg-align") || "start", sameWidth: pop.hasAttribute("data-sg-same-width"), flip: pop.getAttribute("data-sg-flip") !== "false", gap: parseInt(pop.getAttribute("data-sg-gap") || String(DEFAULT_GAP), 10) });
  }
  function reposition() { openList.forEach(place); }
  function isOpen(pop) { return pop.getAttribute("data-open") === "true"; }

  function open(pop, how) {
    if (isOpen(pop)) return;
    var tr = triggerOf(pop);
    pop._sgTrigger = tr;
    openList.slice().forEach(function (p) { if (!p.contains(tr) && !tr.contains(p)) close(p, false); });
    pop.hidden = false;
    place(pop);
    pop.setAttribute("data-open", "true");
    if (tr) tr.setAttribute("aria-expanded", "true");
    if (sheet(pop)) {
      var scrim = pop._sgScrim = document.createElement("div"); scrim.className = "sg-popover__scrim";
      scrim.addEventListener("click", function () { close(pop, true); });
      if (pop.parentNode) pop.parentNode.insertBefore(scrim, pop);
    }
    openList.push(pop);
    if (how !== "silent") {
      var m = pop.querySelector(".sg-menu");
      if (m && S.menu) S.menu.focusFirst(m, how === "last" ? "last" : how === "pointer" ? "none" : "first");
      else { var f = focusable(pop); if (!f) { pop.tabIndex = -1; f = pop; } f.focus({ preventScroll: true }); }
    }
    S.emit(pop, "open", {});
  }

  function close(pop, refocus) {
    if (!isOpen(pop)) return;
    var tr = pop._sgTrigger;
    pop.removeAttribute("data-open");
    pop.hidden = true;
    if (pop._sgScrim) { pop._sgScrim.remove(); pop._sgScrim = null; }
    if (tr) tr.setAttribute("aria-expanded", "false");
    openList = openList.filter(function (p) { return p !== pop; });
    if (refocus && tr) tr.focus();
    S.emit(pop, "close", {});
  }

  function toggle(pop, how) { isOpen(pop) ? close(pop, how !== "pointer") : open(pop, how); }

  function setup(tr) {
    if (!S.claim(tr, "popover")) return;
    var pop = document.getElementById(tr.getAttribute("data-sg-popover"));
    if (!pop) return;
    var hasMenu = pop.querySelector(".sg-menu");
    var lb = hasMenu && hasMenu.getAttribute("role") === "listbox";
    tr.setAttribute("aria-haspopup", tr.getAttribute("aria-haspopup") || (lb ? "listbox" : hasMenu ? "menu" : "dialog"));
    tr.setAttribute("aria-expanded", "false");
    tr.setAttribute("aria-controls", pop.id);
    if (!pop.hasAttribute("role") && !hasMenu) pop.setAttribute("role", "dialog");
    pop.hidden = !pop.hasAttribute("data-sg-open");
    pop._sgTrigger = tr;
    /* e.detail is 0 for a keyboard-triggered click and >0 for a pointer click: keyboard moves focus into the popover, pointer leaves it. */
    S.on(tr, "click", function (e) { if (tr.disabled || tr.getAttribute("aria-disabled") === "true") return; toggle(pop, e.detail === 0 ? "first" : "pointer"); }, false, tr);
    S.on(tr, "keydown", function (e) {
      if (!hasMenu || isOpen(pop)) return;
      if (e.key === "ArrowDown") { e.preventDefault(); open(pop, "first"); }
      else if (e.key === "ArrowUp") { e.preventDefault(); open(pop, "last"); }
    }, false, tr);
    S.own(tr, function () { if (isOpen(pop)) close(pop, false); });
    /* Open-by-default popovers wait one tick so the page has laid out before we measure the trigger. */
    if (pop.hasAttribute("data-sg-open")) { pop.removeAttribute("data-sg-open"); pop.hidden = true; setTimeout(function () { if (tr._sgInit) open(pop, "silent"); }); }
  }

  S.on(document, "keydown", function (e) {
    if (e.key !== "Escape" || !openList.length) return;
    var top = openList[openList.length - 1];
    if (e.defaultPrevented) return;
    e.preventDefault(); close(top, true);
  });
  S.layer(function (container) { return openList.some(function (p) { return container.contains(p); }); });
  S.onDestroy(function (root, whole) {
    openList.slice().forEach(function (p) { if (whole || root.contains(p)) close(p, false); });
  });
  S.on(document, "pointerdown", function (e) {
    openList.slice().forEach(function (p) {
      if (p.contains(e.target) || (p._sgTrigger && p._sgTrigger.contains(e.target))) return;
      if (e.target.closest && e.target.closest(".sg-menu--sub")) return;
      close(p, false);
    });
  });
  S.on(document, "focusin", function (e) {
    openList.slice().forEach(function (p) {
      if (p.contains(e.target) || (p._sgTrigger && p._sgTrigger.contains(e.target))) return;
      close(p, false);
    });
  });
  S.on(document, "sg:select", function (e) {
    var pop = e.target.closest && e.target.closest(".sg-popover");
    if (pop && !(e.detail && e.detail.keepOpen)) close(pop, true);
  });
  S.on(window, "resize", reposition);
  /* Capture phase: scroll does not bubble, and any scrolling ancestor can move the trigger. Scrolling inside an open popover itself must not reposition it. */
  S.on(window, "scroll", function (e) { if (!openList.some(function (p) { return p.contains(e.target); })) reposition(); }, true);
  /* Crossing the phone breakpoint switches popovers between anchored and sheet layout, so close them rather than leave one half-placed. */
  if (sheetMq.addEventListener) S.on(sheetMq, "change", function () { openList.slice().forEach(function (p) { close(p, false); }); });

  S.popover = { init: setup, open: open, close: close, toggle: toggle, isOpen: isOpen, reposition: reposition };
  S.register(function (root) { S._each("popover", "[data-sg-popover]", root, setup); }, "popover");
})();
