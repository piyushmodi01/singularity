(function () {
  var S = window.Singularity;
  function triggers(acc) {
    return S.$$(".sg-accordion__trigger", acc).filter(function (t) { return t.closest(".sg-accordion") === acc && !t.disabled; });
  }
  /* Mirror aria-expanded onto the item so CSS can open the panel in browsers without :has() (see accordion.css). */
  function expand(t, on) {
    t.setAttribute("aria-expanded", on ? "true" : "false");
    var item = t.closest(".sg-accordion__item");
    if (item) item.setAttribute("data-open", on ? "true" : "false");
  }
  function toggle(t) {
    var acc = t.closest(".sg-accordion");
    var open = t.getAttribute("aria-expanded") !== "true";
    if (open && !acc.hasAttribute("data-multiple")) {
      triggers(acc).forEach(function (o) { if (o !== t) expand(o, false); });
    }
    expand(t, open);
    S.emit(acc, "accordion-toggle", { trigger: t, open: open });
  }
  S.on(document, "click", function (e) {
    var t = e.target.closest && e.target.closest(".sg-accordion__trigger");
    if (t && !t.disabled) toggle(t);
  });
  S.on(document, "keydown", function (e) {
    var t = e.target.closest && e.target.closest(".sg-accordion__trigger");
    if (!t) return;
    var list = triggers(t.closest(".sg-accordion")), i = list.indexOf(t), n = list.length, to = -1;
    if (e.key === "ArrowDown") to = (i + 1) % n;
    else if (e.key === "ArrowUp") to = (i - 1 + n) % n;
    else if (e.key === "Home") to = 0;
    else if (e.key === "End") to = n - 1;
    if (to < 0) return;
    e.preventDefault();
    list[to].focus();
  });
  S.register(function (root) {
    S._each("accordion", ".sg-accordion__trigger", root, function (t) { expand(t, t.getAttribute("aria-expanded") === "true"); });
  }, "accordion");
})();
