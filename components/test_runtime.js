/* Runtime contract tests for dist/singularity.js, run in Node with jsdom (no browser needed).
   Covers what the browser suite in design/dist/tests.js cannot cheaply: loading with no matchMedia, idempotent init,
   destroy and re-init, layered Escape, error isolation, i18n strings, toast validation, and the CommonJS export.
   Usage: node components/test_runtime.js   (exit 1 on any failure) */
var fs = require("fs"), path = require("path");
var JSDOM;
try { JSDOM = require("jsdom").JSDOM; } catch (e) { console.log("SKIPPED: run npm install in components/ (jsdom missing); runtime tests did not run"); process.exit(process.env.SG_ALLOW_SKIP === "1" ? 0 : 1); }
var ROOT = path.resolve(__dirname, "..");
var LIB = fs.readFileSync(path.join(ROOT, "design/dist/singularity.js"), "utf8");
var raw = fs.readFileSync(path.join(ROOT, "design/dist/components.js"), "utf8");
var SPECS = JSON.parse(raw.slice(raw.indexOf("=") + 1, raw.lastIndexOf(";")));
var results = [], failed = 0;

function boot(opts) {
  opts = opts || {};
  var dom = new JSDOM("<!doctype html><html lang='en'><body></body></html>", { runScripts: "outside-only", pretendToBeVisual: true });
  var w = dom.window, log = { added: [], removed: [], errors: [], warns: [] };
  if (opts.shim) w.matchMedia = function (q) { return { matches: false, media: q, addEventListener: function () {}, removeEventListener: function () {} }; };
  var add = w.EventTarget.prototype.addEventListener, rem = w.EventTarget.prototype.removeEventListener;
  /* jsdom (nwsapi) adds a few listeners of its own to document; only count the ones our script (an eval frame) adds. */
  function ours() { return !/node_modules\/(jsdom|nwsapi)/.test((new Error().stack.split("\n")[3] || "")); }
  w.EventTarget.prototype.addEventListener = function (t, f, o) { if ((this === w.document || this === w) && ours()) log.added.push([this, t, f, !!(o && o.capture) || o === true]); return add.apply(this, arguments); };
  w.EventTarget.prototype.removeEventListener = function (t, f, o) { if ((this === w.document || this === w) && ours()) log.removed.push([this, t, f, !!(o && o.capture) || o === true]); return rem.apply(this, arguments); };
  w.console.error = function () { log.errors.push([].slice.call(arguments)); };
  w.console.warn = function () { log.warns.push([].slice.call(arguments)); };
  w.eval(LIB);
  return { w: w, d: w.document, S: w.Singularity, log: log };
}
function liveGlobalListeners(log) {
  var live = [];
  log.added.forEach(function (a) { live.push(a); });
  log.removed.forEach(function (r) {
    for (var i = 0; i < live.length; i++) if (live[i][0] === r[0] && live[i][1] === r[1] && live[i][2] === r[2] && live[i][3] === r[3]) { live.splice(i, 1); break; }
  });
  return live;
}
function mount(env, names) {
  var host = env.d.createElement("div"); env.d.body.appendChild(host);
  host.innerHTML = names.map(function (n) { return SPECS[n].examples[0].html; }).join("");
  return host;
}
function key(w, el, k) { var e = new w.KeyboardEvent("keydown", { key: k, bubbles: true, cancelable: true }); el.dispatchEvent(e); return e; }
function t(name, fn) {
  try { fn(); results.push([name, true]); } catch (e) { failed++; results.push([name, false, e && e.message]); }
}
function eq(a, b, m) { if (a !== b) throw new Error((m || "") + " expected " + JSON.stringify(b) + " got " + JSON.stringify(a)); }
function ok(v, m) { if (!v) throw new Error(m || "expected truthy"); }

t("loads with no window (require in Node) and exports a stub", function () {
  var m = { exports: {} };
  new Function("module", "window", "document", LIB).call({}, m, undefined, undefined);
  eq(m.exports.ssr, true); ok(typeof m.exports.version === "string");
});
t("loads in a DOM with no matchMedia and does not throw", function () {
  var env = boot({ shim: false });
  eq(typeof env.S.mq("(x)").matches, "boolean");
  env.S.initAll(env.d);
  eq(env.log.errors.length, 0, "no init errors");
});
t("module.exports is the same object as window.Singularity", function () {
  var dom = new JSDOM("<!doctype html><body></body>", { runScripts: "outside-only" });
  dom.window.module = { exports: {} };
  dom.window.eval(LIB);
  ok(dom.window.module.exports === dom.window.Singularity);
});
t("banner carries licence, version and URL", function () {
  var head = LIB.slice(0, 300);
  ok(/MIT License/.test(head) && /Copyright \(c\) 2026 Piyush Modi/.test(head) && /piyushmodi\.com\/singularity/.test(head));
  ok(head.indexOf("v" + boot({ shim: true }).S.version) > -1, "banner version equals S.version");
});

