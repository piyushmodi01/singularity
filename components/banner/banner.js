(function () {
  var S = window.Singularity;
  S.on(document, "click", function (e) {
    var b = e.target.closest && e.target.closest(".sg-banner__close");
    if (!b) return;
    var banner = b.closest(".sg-banner");
    if (!banner) return;
    var next = banner.nextElementSibling;
    banner.hidden = true;
    S.emit(banner, "banner-dismiss", {});
    var target = next && next.querySelector ? (next.matches("a,button,[tabindex]") ? next : next.querySelector("a,button,[tabindex]")) : null;
    if (target) target.focus();
  });
})();
