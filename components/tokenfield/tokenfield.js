(function () {
  var S = window.Singularity;
  function setup(f) {
    if (!S.claim(f, "tokenfield")) return;
    var list = f.querySelector(".sg-tokenfield__list"), input = f.querySelector(".sg-tokenfield__input");
    var msg = f.querySelector(".sg-field__help"), live = f.querySelector("[data-sg-live]");
    var max = parseInt(f.getAttribute("data-max") || "0", 10), color = f.getAttribute("data-color") || "";
    list.setAttribute("role", "list");
    function values() { return S.$$(".sg-tag", list).map(function (t) { return t.getAttribute("data-value"); }); }
    function say(t) { if (live) live.textContent = t; }
    function sync() {
      f.setAttribute("data-filled", values().length || input.value ? "true" : "false");
      f.setAttribute("data-max-reached", max && values().length >= max ? "true" : "false");
    }
    function add(raw) {
      var v = raw.trim().replace(/,$/, "").trim();
      if (!v) return false;
      if (values().some(function (x) { return x.toLowerCase() === v.toLowerCase(); })) { say(S.t("duplicate", { x: v })); f.setAttribute("data-invalid", "true"); return false; }
      if (max && values().length >= max) { say(S.t("limit", { n: max })); return false; }
      f.removeAttribute("data-invalid");
      var li = document.createElement("li");
      var tag = document.createElement("span");
      tag.className = "sg-tag sg-tag--removable" + (color ? " sg-tag--" + color : ""); tag.setAttribute("data-value", v);
      tag.appendChild(document.createTextNode(v));
      var b = document.createElement("button");
      b.type = "button"; b.className = "sg-tag__remove"; b.setAttribute("aria-label", S.t("remove", { x: v })); b.innerHTML = S.icons.close;
      tag.appendChild(b); li.appendChild(tag); list.appendChild(li);
      say(S.t("added", { x: v }));
      S.emit(f, "change", { component: "tokenfield", values: values() });
      return true;
    }
    function remove(tag) {
      var v = tag.getAttribute("data-value"); tag.parentNode.remove(); say(S.t("removed", { x: v })); sync(); input.focus();
      S.emit(f, "change", { component: "tokenfield", values: values() });
    }
    S.$$(".sg-tag", list).forEach(function (t) { t.parentNode.tagName === "LI" || (function () { var li = document.createElement("li"); t.parentNode.insertBefore(li, t); li.appendChild(t); })(); });
    S.on(f, "click", function (e) {
      var b = e.target.closest(".sg-tag__remove");
      if (b) { remove(b.closest(".sg-tag")); return; }
      input.focus();
    }, false, f);
    S.on(input, "keydown", function (e) {
      if (e.key === "Enter" || e.key === ",") { e.preventDefault(); if (add(input.value)) input.value = ""; sync(); }
      else if (e.key === "Backspace" && !input.value) { var t = S.$$(".sg-tag", list).pop(); if (t) remove(t); }
    }, false, f);
    S.on(input, "input", function () { f.removeAttribute("data-invalid"); sync(); }, false, f);
    S.on(input, "blur", function () { if (input.value && add(input.value)) input.value = ""; sync(); }, false, f);
    S.on(input, "paste", function (e) {
      var text = (e.clipboardData || window.clipboardData).getData("text");
      if (!/[,\n]/.test(text)) return;
      e.preventDefault();
      text.split(/[,\n]/).forEach(add); sync();
    }, false, f);
    sync();
  }
  S.register(function (root) { S._each("tokenfield", ".sg-tokenfield", root, setup); }, "tokenfield");
})();
