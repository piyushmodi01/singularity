(function () {
  var S = window.Singularity;
  S.on(document, "input", function (e) {
    var el = e.target;
    if (!el.classList || !el.classList.contains("sg-field__input")) return;
    var f = el.closest(".sg-field"), max = el.getAttribute("maxlength");
    var c = f && f.querySelector(".sg-field__count");
    if (c && max) c.textContent = el.value.length + " / " + max;
  });
  function clear(input) {
    input.value = "";
    input.dispatchEvent(new Event("input", { bubbles: true }));
    input.focus();
  }
  S.on(document, "click", function (e) {
    var b = e.target.closest && e.target.closest(".sg-field__clear");
    if (b) clear(b.closest(".sg-field").querySelector(".sg-field__input"));
  });
  S.on(document, "keydown", function (e) {
    var el = e.target;
    if (e.key === "Escape" && el.classList && el.classList.contains("sg-field__input") && el.type === "search" && el.value) { e.preventDefault(); clear(el); }
  });
  S.register(function (root) {
    S._each("field", ".sg-field__input[maxlength]", root, function (el) {
      var c = el.closest(".sg-field").querySelector(".sg-field__count");
      if (c) c.textContent = el.value.length + " / " + el.getAttribute("maxlength");
    });
  }, "field");
})();
