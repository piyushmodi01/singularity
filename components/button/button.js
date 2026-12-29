(function () {
  var S = window.Singularity;
  var SAY_DELAY_MS = 50;
  var fine = function (e) { return e.pointerType === "mouse" || e.pointerType === "pen"; };
  function follow(e) {
    var b = fine(e) && e.target.closest && e.target.closest(".sg-btn--primary");
    if (!b) return;
    var r = b.getBoundingClientRect();
    b.style.setProperty("--sg-mx", e.clientX - r.left + "px");
    b.style.setProperty("--sg-my", e.clientY - r.top + "px");
  }
  S.on(document, "pointermove", follow);
  S.on(document, "pointerover", follow);
  S.on(document, "pointerout", function (e) {
    var b = e.target.closest && e.target.closest(".sg-btn--primary");
    if (b && !b.contains(e.relatedTarget)) { b.style.removeProperty("--sg-mx"); b.style.removeProperty("--sg-my"); }
  });

  /* Capture phase and stopImmediatePropagation: a busy or aria-disabled button must swallow the click before any app handler sees it. */
  S.on(document, "click", function (e) {
    var b = e.target.closest && e.target.closest(".sg-btn");
    if (b && (b.getAttribute("aria-busy") === "true" || b.getAttribute("aria-disabled") === "true")) {
      e.preventDefault();
      e.stopImmediatePropagation();
    }
  }, true);

  S.on(document, "click", function (e) {
    var b = e.target.closest && e.target.closest(".sg-btn[aria-pressed]");
    if (!b || e.defaultPrevented) return;
    var on = b.getAttribute("aria-pressed") !== "true";
    b.setAttribute("aria-pressed", on ? "true" : "false");
    S.emit(b, "change", { component: "button", pressed: on });
  });

  var live;
  function say(text) {
    if (!live) {
      live = document.createElement("div");
      live.className = "sg-sr-only";
      live.setAttribute("role", "status");
      live.setAttribute("aria-live", "polite");
      document.body.appendChild(live);
    }
    /* Clear first, then set after a tick: screen readers only announce a live region when its text changes, so repeating the same message needs the gap. */
    live.textContent = "";
    setTimeout(function () { if (live) live.textContent = text; }, SAY_DELAY_MS);
  }
  S.onDestroy(function (root, whole) { if (whole && live) { live.remove(); live = null; } });
  function name(btn) { return btn.getAttribute("aria-label") || btn.textContent.trim(); }

  S.buttonLoading = function (btn, on, message, opts) {
    var sp = btn.querySelector(".sg-btn__spinner");
    if (on) {
      if (btn.getAttribute("aria-busy") === "true") return;
      btn.style.minWidth = btn.offsetWidth + "px";
      btn.setAttribute("aria-busy", "true");
      if (!sp) { sp = document.createElement("span"); sp.className = "sg-btn__spinner"; sp.setAttribute("aria-hidden", "true"); btn.prepend(sp); }
      say(message || name(btn));
    } else {
      btn.removeAttribute("aria-busy");
      btn.style.minWidth = "";
      if (sp) sp.remove();
      if (message) say(message);
      if (opts && opts.done && !S.mq("(prefers-reduced-motion: reduce)").matches) {
        btn.removeAttribute("data-done");
        /* Reading offsetWidth forces a reflow so removing and re-adding data-done restarts the CSS animation. */
        void btn.offsetWidth;
        btn.setAttribute("data-done", "");
        btn.addEventListener("animationend", function end(e) {
          if (e.target !== btn) return;
          btn.removeAttribute("data-done");
          btn.removeEventListener("animationend", end);
        });
      }
    }
  };

  S.register(function (root) {
    S.$$(".sg-btn--icon", root).forEach(function (b) {
      if (!S.claim(b, "button")) return;
      if (!b.getAttribute("aria-label") && !b.getAttribute("aria-labelledby") && !b.querySelector(".sg-sr-only")) {
        console.warn("sg-btn--icon needs an accessible name (aria-label).", b);
      }
    });
    S.$$("a.sg-btn[aria-disabled=\"true\"]", root).forEach(function (a) { a.tabIndex = -1; });
  }, "button");
})();
