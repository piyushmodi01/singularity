(function () {
  var S = (window.Singularity = window.Singularity || {});
  var uid = 0;
  function setup(w) {
    if (!S.claim(w, "select")) return;
    var trig = w.querySelector(".sg-select__trigger"), pop = w.querySelector(".sg-popover"), menu = w.querySelector(".sg-menu");
    var val = w.querySelector(".sg-select__value"), hidden = w.querySelector('input[type="hidden"]'), label = w.querySelector(".sg-field__label");
    var id = "sg-sel-" + (++uid);
    trig.id = trig.id || id; pop.id = pop.id || id + "-pop"; menu.id = menu.id || id + "-list";
    label.id = label.id || id + "-label"; val.id = val.id || id + "-value";
    trig.setAttribute("data-sg-popover", pop.id);
    trig.setAttribute("aria-labelledby", label.id + " " + val.id);
    pop.setAttribute("data-sg-same-width", ""); pop.setAttribute("data-sg-gap", "4");
    menu.setAttribute("role", "listbox"); menu.setAttribute("aria-labelledby", label.id);
    if (S.popover) S.popover.init(trig);
    var opts = S.$$(".sg-menu__item", menu);
    opts.forEach(function (o) {
      o.setAttribute("role", "option");
      if (!o.hasAttribute("aria-selected")) o.setAttribute("aria-selected", "false");
      if (!o.querySelector(".sg-menu__mark")) {
        var m = document.createElement("span"); m.className = "sg-menu__mark"; m.setAttribute("aria-hidden", "true");
        var t = document.createElement("span"); t.className = "sg-menu__text";
        while (o.firstChild) t.appendChild(o.firstChild);
        o.appendChild(m); o.appendChild(t);
      }
    });
    function sync() {
      var inv = w.getAttribute("data-invalid") === "true";
      inv ? trig.setAttribute("aria-invalid", "true") : trig.removeAttribute("aria-invalid");
    }
    function render() {
      var sel = opts.filter(function (o) { return o.getAttribute("aria-selected") === "true"; })[0];
      var text = sel ? sel.textContent.trim() : "";
      val.textContent = text;
      w.setAttribute("data-filled", text ? "true" : "false");
      if (hidden) hidden.value = sel ? (sel.getAttribute("data-value") || text) : "";
      sync();
    }
    S.on(pop, "sg:open", function () { w.setAttribute("data-open", "true"); }, false, w);
    S.on(pop, "sg:close", function () { w.setAttribute("data-open", "false"); }, false, w);
    S.on(pop, "sg:select", function (e) {
      render();
      S.emit(w, "change", { component: "select", value: hidden ? hidden.value : val.textContent });
      e.stopPropagation();
      S.popover.close(pop, true);
    }, false, w);
    S.on(trig, "keydown", function (e) {
      if (e.key.length !== 1 || e.metaKey || e.ctrlKey || e.altKey || e.key === " " || S.popover.isOpen(pop)) return;
      var k = e.key.toLowerCase();
      var hit = S.menu.items(menu).filter(function (o) { return o.textContent.trim().toLowerCase().indexOf(k) === 0; })[0];
      if (!hit) return;
      e.preventDefault();
      S.popover.open(pop, "silent");
      hit.focus();
    }, false, w);
    var obs = new MutationObserver(sync);
    obs.observe(w, { attributes: true, attributeFilter: ["data-invalid"] });
    S.own(w, function () { obs.disconnect(); });
    render();
  }
  S.register(function (root) { S._each("select", ".sg-select", root, setup); }, "select");
})();
