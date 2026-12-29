(function () {
  var S = window.Singularity, MAX = 3, region, polite, assertive;
  var KINDS = ["info", "success", "warning", "danger"];
  var DEFAULT_MS = 5000, MIN_RESUME_MS = 1500, LEAVE_FALLBACK_MS = 400, VIEWPORT_PAD_PX = 48;
  function closeButton() { return '<button type="button" class="sg-btn sg-btn--ghost sg-btn--sm sg-btn--icon sg-toast__close" aria-label="' + S.te("dismiss") + '">'; }
  function ensure() {
    if (region && region.isConnected) return;
    region = document.createElement("div");
    region.className = "sg-toasts"; region.setAttribute("role", "region"); region.setAttribute("aria-label", S.t("notifications"));
    region.innerHTML = '<div class="sg-toasts__group" aria-live="polite" aria-relevant="additions"></div><div class="sg-toasts__group" aria-live="assertive" aria-relevant="additions"></div>';
    polite = region.children[0]; assertive = region.children[1];
    document.body.appendChild(region);
  }
  function dismiss(el) {
    if (!el || !el.parentNode || el.getAttribute("data-leaving") === "true") return;
    var back = el.contains(document.activeElement) && el._from && document.contains(el._from) ? el._from : null;
    el.setAttribute("data-leaving", "true");
    var reduce = S.mq("(prefers-reduced-motion: reduce)").matches;
    var done = function () { el.remove(); };
    /* animationend can be skipped (hidden tab, display:none), so a timer guarantees the toast is removed. */
    if (reduce) done(); else { el.addEventListener("animationend", done); setTimeout(done, LEAVE_FALLBACK_MS); }
    if (back) back.focus();
  }
  function fit(keep) {
    var cs = getComputedStyle(document.documentElement), room = window.innerHeight - VIEWPORT_PAD_PX - (parseFloat(cs.getPropertyValue("--sg-safe-top")) || 0) - (parseFloat(cs.getPropertyValue("--sg-safe-bottom")) || 0), list = Array.prototype.slice.call(region.querySelectorAll(".sg-toast:not([data-leaving])"));
    while (list.length > 1 && region.getBoundingClientRect().height > room) {
      var old = list.filter(function (x) { return x !== keep; })[0];
      if (!old) break;
      list.splice(list.indexOf(old), 1); old.remove();
    }
  }
  S.toast = function (o) {
    ensure();
    var kind = o.kind === "error" ? "danger" : (o.kind || "info");
    if (KINDS.indexOf(kind) < 0) {
      if (typeof console !== "undefined") console.warn("[Singularity] toast kind \"" + kind + "\" is not one of " + KINDS.join(", ") + "; using info.");
      kind = "info";
    }
    var el = document.createElement("div");
    el.className = "sg-toast sg-toast--" + kind;
    var action = o.action ? '<button type="button" class="sg-btn sg-btn--ghost sg-btn--sm sg-toast__action"></button>' : "";
    el.innerHTML = '<span class="sg-toast__icon">' + S.icons[kind] + '</span><div class="sg-toast__body"><p class="sg-toast__title"><span class="sg-sr-only">' + S.te(kind) + ". </span><span></span></p>" + (o.message ? '<p class="sg-toast__message"></p>' : "") + "</div>" + action + closeButton() + S.icons.close + "</button>";
    el.querySelector(".sg-toast__title span:last-child").textContent = o.title || "";
    if (o.message) el.querySelector(".sg-toast__message").textContent = o.message;
    if (o.action) el.querySelector(".sg-toast__action").textContent = o.action.label;
    var left = o.duration != null ? o.duration : (kind === "danger" ? 0 : DEFAULT_MS);
    var timer, t0, hovered = false, focused = false;
    function run() { clearTimeout(timer); if (!left || hovered || focused) return; t0 = Date.now(); timer = setTimeout(function () { dismiss(el); }, left); }
    function pause() { clearTimeout(timer); if (left && t0) { left = Math.max(MIN_RESUME_MS, left - (Date.now() - t0)); t0 = 0; } }
    el.addEventListener("mouseenter", function () { hovered = true; pause(); });
    el.addEventListener("mouseleave", function () { hovered = false; run(); });
    el.addEventListener("focusin", function (e) { if (!el._from && e.relatedTarget && !el.contains(e.relatedTarget)) el._from = e.relatedTarget; focused = true; pause(); });
    el.addEventListener("focusout", function (e) { if (e.relatedTarget && el.contains(e.relatedTarget)) return; focused = false; run(); });
    el.addEventListener("keydown", function (e) { if (e.key === "Escape") { e.stopPropagation(); dismiss(el); } });
    el.querySelector(".sg-toast__close").addEventListener("click", function () { dismiss(el); });
    if (o.action) el.querySelector(".sg-toast__action").addEventListener("click", function () { if (o.action.onClick) o.action.onClick(); dismiss(el); });
    (kind === "danger" ? assertive : polite).appendChild(el);
    var live = region.querySelectorAll(".sg-toast:not([data-leaving])");
    if (live.length > MAX) dismiss(Array.prototype.filter.call(live, function (x) { return x !== el && !x.classList.contains("sg-toast--danger"); })[0] || live[0]);
    fit(el);
    run();
    return { dismiss: function () { dismiss(el); }, el: el };
  };
  S.toast.clear = function () {
    if (!region) return;
    Array.prototype.forEach.call(region.querySelectorAll(".sg-toast"), function (t) { t.remove(); });
  };
  S.onDestroy(function (root, whole) { if (whole && region) { S.toast.clear(); region.remove(); region = polite = assertive = null; } });
  S.on(document, "click", function (e) {
    var t = e.target.closest("[data-sg-toast]");
    if (!t) return;
    S.toast({ kind: t.getAttribute("data-kind") || "info", title: t.getAttribute("data-sg-toast"), message: t.getAttribute("data-message") || "", action: t.hasAttribute("data-undo") ? { label: S.t("undo"), onClick: function () { S.toast({ kind: "success", title: S.t("restored") }); } } : null });
  });
})();
