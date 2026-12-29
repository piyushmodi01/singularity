(function () {
  var S = window.Singularity;
  var AUTOHIDE_AFTER_PX = 120, SCROLL_DEADZONE_PX = 8, SPY_SLACK_PX = 24, SPY_NUDGE_PX = 4, END_SLACK_PX = 2, FIT_SLACK_PX = 1;
  var NAV_OFFSET = "calc(var(--control-lg) + var(--space-24))";
  function fit(n) {
    var bar = n.querySelector(".sg-nav__bar");
    if (!bar || n.getAttribute("data-compact") === "true") return;
    n.removeAttribute("data-fit");
    var links = n.querySelector(".sg-nav__links");
    if (bar.scrollWidth > bar.clientWidth + FIT_SLACK_PX || (links && links.scrollWidth > links.clientWidth + FIT_SLACK_PX)) n.setAttribute("data-fit", "compact");
  }
  function navSetup(n) {
    if (!S.claim(n, "nav")) return;
    fit(n);
    if (window.ResizeObserver) { var ro = new ResizeObserver(function () { fit(n); }); ro.observe(n); var b = n.querySelector(".sg-nav__bar"); if (b) ro.observe(b); S.own(n, function () { ro.disconnect(); }); }
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { fit(n); });
    var toggle = n.querySelector(".sg-nav__toggle"), last = window.scrollY;
    if (toggle) {
      toggle.setAttribute("aria-expanded", n.getAttribute("data-open") === "true" ? "true" : "false");
      S.on(toggle, "click", function () {
        var open = n.getAttribute("data-open") !== "true";
        n.setAttribute("data-open", open ? "true" : "false"); toggle.setAttribute("aria-expanded", String(open));
      }, false, n);
      S.on(n, "keydown", function (e) { if (e.key === "Escape" && n.getAttribute("data-open") === "true") { e.preventDefault(); n.setAttribute("data-open", "false"); toggle.setAttribute("aria-expanded", "false"); toggle.focus(); } }, false, n);
      /* Close the open menu on an outside click. A click that started before this nav was set up (the one that may have just inserted it)
         has a timeStamp at or before t0 and must not close it, so ignore events no newer than init. */
      var t0 = performance.now();
      var away = S.on(document, "click", function (e) {
        if (!n.isConnected) { S.off(away); return; }
        if (e.timeStamp <= t0) return;
        if (!n.contains(e.target) && n.getAttribute("data-open") === "true") { n.setAttribute("data-open", "false"); toggle.setAttribute("aria-expanded", "false"); }
      }, false, n);
    }
    if (n.hasAttribute("data-autohide")) {
      document.documentElement.style.setProperty("--sg-nav-offset", NAV_OFFSET);
      S.on(window, "scroll", function () {
        var y = window.scrollY, dy = y - last;
        if (Math.abs(dy) < SCROLL_DEADZONE_PX) return;
        var focusInside = n.contains(document.activeElement), open = n.getAttribute("data-open") === "true";
        var hide = y > AUTOHIDE_AFTER_PX && dy > 0 && !focusInside && !open;
        n.setAttribute("data-hidden", hide ? "true" : "false");
        document.documentElement.style.setProperty("--sg-nav-offset", hide ? "0px" : NAV_OFFSET);
        last = y;
      }, { passive: true }, n);
      S.on(n, "focusin", function () { n.setAttribute("data-hidden", "false"); document.documentElement.style.setProperty("--sg-nav-offset", NAV_OFFSET); }, false, n);
      S.own(n, function () { document.documentElement.style.removeProperty("--sg-nav-offset"); n.removeAttribute("data-hidden"); });
    }
  }
  function subSetup(s) {
    if (!S.claim(s, "subnav")) return;
    var links = S.$$(".sg-subnav__link", s);
    var map = links.map(function (a) { return document.getElementById((a.getAttribute("href") || "").split("/").pop().replace(/^#/, "")); });
    var shown = -1;
    function mark(i, quiet) {
      links.forEach(function (a, j) { if (j === i) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
      if (links[i] && s.scrollWidth > s.clientWidth) s.scrollLeft = links[i].offsetLeft - (s.clientWidth - links[i].offsetWidth) / 2;
      if (i !== shown) { shown = i; if (!quiet && map[i]) S.emit(s, "section", { id: map[i].id, index: i }); }
    }
    function offset() { return Math.max(parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0, (s.offsetHeight || 0) + SPY_SLACK_PX) + SPY_NUDGE_PX; }
    function spy() {
      if (!s.isConnected) { S.off(spyOn); return; }
      var y = offset(), cur = 0, end = window.scrollY > 0 && window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - END_SLACK_PX;
      map.forEach(function (sec, i) { if (sec && sec.getBoundingClientRect().top <= y) cur = i; });
      if (end) map.forEach(function (sec, i) { if (sec) cur = i; });
      mark(cur);
    }
    var spyOn = S.on(window, "scroll", spy, { passive: true }, s);
    links.forEach(function (a, i) { S.on(a, "click", function () { mark(i, true); }, false, s); });
    spy();
  }
  S.register(function (root) { S._each("nav", ".sg-nav", root, navSetup); S._each("subnav", ".sg-subnav[data-sg-spy]", root, subSetup); }, "nav");
})();
