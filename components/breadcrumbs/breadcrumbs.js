(function () {
  var S = window.Singularity;
  var DOTS = '<svg class="sg-icon" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><circle cx="3.5" cy="8" r="1.25"/><circle cx="8" cy="8" r="1.25"/><circle cx="12.5" cy="8" r="1.25"/></svg>';
  var COLLAPSE_AT = 5;
  S.register(function (root) {
    S._each("breadcrumbs", ".sg-crumbs", root, function (c) {
      if (!S.claim(c, "breadcrumbs")) return;
      var items = S.$$(".sg-crumbs__item", c);
      if (items.length > 1) items[items.length - 2].classList.add("sg-crumbs__item--parent");
      if (items.length < COLLAPSE_AT) return;
      var hidden = items.slice(1, -2);
      hidden.forEach(function (i) { i.setAttribute("data-collapsible", "true"); });
      var li = document.createElement("li");
      li.className = "sg-crumbs__item sg-crumbs__ellipsis";
      li.innerHTML = '<button type="button" class="sg-btn sg-btn--ghost sg-btn--sm sg-btn--icon sg-crumbs__more" aria-expanded="false" aria-label="' + S.te("showHidden", { n: hidden.length }) + '">' + DOTS + "</button>";
      items[0].after(li);
      c.setAttribute("data-collapsed", "true");
      var b = li.querySelector("button");
      S.on(b, "click", function () {
        b.setAttribute("aria-expanded", "true");
        c.setAttribute("data-collapsed", "false");
        var first = c.querySelector('[data-collapsible="true"] a'); if (first) first.focus();
      }, false, c);
      S.own(c, function () { li.remove(); hidden.forEach(function (i) { i.removeAttribute("data-collapsible"); }); c.removeAttribute("data-collapsed"); });
    });
  }, "breadcrumbs");
})();