t("initAll twice adds no listeners and no duplicate wiring", function () {
  var env = boot({ shim: true }), host = mount(env, ["tabs", "segmented", "select", "tokenfield", "pagination", "menu", "popover", "breadcrumbs"]);
  env.S.initAll(host);
  var before = env.log.added.length, kids = host.querySelectorAll("*").length;
  env.S.initAll(host); env.S.initAll(env.d);
  eq(env.log.added.length, before, "document/window listeners");
  eq(host.querySelectorAll("*").length, kids, "no extra nodes");
});
t("destroy(document) removes every document and window listener, then initAll restores them", function () {
  var env = boot({ shim: true }), host = mount(env, ["tabs", "datepicker", "nav", "select"]);
  env.S.initAll(env.d);
  ok(liveGlobalListeners(env.log).length > 5, "listeners are live after init");
  env.S.destroy();
  eq(liveGlobalListeners(env.log).map(function (l) { return (l[0] === env.w ? "window" : "document") + ":" + l[1]; }).join(), "", "listeners left after destroy");
  var tabs = host.querySelectorAll(".sg-tabs__tab");
  tabs[1].click();
  eq(tabs[1].getAttribute("aria-selected"), "false", "tab click is dead after destroy");
  env.S.initAll(env.d);
  ok(liveGlobalListeners(env.log).length > 5, "listeners are back");
  tabs[1].click();
  eq(tabs[1].getAttribute("aria-selected"), "true", "tabs work again after re-init");
});
t("destroy(root) on a subtree tears down that subtree only and removes injected nodes", function () {
  var env = boot({ shim: true }), a = mount(env, ["datepicker"]), b = mount(env, ["datepicker"]);
  env.S.initAll(env.d);
  eq(env.d.querySelectorAll(".sg-datepicker__panel").length, 2);
  env.S.destroy(a);
  eq(env.d.querySelectorAll(".sg-datepicker__panel").length, 1, "only b keeps its panel");
  ok(liveGlobalListeners(env.log).length > 0, "document listeners stay for the rest of the page");
  env.S.initAll(a);
  eq(env.d.querySelectorAll(".sg-datepicker__panel").length, 2, "a can be re-initialised cleanly");
});
t("destroy closes an open modal and releases the page (inert, scroll lock)", function () {
  var env = boot({ shim: true }), host = mount(env, ["modal"]);
  env.S.initAll(env.d);
  var m = env.d.getElementById("m-edit"); env.S.modal.open(m, null);
  eq(env.d.body.style.overflow, "hidden");
  env.S.destroy();
  eq(m.hidden, true); eq(env.d.body.style.overflow, ""); eq(env.d.querySelectorAll("[data-sg-inert]").length, 0);
});

