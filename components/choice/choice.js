(function () {
  var S = window.Singularity;

  function kids(parent) {
    var g = parent.closest(".sg-choice-group");
    return g ? S.$$(".sg-choice-group__items .sg-choice__input", g).filter(function (i) { return !i.disabled; }) : [];
  }
  function syncParent(parent) {
    var k = kids(parent), on = k.filter(function (i) { return i.checked; }).length;
    parent.checked = k.length > 0 && on === k.length;
    parent.indeterminate = on > 0 && on < k.length;
  }

  function wire(g) {
    var bad = g.getAttribute("data-invalid") === "true";
    var m = g.querySelector(bad ? ".sg-field__error" : ".sg-field__help");
    if (!m) return;
    if (!m.id) m.id = S.uid("sg-gm");
    S.$$(".sg-choice__input", g).forEach(function (i) {
      if (i.hasAttribute("aria-describedby") && !i.hasAttribute("data-sg-described")) return;
      i.setAttribute("aria-describedby", m.id);
      i.setAttribute("data-sg-described", "");
      if (bad) i.setAttribute("aria-invalid", "true"); else i.removeAttribute("aria-invalid");
    });
  }

  S.register(function (root) {
    S.$$(".sg-choice__input[data-indeterminate]", root).forEach(function (i) { i.indeterminate = true; });
    S.$$(".sg-choice__input[data-sg-parent]", root).forEach(syncParent);
    S.$$(".sg-choice-group[data-required=\"true\"] input[type=\"radio\"]", root).forEach(function (r) { r.required = true; });
    S._each("choice", ".sg-choice-group", root, function (g) {
      var legend = g.querySelector(".sg-choice-group__legend");
      if (legend && g.tagName !== "FIELDSET" && !g.getAttribute("role")) {
        if (!legend.id) legend.id = S.uid("sg-lg");
        g.setAttribute("role", "group");
        g.setAttribute("aria-labelledby", legend.id);
      }
      wire(g);
      if (window.MutationObserver && S.claim(g, "choice")) {
        var obs = new MutationObserver(function () { wire(g); });
        obs.observe(g, { attributes: true, attributeFilter: ["data-invalid"] });
        S.own(g, function () { obs.disconnect(); });
      }
    });
  }, "choice");

  S.on(document, "change", function (e) {
    var i = e.target;
    if (!i.classList || !i.classList.contains("sg-choice__input")) return;
    if (i.hasAttribute("data-indeterminate")) { i.indeterminate = false; i.removeAttribute("data-indeterminate"); }
    if (i.hasAttribute("data-sg-parent")) {
      var on = i.checked;
      i.indeterminate = false;
      kids(i).forEach(function (k) { k.checked = on; });
    } else {
      var g = i.closest(".sg-choice-group");
      if (g) S.$$(".sg-choice__input[data-sg-parent]", g).forEach(syncParent);
    }
  });
})();
