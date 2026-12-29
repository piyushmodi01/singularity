(function () {
  var S = (window.Singularity = window.Singularity || {});
  var phoneMq = S.mq("(max-width: 39.99rem)");
  var HOVER_OPEN_MS = 120, TYPEAHEAD_RESET_MS = 600, SUBMENU_MARGIN = 8;
  var buf = "", bufT;

  function items(menu) {
    return S.$$(".sg-menu__item", menu).filter(function (i) {
      return i.closest(".sg-menu") === menu && i.getAttribute("aria-disabled") !== "true" && !i.hidden;
    });
  }
  function isListbox(menu) { return menu.getAttribute("role") === "listbox"; }
  function subOf(item) {
    var id = item.getAttribute("aria-controls");
    return id ? document.getElementById(id) : null;
  }
  function rove(menu, item) {
    S.$$(".sg-menu__item", menu).forEach(function (i) { if (i.closest(".sg-menu") === menu) i.tabIndex = -1; });
    if (item) { item.tabIndex = 0; item.focus({ preventScroll: false }); }
  }
  function openSub(item, focus) {
    var sub = subOf(item);
    if (!sub || item.getAttribute("aria-disabled") === "true") return;
    var parent = item.closest(".sg-menu");
    items(parent).forEach(function (o) { if (o !== item && subOf(o)) closeSub(o); });
    sub.hidden = false;
    item.setAttribute("aria-expanded", "true");
    if (!phoneMq.matches && S.position) {
      S.position(item, sub, { placement: "end", align: "start", gap: 0, margin: SUBMENU_MARGIN });
      var mr = parent.getBoundingClientRect(), ir = item.getBoundingClientRect(), sr = sub.getBoundingClientRect(), side = sr.left >= ir.right - 1 ? "r" : sr.right <= ir.left + 1 ? "l" : "";
      if (side === "r") sub.style.left = sr.left + (mr.right - ir.right) + "px";
      else if (side === "l") sub.style.left = sr.left - (ir.left - mr.left) + "px";
    }
    if (focus) rove(sub, items(sub)[0]);
  }
  function closeSub(item, focus) {
    var sub = subOf(item);
    if (!sub || sub.hidden) return;
    S.$$(".sg-menu__item[aria-expanded='true']", sub).forEach(function (o) { closeSub(o); });
    sub.hidden = true;
    item.setAttribute("aria-expanded", "false");
    if (focus) rove(item.closest(".sg-menu"), item);
  }

  function activate(item, menu) {
    if (item.getAttribute("aria-disabled") === "true") return;
    if (subOf(item)) { item.getAttribute("aria-expanded") === "true" ? closeSub(item) : openSub(item, true); return; }
    var role = item.getAttribute("role");
    if (role === "menuitemcheckbox") item.setAttribute("aria-checked", item.getAttribute("aria-checked") === "true" ? "false" : "true");
    else if (role === "menuitemradio") {
      var scope = item.closest('[role="group"]') || menu;
      S.$$('[role="menuitemradio"]', scope).forEach(function (r) { if (r.closest(".sg-menu") === menu) r.setAttribute("aria-checked", r === item ? "true" : "false"); });
    } else if (role === "option") {
      S.$$('[role="option"]', menu).forEach(function (r) { r.setAttribute("aria-selected", r === item ? "true" : "false"); });
    }
    var keep = role !== "menuitem" && role !== "option" ? (item.hasAttribute("data-keep-open") || menu.hasAttribute("data-keep-open")) : item.hasAttribute("data-keep-open");
    S.emit(item, "select", { component: "menu", item: item, menu: menu, value: item.getAttribute("data-value") || item.textContent.trim(), checked: item.getAttribute("aria-checked") === "true", keepOpen: keep });
  }

  function setup(menu) {
    if (!S.claim(menu, "menu")) return;
    var lb = isListbox(menu);
    if (!menu.getAttribute("role")) menu.setAttribute("role", "menu");
    menu.tabIndex = -1;
    S.$$(".sg-menu__item", menu).forEach(function (i) {
      if (i.closest(".sg-menu") !== menu) return;
      if (!i.getAttribute("role")) i.setAttribute("role", lb ? "option" : "menuitem");
      i.tabIndex = -1;
      if (i.tagName === "BUTTON" && !i.getAttribute("type")) i.setAttribute("type", "button");
      if (i.hasAttribute("disabled")) { i.removeAttribute("disabled"); i.setAttribute("aria-disabled", "true"); }
      if (subOf(i)) { i.setAttribute("aria-haspopup", "menu"); if (!i.hasAttribute("aria-expanded")) i.setAttribute("aria-expanded", "false"); }
    });
    S.$$(".sg-menu__divider", menu).forEach(function (d) { d.setAttribute("role", "separator"); });
    var first = items(menu).filter(function (i) { return i.getAttribute("aria-selected") === "true"; })[0] || items(menu)[0];
    if (first) first.tabIndex = 0;

    S.on(menu, "click", function (e) {
      var item = e.target.closest(".sg-menu__item");
      if (!item || item.closest(".sg-menu") !== menu) return;
      rove(menu, item);
      activate(item, menu);
    }, false, menu);
    S.own(menu, function () { clearTimeout(menu._sgT); });
    S.on(menu, "pointerover", function (e) {
      if (e.pointerType === "touch" || phoneMq.matches) return;
      var item = e.target.closest(".sg-menu__item");
      if (!item || item.closest(".sg-menu") !== menu) return;
      clearTimeout(menu._sgT);
      menu._sgT = setTimeout(function () {
        items(menu).forEach(function (o) { if (o !== item && subOf(o)) closeSub(o); });
        if (subOf(item)) openSub(item, false);
      }, HOVER_OPEN_MS);
    }, false, menu);
    S.on(menu, "keydown", function (e) {
      var cur = document.activeElement.closest && document.activeElement.closest(".sg-menu__item");
      if (cur && cur.closest(".sg-menu") !== menu) return;
      var en = items(menu), i = en.indexOf(cur), k = e.key, rtl = getComputedStyle(menu).direction === "rtl";
      var fwd = rtl ? "ArrowLeft" : "ArrowRight", back = rtl ? "ArrowRight" : "ArrowLeft";
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      if (k === "ArrowDown") { e.preventDefault(); rove(menu, en[i < 0 ? 0 : (i + 1) % en.length]); }
      else if (k === "ArrowUp") { e.preventDefault(); rove(menu, en[i < 0 ? en.length - 1 : (i - 1 + en.length) % en.length]); }
      else if (k === "Home") { e.preventDefault(); rove(menu, en[0]); }
      else if (k === "End") { e.preventDefault(); rove(menu, en[en.length - 1]); }
      else if (k === fwd && cur && subOf(cur)) { e.preventDefault(); openSub(cur, true); }
      else if ((k === back || k === "Escape") && menu.classList.contains("sg-menu--sub")) {
        e.preventDefault();
        var parentItem = S.$$(".sg-menu__item[aria-controls='" + menu.id + "']", document)[0];
        if (parentItem) closeSub(parentItem, true);
      }
      else if (k === "Enter" || k === " ") { if (!cur) return; e.preventDefault(); activate(cur, menu); }
      else if (k.length === 1 && /\S/.test(k)) {
        buf += k.toLowerCase(); clearTimeout(bufT); bufT = setTimeout(function () { buf = ""; }, TYPEAHEAD_RESET_MS);
        var pool = en, start = i + 1;
        if (buf.length > 1 && buf.split("").every(function (c) { return c === buf[0]; })) buf = buf[0];
        var hit = null, n = pool.length, j;
        for (j = 0; j < n; j++) {
          var cand = pool[(start + j) % n];
          if (cand.textContent.trim().toLowerCase().indexOf(buf) === 0) { hit = cand; break; }
        }
        if (hit) { e.preventDefault(); rove(menu, hit); }
      }
    }, false, menu);
    S.on(menu, "focusin", function (e) {
      var item = e.target.closest && e.target.closest(".sg-menu__item");
      if (!item || item.closest(".sg-menu") !== menu) return;
      S.$$(".sg-menu__item", menu).forEach(function (o) { if (o.closest(".sg-menu") === menu) o.tabIndex = o === item ? 0 : -1; });
    }, false, menu);
  }

  S.menu = {
    items: items,
    focusFirst: function (menu, which) {
      setup(menu);
      var en = items(menu);
      if (which === "none") { menu.focus({ preventScroll: true }); return; }
      var pick = which === "last" ? en[en.length - 1] : en.filter(function (i) { return i.getAttribute("aria-selected") === "true"; })[0] || en[0];
      if (pick) rove(menu, pick); else menu.focus();
    }
  };
  S.on(document, "focusin", function (e) {
    S.$$(".sg-menu--sub:not([hidden])").forEach(function (sub) {
      var p = S.$$(".sg-menu__item[aria-controls='" + sub.id + "']")[0];
      if (!p || sub.contains(e.target) || p.contains(e.target)) return;
      if (p.closest(".sg-menu") && p.closest(".sg-menu").contains(e.target)) closeSub(p);
    });
  });
  S.register(function (root) { S._each("menu", ".sg-menu", root, setup); }, "menu");
})();
