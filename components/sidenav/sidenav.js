(function () {
  var S = window.Singularity;
  function setup(n) {
    if (!S.claim(n, "sidenav")) return;
    var toggle = n.querySelector(".sg-sidenav__toggle");
    if (toggle) S.on(toggle, "click", function () {
      var open = n.getAttribute("data-open") !== "true";
      n.setAttribute("data-open", open ? "true" : "false"); toggle.setAttribute("aria-expanded", String(open));
    }, false, n);
    S.on(n, "keydown", function (e) {
      if (e.key !== "Escape" || n.getAttribute("data-open") !== "true" || !toggle || getComputedStyle(toggle).display === "none") return;
      e.preventDefault();
      n.setAttribute("data-open", "false"); toggle.setAttribute("aria-expanded", "false"); toggle.focus();
    }, false, n);
    var cur = n.querySelector('[aria-current="page"]');
    if (cur && n.scrollHeight > n.clientHeight) n.scrollTop = Math.max(0, cur.offsetTop - n.clientHeight / 2 + cur.offsetHeight / 2);
  }
  S.register(function (root) { S._each("sidenav", ".sg-sidenav", root, setup); }, "sidenav");
})();
