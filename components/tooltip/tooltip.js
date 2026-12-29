(function () {
  var S = (window.Singularity = window.Singularity || {});
  var DEFAULT_DELAY_MS = 300, MULTILINE_AT = 40, TIP_GAP = 8;
  var tip, timer, current;
  /* Hover tooltips only where hover is real: on touch the tooltip would stick after a tap. Keyboard focus shows it everywhere. */
  var fine = function () { return S.mq("(hover: hover) and (pointer: fine)").matches; };
  function make() {
    if (tip) return tip;
    tip = document.createElement("div");
    tip.className = "sg-tooltip"; tip.setAttribute("role", "tooltip"); tip.id = "sg-tooltip-live";
    tip.addEventListener("mouseleave", function (e) { if (!current || !current.contains(e.relatedTarget)) hide(); });
    document.body.appendChild(tip);
    return tip;
  }
  function show(el) {
    var text = el.getAttribute("data-sg-tooltip");
    if (!text) return;
    make(); current = el;
    tip.textContent = text;
    tip.classList.toggle("sg-tooltip--multi", text.length > MULTILINE_AT || text.indexOf("\n") > -1);
    tip.style.top = "0px"; tip.style.left = "0px";
    S.position(el, tip, { placement: el.getAttribute("data-sg-placement") || "top", align: "center", gap: TIP_GAP });
    el.setAttribute("aria-describedby", tip.id);
    tip.setAttribute("data-open", "true");
  }
  function hide() {
    clearTimeout(timer);
    if (current) current.removeAttribute("aria-describedby");
    current = null;
    if (tip) tip.removeAttribute("data-open");
  }
  function target(e) { return e.target.closest && e.target.closest("[data-sg-tooltip]"); }
  S.on(document, "mouseover", function (e) {
    var el = target(e);
    if (!el || !fine() || el === current) return;
    clearTimeout(timer);
    var d = parseInt(el.getAttribute("data-sg-delay") || String(DEFAULT_DELAY_MS), 10);
    timer = setTimeout(function () { show(el); }, d);
  });
  S.on(document, "mouseout", function (e) {
    var el = target(e);
    if (!el || el.contains(e.relatedTarget)) return;
    if (tip && tip.contains(e.relatedTarget)) return;
    if (document.activeElement === el && el.matches(":focus-visible")) { clearTimeout(timer); return; }
    hide();
  });
  S.on(document, "focusin", function (e) {
    var el = target(e);
    if (el && e.target.matches(":focus-visible")) { clearTimeout(timer); show(el); }
  });
  S.on(document, "focusout", function (e) { if (target(e)) hide(); });
  S.on(document, "mousedown", function (e) { if (target(e)) hide(); });
  S.on(document, "keydown", function (e) { if (e.key === "Escape" && current) hide(); });
  S.on(window, "scroll", hide, true);
  function isOpen() { return !!(tip && tip.hasAttribute("data-open")); }
  S.layer(function (container) { return isOpen() && current && container.contains(current); });
  S.onDestroy(function (root, whole) { if (whole) { hide(); if (tip) { tip.remove(); tip = null; } } });
  S.tooltip = { show: show, hide: hide, isOpen: isOpen };
})();
