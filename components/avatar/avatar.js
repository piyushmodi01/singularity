(function () {
  var S = window.Singularity;
  function fail(img) {
    var a = img.closest(".sg-avatar");
    if (a) a.setAttribute("data-failed", "");
  }
  function setup(root) {
    S.$$(".sg-avatar__img", root).forEach(function (img) {
      if (img.complete && !img.naturalWidth) fail(img);
    });
  }
  /* Image errors do not bubble, so listen in the capture phase on document. */
  S.on(document, "error", function (e) {
    if (e.target.classList && e.target.classList.contains("sg-avatar__img")) fail(e.target);
  }, true);
  S.register(setup, "avatar");
})();
