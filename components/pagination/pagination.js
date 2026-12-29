(function () {
  var S = window.Singularity;
  function pages(cur, total) {
    var set = {}, out = [];
    [1, total, cur - 1, cur, cur + 1].forEach(function (p) { if (p >= 1 && p <= total) set[p] = 1; });
    var keys = Object.keys(set).map(Number).sort(function (a, b) { return a - b; });
    keys.forEach(function (p, idx) { if (idx && p - keys[idx - 1] > 1) out.push(p - keys[idx - 1] === 2 ? p - 1 : "gap"); out.push(p); });
    return out;
  }
  function render(el) {
    var total = parseInt(el.getAttribute("data-total"), 10), cur = parseInt(el.getAttribute("data-page"), 10) || 1;
    var sm = el.classList.contains("sg-pager--sm") ? " sg-btn--sm" : "";
    var h = '<button type="button" class="sg-btn sg-btn--secondary sg-btn--icon' + sm + ' sg-pager__nav" data-go="' + (cur - 1) + '" data-dir="prev" aria-label="' + S.te("prevPage") + '"' + (cur <= 1 ? " disabled" : "") + ">" + S.icons.prev + "</button>";
    pages(cur, total).forEach(function (p) {
      if (p === "gap") h += '<span class="sg-pager__gap" aria-hidden="true">…</span>';
      else h += '<button type="button" class="sg-btn sg-btn--ghost' + sm + ' sg-pager__page" data-go="' + p + '" aria-label="' + S.te("page", { n: p }) + '"' + (p === cur ? ' aria-current="page"' : "") + ">" + p + "</button>";
    });
    h += '<span class="sg-pager__status">' + S.te("pageOf", { n: cur, total: total }) + "</span>";
    h += '<button type="button" class="sg-btn sg-btn--secondary sg-btn--icon' + sm + ' sg-pager__nav" data-go="' + (cur + 1) + '" data-dir="next" aria-label="' + S.te("nextPage") + '"' + (cur >= total ? " disabled" : "") + ">" + S.icons.next + "</button>";
    el.innerHTML = h;
  }
  function visible(b) { return b && !b.disabled && b.getClientRects().length > 0; }
  S.register(function (root) {
    S._each("pagination", ".sg-pager[data-total]", root, function (el) {
      if (!S.claim(el, "pagination")) return;
      if (el.tagName !== "NAV" && !el.getAttribute("role")) el.setAttribute("role", "navigation");
      if (!el.getAttribute("aria-label")) el.setAttribute("aria-label", S.te("pagination"));
      render(el);
      S.on(el, "click", function (e) {
        var b = e.target.closest("[data-go]"); if (!b || b.disabled || !el.contains(b)) return;
        var n = parseInt(b.getAttribute("data-go"), 10), dir = b.getAttribute("data-dir");
        el.setAttribute("data-page", n); render(el);
        var f = dir ? el.querySelector('[data-dir="' + dir + '"]') : el.querySelector('.sg-pager__page[data-go="' + n + '"]');
        if (!visible(f)) f = el.querySelector(dir === "prev" ? '[data-dir="next"]' : '[data-dir="prev"]');
        if (visible(f)) f.focus();
        S.emit(el, "pagechange", { page: n });
      }, false, el);
    });
  }, "pagination");
})();
