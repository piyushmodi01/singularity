(function () {
  var S = window.Singularity;
  S.on(document, "click", function (e) {
    var t = e.target.closest && e.target.closest("button.sg-tag[aria-pressed]");
    if (t && !t.disabled && !t.hasAttribute("data-manual")) {
      var on = t.getAttribute("aria-pressed") !== "true";
      t.setAttribute("aria-pressed", on ? "true" : "false");
      S.emit(t, "tag-toggle", { pressed: on });
      return;
    }
    var r = e.target.closest && e.target.closest(".sg-tag__remove");
    if (r) removeTag(r);
  });
  S.on(document, "keydown", function (e) {
    if ((e.key === "Delete" || e.key === "Backspace") && e.target.classList && e.target.classList.contains("sg-tag__remove")) {
      e.preventDefault();
      removeTag(e.target);
    }
  });
  function removeTag(btn) {
    var tag = btn.closest(".sg-tag");
    if (!tag) return;
    var all = S.$$(".sg-tag__remove", tag.parentNode);
    var i = all.indexOf(btn);
    var next = all[i + 1] || all[i - 1];
    var host = tag.parentNode;
    var ev = new CustomEvent("sg:tag-remove", { bubbles: true, cancelable: true, detail: { tag: tag } });
    if (!tag.dispatchEvent(ev)) return;
    tag.remove();
    if (next) next.focus();
    else if (host) { if (!host.hasAttribute("tabindex")) host.setAttribute("tabindex", "-1"); host.focus(); }
  }
})();