function modalWithPopover(env) {
  var host = env.d.createElement("div");
  host.innerHTML = '<button id="o" data-sg-open="mm">Open</button><div class="sg-modal" id="mm" hidden><div class="sg-modal__scrim"></div><div class="sg-modal__panel"><div class="sg-modal__header"><h2 class="sg-modal__title">T</h2></div><div class="sg-modal__body"><button type="button" id="tr" data-sg-popover="pp">Menu</button><div class="sg-popover" id="pp" hidden><div class="sg-menu"><div class="sg-menu__item">One</div><div class="sg-menu__item">Two</div></div></div><span id="tip" data-sg-tooltip="Hint" tabindex="0">x</span></div></div></div>';
  env.d.body.appendChild(host); env.S.initAll(env.d);
  return { m: env.d.getElementById("mm"), tr: env.d.getElementById("tr"), pp: env.d.getElementById("pp") };
}
t("Escape inside a popover inside a modal closes only the popover, then the next Escape closes the modal", function () {
  var env = boot({ shim: true }), x = modalWithPopover(env);
  env.S.modal.open(x.m, null);
  env.S.popover.open(x.pp, "first");
  eq(env.S.popover.isOpen(x.pp), true);
  var e1 = key(env.w, env.d.activeElement && env.d.activeElement !== env.d.body ? env.d.activeElement : x.pp, "Escape");
  eq(env.S.popover.isOpen(x.pp), false, "popover closed");
  eq(x.m.hidden, false, "modal still open");
  key(env.w, x.m.querySelector(".sg-modal__panel"), "Escape");
  eq(x.m.hidden, true, "second Escape closes the modal");
});
t("Escape with a tooltip open inside a modal hides the tooltip, not the modal", function () {
  var env = boot({ shim: true }), x = modalWithPopover(env);
  env.S.modal.open(x.m, null);
  env.S.tooltip.show(env.d.getElementById("tip"));
  eq(env.S.tooltip.isOpen(), true);
  key(env.w, x.m.querySelector(".sg-modal__panel"), "Escape");
  eq(env.S.tooltip.isOpen(), false); eq(x.m.hidden, false);
  key(env.w, x.m.querySelector(".sg-modal__panel"), "Escape");
  eq(x.m.hidden, true);
});
t("Escape already handled by an inner widget (defaultPrevented) never closes the modal", function () {
  var env = boot({ shim: true }), x = modalWithPopover(env);
  env.S.modal.open(x.m, null);
  var inner = env.d.getElementById("tr");
  inner.addEventListener("keydown", function (e) { if (e.key === "Escape") e.preventDefault(); });
  key(env.w, inner, "Escape");
  eq(x.m.hidden, false);
});
t("a modal with no id still gets unique title and description ids", function () {
  var env = boot({ shim: true }), host = mount(env, ["modal"]);
  env.S.initAll(env.d);
  var m = env.d.getElementById("m-edit"); m.removeAttribute("id");
  var d = m.querySelector(".sg-modal__desc"); if (d) d.removeAttribute("id");
  env.S.modal.open(m, null);
  var p = m.querySelector(".sg-modal__panel"), id = p.getAttribute("aria-labelledby");
  ok(id && id.indexOf("undefined") < 0 && env.d.getElementById(id), "labelledby resolves: " + id);
});

t("one broken element does not stop the rest, and the error names the component and element", function () {
  var env = boot({ shim: true }), host = env.d.createElement("div");
  host.innerHTML = '<div class="sg-select" id="bad"></div>' + SPECS.tabs.examples[0].html + SPECS.select.examples[0].html;
  env.d.body.appendChild(host);
  env.S.initAll(host);
  ok(env.log.errors.length >= 1, "an error was reported");
  var e = env.log.errors[0];
  ok(/select/.test(e[0]), "component name in message: " + e[0]);
  eq(e[1] && e[1].id, "bad", "element passed to console.error");
  eq(host.querySelector(".sg-tabs__list").getAttribute("role"), "tablist", "tabs still initialised");
  ok(host.querySelector(".sg-select[data-filled]") || host.querySelectorAll(".sg-select")[1].querySelector(".sg-select__trigger").getAttribute("aria-haspopup"), "good select after the bad one initialised");
});
t("one throwing registered init does not stop later inits", function () {
  var env = boot({ shim: true }), ran = 0;
  env.S.register(function () { throw new Error("boom"); }, "exploder");
  env.S.register(function () { ran++; }, "after");
  env.S.initAll(env.d);
  eq(ran, 1);
  ok(env.log.errors.some(function (e) { return /exploder/.test(e[0]); }), "named in console.error");
});

