(function () {
  var S = window.Singularity;
  S.register(function (root) {
    S._each("tabs", ".sg-tabs", root, function (t) {
      if (!S.claim(t, "tabs")) return;
      var list = t.querySelector(".sg-tabs__list");
      var tabs = S.$$(".sg-tabs__tab", list), panels = S.$$(".sg-tabs__panel", t);
      list.setAttribute("role", "tablist");
      tabs.forEach(function (tab, i) {
        var p = panels[i];
        tab.setAttribute("role", "tab");
        if (!tab.id) tab.id = S.uid("sg-tab");
        if (p) { if (!p.id) p.id = tab.id + "-panel"; tab.setAttribute("aria-controls", p.id); p.setAttribute("role", "tabpanel"); p.setAttribute("aria-labelledby", tab.id); p.tabIndex = 0; }
      });
      function show(tab) {
        var idx = tabs.indexOf(tab);
        panels.forEach(function (p, i) { p.hidden = i !== idx; });
        var l = tab.parentNode; if (l.scrollWidth > l.clientWidth) l.scrollLeft = tab.offsetLeft - (l.clientWidth - tab.offsetWidth) / 2;
        S.emit(t, "change", { component: "tabs", index: idx, id: tab.id });
      }
      var pg = S.pillGroup(list, ".sg-tabs__tab", "aria-selected", show);
      var sel = list.querySelector('[aria-selected="true"]') || tabs[0];
      show(sel);
    });
  }, "tabs");
})();
