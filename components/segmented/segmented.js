(function () {
  var S = window.Singularity;
  function moveThumb(group, item) {
    if (!item) return;
    var g = group.getBoundingClientRect(), r = item.getBoundingClientRect();
    group.style.setProperty("--sg-x", (r.left - g.left - group.clientLeft + group.scrollLeft) + "px");
    group.style.setProperty("--sg-w", r.width + "px");
  }
  S.pillGroup = function (group, itemSel, selAttr, onSelect) {
    if (group._sgPill) return group._sgPill;
    function items() { return S.$$(itemSel, group).filter(function (i) { return !i.disabled && i.getAttribute("aria-disabled") !== "true"; }); }
    function selected() { return group.querySelector(itemSel + "[" + selAttr + '="true"]'); }
    function reveal(item) {
      if (group.scrollWidth <= group.clientWidth + 1) return;
      var g = group.getBoundingClientRect(), r = item.getBoundingClientRect(), pad = parseFloat(getComputedStyle(group).paddingLeft) || 0;
      var behind = r.left - (g.left + group.clientLeft + pad), ahead = r.right - (g.right - group.clientLeft - pad);
      if (behind < 0) group.scrollBy({ left: behind, behavior: "auto" });
      else if (ahead > 0) group.scrollBy({ left: ahead, behavior: "auto" });
      var room = group.scrollWidth - group.clientWidth, rtl = getComputedStyle(group).direction === "rtl";
      if (!item.nextElementSibling) group.scrollLeft = rtl ? -room : room;
      else if (!item.previousElementSibling) group.scrollLeft = 0;
    }
    function sync() {
      var sel = selected();
      moveThumb(group, sel);
      group.setAttribute("data-sg-ready", "");
    }
    function select(item, focus) {
      S.$$(itemSel, group).forEach(function (i) {
        var on = i === item;
        i.setAttribute(selAttr, on ? "true" : "false");
        i.tabIndex = on ? 0 : -1;
      });
      if (focus) item.focus({ preventScroll: true });
      sync();
      reveal(item);
      onSelect(item);
    }
    group._sgSelect = select;
    S.on(group, "click", function (e) {
      var i = e.target.closest(itemSel);
      if (i && group.contains(i) && !i.disabled && i.getAttribute("aria-disabled") !== "true") select(i, false);
    }, false, group);
    S.on(group, "keydown", function (e) {
      var list = items(), cur = list.indexOf(document.activeElement), n = list.length;
      if (cur < 0) return;
      var next = null;
      var horiz = group.getAttribute("aria-orientation") !== "vertical";
      if (e.key === (horiz ? "ArrowRight" : "ArrowDown")) next = list[(cur + 1) % n];
      else if (e.key === (horiz ? "ArrowLeft" : "ArrowUp")) next = list[(cur - 1 + n) % n];
      else if (e.key === "Home") next = list[0];
      else if (e.key === "End") next = list[n - 1];
      if (next) { e.preventDefault(); select(next, true); }
    }, false, group);
    var cur = selected() || items()[0];
    S.$$(itemSel, group).forEach(function (i) { i.tabIndex = i === cur ? 0 : -1; });
    if (cur && !selected()) cur.setAttribute(selAttr, "true");
    sync();
    function resync() { sync(); var s = selected(); if (s) reveal(s); sync(); }
    S.on(window, "resize", resync, false, group);
    if (window.ResizeObserver) { var ro = new ResizeObserver(resync); ro.observe(group); S.own(group, function () { ro.disconnect(); }); }
    /* Web fonts change label widths after first paint, so measure the thumb again once they have loaded. */
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(sync);
    S.own(group, function () { group._sgPill = null; group._sgSelect = null; group.removeAttribute("data-sg-ready"); });
    return (group._sgPill = { sync: sync });
  };
  S.register(function (root) {
    S._each("segmented", ".sg-segmented", root, function (g) {
      if (!S.claim(g, "segmented")) return;
      if (!g.getAttribute("role")) g.setAttribute("role", "radiogroup");
      S.pillGroup(g, ".sg-segmented__item", "aria-checked", function (item) {
        S.emit(g, "change", { component: "segmented", value: item.getAttribute("data-value") || item.textContent.trim() });
      });
    });
  }, "segmented");
})();
