(function () {
  var S = window.Singularity, stack = [];
  var FOCUSABLE = 'a[href],button:not([disabled]),input:not([disabled]):not([type="hidden"]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';
  var ROOT = ".sg-modal,.sg-dialog";
  function pre(m) { return m.classList.contains("sg-dialog") ? "sg-dialog" : "sg-modal"; }
  function part(m, n) { return m.querySelector("." + pre(m) + "__" + n); }
  function isInline(m) { return m.classList.contains("sg-modal--inline") || m.classList.contains("sg-dialog--inline"); }
  function closable(m) { return m.getAttribute("data-closable") !== "false" && !m.hasAttribute("data-persistent"); }
  /* Make everything outside the open modal inert, level by level up to <body>, so focus and screen readers stay inside it.
     data-sg-inert marks only what we set, so we never clear an inert attribute the page put there itself. */
  function inertSiblings(m, on) {
    var n = m;
    while (n && n !== document.body) {
      Array.prototype.forEach.call(n.parentNode.children, function (s) {
        if (s === n || s.tagName === "SCRIPT" || s.tagName === "STYLE") return;
        if (on) { if (!s.hasAttribute("inert")) { s.setAttribute("inert", ""); s.setAttribute("data-sg-inert", ""); } }
        else if (s.hasAttribute("data-sg-inert")) { s.removeAttribute("inert"); s.removeAttribute("data-sg-inert"); }
      });
      n = n.parentNode;
    }
  }
  function initialFocus(m) {
    var f = m.querySelector("[autofocus],[data-sg-initial]");
    if (f) return f;
    var isDialog = pre(m) === "sg-dialog" || m.classList.contains("sg-modal--confirm");
    var actions = part(m, pre(m) === "sg-dialog" ? "actions" : "footer");
    if (isDialog) return (actions && (actions.querySelector(".sg-btn--secondary,.sg-btn--ghost") || S.$$(FOCUSABLE, actions)[0])) || part(m, "panel");
    return S.$$(FOCUSABLE, part(m, "body"))[0] || S.$$(FOCUSABLE, actions)[0] || part(m, "close") || part(m, "panel");
  }
  function open(m, opener) {
    if (typeof m === "string") m = document.getElementById(m);
    if (!m || !m.hidden) return;
    m._opener = opener || document.activeElement;
    m.hidden = false;
    /* Stacked modals each sit one step above the last, so a modal opened from a modal is on top. */
    m.style.zIndex = "calc(var(--layer-modal) + " + stack.length + ")";
    stack.push(m);
    inertSiblings(m, true);
    document.body.style.overflow = "hidden";
    var p = part(m, "panel"); p.tabIndex = -1;
    var alert = pre(m) === "sg-dialog" || m.classList.contains("sg-modal--confirm");
    if (!p.hasAttribute("role")) p.setAttribute("role", alert ? "alertdialog" : "dialog");
    p.setAttribute("aria-modal", "true");
    var t = part(m, "title");
    if (t) { if (!t.id) t.id = m.id ? m.id + "-title" : S.uid("sg-modal-title"); p.setAttribute("aria-labelledby", t.id); }
    var d = part(m, "desc"); if (d) { if (!d.id) d.id = m.id ? m.id + "-desc" : S.uid("sg-modal-desc"); p.setAttribute("aria-describedby", d.id); }
    var b = part(m, "body");
    if (b && b.scrollHeight > b.clientHeight && !b.hasAttribute("tabindex")) { b.tabIndex = 0; if (t) b.setAttribute("aria-labelledby", t.id); b.setAttribute("role", "region"); }
    var f = initialFocus(m);
    /* Focus on the next tick: the panel was display:none a moment ago and cannot take focus until the browser has laid it out. */
    setTimeout(function () { (f || p).focus(); }, 0);
    S.emit(m, "open", {});
  }
  function close(m) {
    if (typeof m === "string") m = document.getElementById(m);
    if (!m) return;
    if (isInline(m)) { S.emit(m, "close", {}); return; }
    if (m.hidden) return;
    m.hidden = true;
    inertSiblings(m, false);
    stack = stack.filter(function (x) { return x !== m; });
    if (!stack.length) document.body.style.overflow = "";
    if (m._opener && m._opener.focus && document.contains(m._opener)) m._opener.focus();
    S.emit(m, "close", {});
  }
  S.modal = { open: open, close: close };
  S.onDestroy(function (root, whole) {
    stack.slice().forEach(function (m) { if (whole || root.contains(m)) close(m); });
  });
  S.on(document, "click", function (e) {
    var o = e.target.closest("[data-sg-open]");
    if (o) { e.preventDefault(); open(o.getAttribute("data-sg-open"), o); return; }
    var c = e.target.closest("[data-sg-close]");
    if (c) { close(c.closest(ROOT)); return; }
    var sc = e.target.classList && (e.target.classList.contains("sg-modal__scrim") || e.target.classList.contains("sg-dialog__scrim")) && e.target;
    if (sc) {
      var m = sc.closest(ROOT);
      if (pre(m) === "sg-modal" && closable(m)) close(m);
    }
  });
  /* Layered Escape: the innermost open layer closes first. A popover, menu, date picker or tooltip inside the modal consumes the key
     (defaultPrevented, or still open here), so Escape closes only that, and the modal closes on the next press. */
  S.on(document, "keydown", function (e) {
    var m = stack[stack.length - 1];
    if (!m) return;
    if (e.key === "Escape") {
      if (!e.defaultPrevented && !S.innerLayerOpen(m) && closable(m)) { e.preventDefault(); close(m); }
      return;
    }
    if (e.key !== "Tab") return;
    var p = part(m, "panel");
    var f = S.$$(FOCUSABLE, p).filter(function (x) { return x.getClientRects().length > 0; });
    if (!f.length) { e.preventDefault(); p.focus(); return; }
    var first = f[0], last = f[f.length - 1], a = document.activeElement;
    if (e.shiftKey && (a === first || a === p || !p.contains(a))) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && (a === last || !p.contains(a))) { e.preventDefault(); first.focus(); }
  });
})();
