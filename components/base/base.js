(function () {
  var S = (window.Singularity = window.Singularity || {});
  S.version = "0.1.0";
  var guardWarn = typeof console !== "undefined" && console.error ? function () { console.error.apply(console, arguments); } : function () {};

  /* User-facing text. Override any key before init (or at any time for text built later): Singularity.strings.today = "Heute". {n}, {total}, {x} are filled in. */
  S.strings = {
    prevMonth: "Previous month", nextMonth: "Next month", today: "Today", chooseDate: "Choose date", calendar: "Calendar",
    dateInvalid: "Enter a date like 2026-11-03.",
    dateRange: "Choose a date from {min} to {max}.", dateMin: "Choose {min} or later.", dateMax: "Choose {max} or earlier.",
    prevPage: "Previous page", nextPage: "Next page", page: "Page {n}", pageOf: "Page {n} of {total}", pagination: "Pagination",
    dismiss: "Dismiss", notifications: "Notifications", undo: "Undo", restored: "Restored",
    info: "Information", success: "Success", warning: "Warning", danger: "Error",
    showHidden: "Show {n} hidden levels", remove: "Remove {x}",
    added: "{x} added", removed: "{x} removed", duplicate: "{x} is already added", limit: "Limit of {n} reached"
  };
  S.t = function (key, vars) {
    var s = S.strings[key] != null ? String(S.strings[key]) : key;
    for (var k in vars) if (Object.prototype.hasOwnProperty.call(vars, k)) s = s.split("{" + k + "}").join(vars[k]);
    return s;
  };

  /* Same as S.t, but safe to put inside an HTML string (attribute or text): a translated string can hold any character. */
  S.te = function (key, vars) {
    return S.t(key, vars).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  };

  /* matchMedia can be missing (old test runners, SSR shims): report "no match" instead of throwing at load. */
  S.mq = function (query) {
    return typeof window.matchMedia === "function" ? window.matchMedia(query) : { matches: false };
  };
  var uidCount = 0;
  S.uid = function (prefix) { return prefix + "-" + (++uidCount); };
  S.$$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  S.emit = function (el, name, detail) { el.dispatchEvent(new CustomEvent("sg:" + name, { bubbles: true, detail: detail })); };
  S.icons = {
    info: '<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><circle cx="8" cy="8" r="6.5" stroke="currentColor" stroke-width="1.5"/><path d="M8 7.2V11M8 5v.01" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    success: '<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><circle cx="8" cy="8" r="6.5" stroke="currentColor" stroke-width="1.5"/><path d="M5.2 8.2l1.9 1.9 3.7-3.9" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    warning: '<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M8 2.2l6.2 11H1.8L8 2.2z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M8 6.8v3M8 11.8v.01" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    danger: '<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><rect x="2" y="2" width="12" height="12" rx="3" stroke="currentColor" stroke-width="1.5"/><path d="M8 5v3.8M8 11v.01" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    close: '<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    menu: '<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M2.5 5h11M2.5 11h11" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    prev: '<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M10 3L5 8l5 5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    search: '<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><circle cx="7" cy="7" r="4.75" stroke="currentColor" stroke-width="1.5"/><path d="M10.6 10.6L14 14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    calendar: '<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><rect x="2" y="3" width="12" height="11" rx="2.5" stroke="currentColor" stroke-width="1.5"/><path d="M2 6.8h12M5.5 1.8v2.4M10.5 1.8v2.4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    next: '<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M6 3l5 5-5 5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
  };

  /* ---- lifecycle: init, idempotence, destroy ------------------------------------------------
     Every listener the library adds goes through S.on, so S.destroy can take it off again.
     owner = the element an instance belongs to (removed with that element's instance);
     no owner = a document or window listener installed once at load (removed by S.destroy() on the whole document). */
  var inits = [], globals = [], destroyHooks = [];
  function off(e) { if (e.live) { e.target.removeEventListener(e.type, e.fn, e.opts); e.live = false; } }
  S.off = off;
  S.on = function (target, type, fn, opts, owner) {
    var e = { target: target, type: type, fn: fn, opts: opts, live: true };
    target.addEventListener(type, fn, opts);
    if (owner) S.own(owner, function () { off(e); }); else globals.push(e);
    return e;
  };
  S.own = function (el, fn) { (el._sgTeardown = el._sgTeardown || []).push(fn); };
  /* True the first time an element is claimed by a component, false after, until S.destroy releases it. */
  S.claim = function (el, name) {
    var c = el._sgInit || (el._sgInit = {});
    if (c[name]) return false;
    c[name] = true;
    return true;
  };
  S.onDestroy = function (fn) { destroyHooks.push(fn); };
  S.register = function (f, name) { inits.push({ fn: f, name: name || f.name || "anonymous" }); };
  /* Run setup for every match, one element at a time, so one bad element cannot stop the rest. */
  S._each = function (name, selector, root, setup) {
    S.$$(selector, root).forEach(function (el) {
      try { setup(el); } catch (err) { guardWarn("[Singularity] " + name + " failed to initialise", el, err); }
    });
  };
  /* Layered Escape. A component that can open a transient layer (popover, tooltip, date picker) registers a test here;
     a modal asks "is something open inside me?" before it lets Escape close the modal itself. */
  var layers = [];
  S.layer = function (test) { layers.push(test); };
  S.innerLayerOpen = function (container) {
    return layers.some(function (test) { try { return !!test(container); } catch (err) { return false; } });
  };
  var started = true;
  S.initAll = function (root) {
    root = root || document;
    if (!started) { globals.forEach(function (e) { if (!e.live) { e.target.addEventListener(e.type, e.fn, e.opts); e.live = true; } }); started = true; }
    inits.slice().forEach(function (r) {
      try { r.fn(root); } catch (err) { guardWarn("[Singularity] " + r.name + " failed to initialise", root, err); }
    });
  };
  S.destroy = function (root) {
    root = root || document;
    var whole = root.nodeType === 9 || root === document.documentElement;
    destroyHooks.forEach(function (h) { try { h(root, whole); } catch (err) { guardWarn("[Singularity] teardown failed", root, err); } });
    var els = S.$$("*", root);
    if (root.nodeType === 1) els.unshift(root);
    els.forEach(function (el) {
      var fns = el._sgTeardown;
      if (fns) { el._sgTeardown = null; fns.forEach(function (f) { try { f(); } catch (err) { guardWarn("[Singularity] teardown failed", el, err); } }); }
      if (el._sgInit) el._sgInit = null;
    });
    if (whole) { globals.forEach(off); started = false; }
  };
  S.on(document, "DOMContentLoaded", function () { S.initAll(document); });
  if (document.readyState !== "loading") setTimeout(function () { S.initAll(document); });
})();