t("S.strings overrides reach the built UI", function () {
  var env = boot({ shim: true }), host = mount(env, ["pagination"]);
  env.S.strings.pageOf = "Seite {n} von {total}"; env.S.strings.nextPage = "Weiter";
  env.S.initAll(env.d);
  var st = host.querySelector(".sg-pager__status").textContent;
  ok(/^Seite \d+ von \d+$/.test(st), "status: " + st);
  eq(host.querySelector('[data-dir="next"]').getAttribute("aria-label"), "Weiter");
  env.S.strings.today = "Heute";
  var h2 = env.d.createElement("div"); h2.innerHTML = SPECS.datepicker.examples[0].html; env.d.body.appendChild(h2); env.S.initAll(h2);
  eq(h2.querySelector(".sg-datepicker__today").textContent, "Heute");
});
t("S.strings is HTML-safe where it is placed in markup", function () {
  var env = boot({ shim: true }), host = mount(env, ["breadcrumbs"]);
  env.S.strings.showHidden = 'a"><img src=x onerror=1> {n}';
  var c = host.querySelectorAll(".sg-crumbs");
  host.innerHTML = SPECS.breadcrumbs.examples[1].html; env.S.initAll(host);
  eq(host.querySelectorAll("img").length, 0, "no injected element");
});
t("toast: unknown kind falls back to info with a warning; known kinds and the error alias work", function () {
  var env = boot({ shim: true });
  var a = env.S.toast({ title: "x", kind: "bogus", duration: 0 });
  ok(a.el.classList.contains("sg-toast--info")); ok(env.log.warns.length === 1);
  ok(env.S.toast({ title: "x", kind: "error", duration: 0 }).el.classList.contains("sg-toast--danger"));
  ok(env.S.toast({ title: "x", kind: "success", duration: 0 }).el.classList.contains("sg-toast--success"));
});
t("sg:change carries detail.component so bubbling changes can be told apart", function () {
  var env = boot({ shim: true }), host = mount(env, ["tabs"]), got = [];
  env.S.initAll(env.d);
  host.addEventListener("sg:change", function (e) { got.push(e.detail.component); });
  host.querySelectorAll(".sg-tabs__tab")[1].click();
  eq(got.join(), "tabs");
});
t("pillGroup is idempotent per group", function () {
  var env = boot({ shim: true }), host = mount(env, ["segmented"]);
  env.S.initAll(env.d);
  var g = host.querySelector(".sg-segmented");
  ok(env.S.pillGroup(g, ".sg-segmented__item", "aria-checked", function () {}) === g._sgPill);
});

t("Escape on the date picker toggle inside a modal closes the picker, not the modal", function () {
  var env = boot({ shim: true }), host = env.d.createElement("div");
  host.innerHTML = '<div class="sg-modal" id="dm" hidden><div class="sg-modal__scrim"></div><div class="sg-modal__panel"><h2 class="sg-modal__title">D</h2><div class="sg-modal__body">' + SPECS.datepicker.examples[0].html + "</div></div></div>";
  env.d.body.appendChild(host); env.S.initAll(env.d);
  var m = env.d.getElementById("dm"), tog = m.querySelector(".sg-datepicker__toggle"), w = m.querySelector(".sg-datepicker");
  env.S.modal.open(m, null); tog.click();
  eq(w.getAttribute("data-open"), "true");
  key(env.w, tog, "Escape");
  eq(w.getAttribute("data-open"), "false"); eq(m.hidden, false);
  key(env.w, m.querySelector(".sg-modal__panel"), "Escape");
  eq(m.hidden, true);
});

/* API.md is the public contract: keep it in step with the code. */
var API = fs.readFileSync(path.join(ROOT, "API.md"), "utf8");
t("API.md is at most 150 lines", function () { ok(API.split("\n").length - 1 <= 150, API.split("\n").length + " lines"); });
t("API.md documents every S.strings key", function () {
  var keys = Object.keys(boot({ shim: true }).S.strings), miss = keys.filter(function (k) { return API.indexOf(k) < 0; });
  eq(miss.join(), "", "undocumented keys");
});
t("API.md documents every sg: event the components emit", function () {
  var dir = path.join(ROOT, "components"), names = {};
  fs.readdirSync(dir).forEach(function (d) {
    var f = path.join(dir, d, d + ".js");
    if (fs.existsSync(f)) (fs.readFileSync(f, "utf8").match(/(?:S\.emit\([^,]+,\s*|CustomEvent\()"(?:sg:)?([a-z-]+)"/g) || []).forEach(function (m) { names[m.replace(/^.*"(?:sg:)?([a-z-]+)"$/, "$1")] = 1; });
  });
  var miss = Object.keys(names).filter(function (n) { return API.indexOf("sg:" + n) < 0; });
  eq(miss.join(), "", "undocumented events");
});
t("API.md documents every public function", function () {
  var S = boot({ shim: true }).S, want = ["initAll", "destroy", "register", "toast", "buttonLoading", "position", "pillGroup", "emit", "uid", "version", "strings"];
  want.forEach(function (n) { ok(S[n] != null, n + " exists"); ok(API.indexOf("S." + n) > -1, "S." + n + " in API.md"); });
  ["modal.open", "modal.close"].forEach(function (n) { ok(API.indexOf("S." + n.split(".")[0]) > -1); });
});

results.forEach(function (r) { console.log((r[1] ? "ok   " : "FAIL ") + r[0] + (r[1] ? "" : "  -> " + r[2])); });
console.log((results.length - failed) + "/" + results.length + " runtime tests pass");
process.exit(failed ? 1 : 0);
