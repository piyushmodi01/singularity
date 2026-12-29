(function () {
  var S = window.Singularity, seq = 0;
  var SHEET_QUERY = "(max-width: 39.99rem)";
  var PANEL_GAP = 4;
  var REF_SUNDAY = 1; /* 1 Jan 2023 was a Sunday: day 1 of a fixed reference week, used only to get weekday names from Intl */
  var sheetMq = S.mq(SHEET_QUERY);
  function pad(n) { return n < 10 ? "0" + n : "" + n; }
  function iso(d) { return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()); }
  function make(y, m, d) { var x = new Date(y, m, d); return x.getFullYear() === y && x.getMonth() === m && x.getDate() === d ? x : null; }
  function fromIso(s) { var m = /^(\d{4})-(\d{1,2})-(\d{1,2})$/.exec((s || "").trim()); return m ? make(+m[1], +m[2] - 1, +m[3]) : null; }
  function addDays(d, n) { return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n); }
  function addMonths(d, n) {
    var t = new Date(d.getFullYear(), d.getMonth() + n, 1), last = new Date(t.getFullYear(), t.getMonth() + 1, 0).getDate();
    return new Date(t.getFullYear(), t.getMonth(), Math.min(d.getDate(), last));
  }
  function today() { var n = new Date(); return new Date(n.getFullYear(), n.getMonth(), n.getDate()); }
  function parse(s) {
    s = (s || "").trim();
    if (!s) return null;
    var d = fromIso(s); if (d) return d;
    var m = /^(\d{1,2})[\/.-](\d{1,2})[\/.-](\d{4})$/.exec(s);
    if (m) return make(+m[3], +m[1] - 1, +m[2]);
    if (/[a-z]/i.test(s) && /\d{4}/.test(s)) { var t = Date.parse(s); if (!isNaN(t)) { var x = new Date(t); return new Date(x.getFullYear(), x.getMonth(), x.getDate()); } }
    return null;
  }

  function setup(w) {
    if (!S.claim(w, "datepicker")) return;
    var id = "sg-dp-" + (++seq);
    var inline = w.classList.contains("sg-datepicker--inline");
    var field = w.querySelector(".sg-field"), input = w.querySelector(".sg-field__input"), control = w.querySelector(".sg-field__control");
    var loc = w.getAttribute("data-locale") || document.documentElement.lang || "en-US";
    var ws = parseInt(w.getAttribute("data-week-start") || "0", 10) % 7;
    var min = fromIso(w.getAttribute("data-min")), max = fromIso(w.getAttribute("data-max"));
    var fLong = new Intl.DateTimeFormat(loc, { weekday: "long", year: "numeric", month: "long", day: "numeric" });
    var fShow = new Intl.DateTimeFormat(loc, { year: "numeric", month: "short", day: "numeric" });
    var fMonth = new Intl.DateTimeFormat(loc, { month: "long", year: "numeric" });
    var fWeek = new Intl.DateTimeFormat(loc, { weekday: "short" }), fWeekLong = new Intl.DateTimeFormat(loc, { weekday: "long" });
    var sel = fromIso(w.getAttribute("data-value")), view = null, focusD = null, toggle = null, err = null;

    var panel = document.createElement("div");
    panel.className = "sg-datepicker__panel"; panel.id = id;
    panel.setAttribute("role", "dialog"); panel.setAttribute("aria-label", inline ? S.t("calendar") : S.t("chooseDate"));
    if (!inline) panel.hidden = true;
    var heads = "";
    for (var i = 0; i < 7; i++) {
      var wd = new Date(2023, 0, REF_SUNDAY + ((ws + i) % 7));
      heads += '<th class="sg-datepicker__weekday" scope="col" aria-label="' + fWeekLong.format(wd) + '">' + fWeek.format(wd) + "</th>";
    }
    panel.innerHTML = '<div class="sg-datepicker__head"><button type="button" class="sg-datepicker__nav" data-nav="-1" aria-label="' + S.te("prevMonth") + '">' + S.icons.prev + '</button>' +
      '<div class="sg-datepicker__title" id="' + id + '-t" aria-live="polite"></div>' +
      '<button type="button" class="sg-datepicker__nav" data-nav="1" aria-label="' + S.te("nextMonth") + '">' + S.icons.next + "</button></div>" +
      '<table class="sg-datepicker__grid" role="grid" aria-labelledby="' + id + '-t"><thead><tr>' + heads + "</tr></thead><tbody></tbody></table>" +
      '<div class="sg-datepicker__foot"><button type="button" class="sg-datepicker__today">' + S.te("today") + '</button></div>';
    w.appendChild(panel);
    var title = panel.querySelector(".sg-datepicker__title"), body = panel.querySelector("tbody"), prev = panel.querySelector('[data-nav="-1"]'), next = panel.querySelector('[data-nav="1"]'), todayBtn = panel.querySelector(".sg-datepicker__today");

    function inRange(d) { return (!min || d >= min) && (!max || d <= max); }
    function clamp(d) { return min && d < min ? min : max && d > max ? max : d; }
    function emit() { w.setAttribute("data-value", sel ? iso(sel) : ""); S.emit(w, "change", { component: "datepicker", value: sel ? iso(sel) : "" }); }

    function render() {
      var y = view.getFullYear(), m = view.getMonth();
      title.textContent = fMonth.format(view);
      var lead = (new Date(y, m, 1).getDay() - ws + 7) % 7, count = new Date(y, m + 1, 0).getDate();
      if (focusD.getFullYear() !== y || focusD.getMonth() !== m) focusD = clamp(sel && sel.getFullYear() === y && sel.getMonth() === m ? sel : new Date(y, m, 1));
      var t = today(), h = "";
      for (var r = 0, rows = Math.ceil((lead + count) / 7); r < rows; r++) {
        h += "<tr>";
        for (var c = 0; c < 7; c++) {
          var n = r * 7 + c - lead + 1;
          if (n < 1 || n > count) { h += '<td class="sg-datepicker__cell"></td>'; continue; }
          var d = new Date(y, m, n), isSel = sel && +d === +sel;
          h += '<td class="sg-datepicker__cell" role="gridcell" aria-selected="' + (isSel ? "true" : "false") + '"><button type="button" class="sg-datepicker__day" data-date="' + iso(d) + '" tabindex="' + (+d === +focusD ? "0" : "-1") + '" aria-label="' + fLong.format(d) + '"' +
            (+d === +t ? ' aria-current="date"' : "") + (inRange(d) ? "" : " disabled") + ">" + n + "</button></td>";
        }
        h += "</tr>";
      }
      body.innerHTML = h;
      prev.disabled = !!min && new Date(y, m, 0) < min;
      next.disabled = !!max && new Date(y, m + 1, 1) > max;
      todayBtn.disabled = !inRange(t);
    }
    function show(d, focus) {
      focusD = d; view = new Date(d.getFullYear(), d.getMonth(), 1); render();
      if (focus) focusDay();
    }
    function focusDay() { var b = panel.querySelector('[data-date="' + iso(focusD) + '"]'); if (b) b.focus(); }

    function setError(msg) {
      if (!input) return;
      if (msg) { err.textContent = msg; field.setAttribute("data-invalid", "true"); input.setAttribute("aria-invalid", "true"); }
      else { field.removeAttribute("data-invalid"); input.removeAttribute("aria-invalid"); }
    }
    function fmtRange() {
      return min && max ? S.t("dateRange", { min: fShow.format(min), max: fShow.format(max) }) : min ? S.t("dateMin", { min: fShow.format(min) }) : S.t("dateMax", { max: fShow.format(max) });
    }
    function commit(reformat) {
      var v = input.value.trim(), before = sel ? iso(sel) : "";
      if (!v) { sel = null; setError(null); if (before) emit(); return; }
      var d = parse(v);
      if (!d) { setError(S.t("dateInvalid")); return; }
      if (!inRange(d)) { setError(fmtRange()); return; }
      setError(null); sel = d;
      if (reformat) input.value = fShow.format(d);
      if (before !== iso(d)) emit();
    }
    function select(d) {
      if (!inRange(d)) return;
      sel = d;
      if (input) { input.value = fShow.format(d); setError(null); }
      emit();
      if (inline) { show(d, true); } else close(true);
    }

    function position() {
      ["top", "left", "right", "bottom", "maxHeight"].forEach(function (k) { panel.style[k] = ""; });
      if (inline || (sheetMq.matches && !w.closest("[data-sg-contained]"))) return;
      S.position(control, panel, { placement: "bottom", align: "start", gap: PANEL_GAP });
    }
    function open() {
      if (!panel.hidden || toggle.disabled) return;
      panel.hidden = false; toggle.setAttribute("aria-expanded", "true"); w.setAttribute("data-open", "true");
      show(clamp(sel || today()), true); position();
    }
    function close(refocus) {
      if (panel.hidden) return;
      panel.hidden = true; toggle.setAttribute("aria-expanded", "false"); w.setAttribute("data-open", "false");
      if (refocus) input.focus();
    }

    if (input) {
      toggle = document.createElement("button");
      toggle.type = "button"; toggle.className = "sg-datepicker__toggle";
      toggle.setAttribute("aria-label", S.t("chooseDate")); toggle.setAttribute("aria-haspopup", "dialog"); toggle.setAttribute("aria-expanded", "false"); toggle.setAttribute("aria-controls", id);
      toggle.innerHTML = S.icons.calendar; toggle.disabled = input.disabled || input.readOnly;
      control.appendChild(toggle);
      err = field.querySelector(".sg-field__error");
      var madeErr = false, describedBefore = input.getAttribute("aria-describedby");
      if (!err) {
        var foot = field.querySelector(".sg-field__foot");
        if (!foot) { foot = document.createElement("div"); foot.className = "sg-field__foot"; field.appendChild(foot); }
        err = document.createElement("p"); err.className = "sg-field__error"; foot.appendChild(err); madeErr = true;
      }
      err.id = err.id || id + "-e";
      var dby = (input.getAttribute("aria-describedby") || "").split(" ").filter(Boolean);
      if (dby.indexOf(err.id) < 0) { dby.push(err.id); input.setAttribute("aria-describedby", dby.join(" ")); }
      if (sel) input.value = fShow.format(sel);
      S.on(toggle, "click", function () { panel.hidden ? open() : close(false); }, false, w);
      S.on(toggle, "keydown", function (e) { if (e.key === "Escape" && !panel.hidden) { e.preventDefault(); close(false); } }, false, w);
      S.on(input, "keydown", function (e) {
        if (e.key === "ArrowDown" && !input.readOnly && !input.disabled) { e.preventDefault(); open(); }
        else if (e.key === "Escape" && !panel.hidden) { e.preventDefault(); close(false); }
        else if (e.key === "Enter") commit(true);
      }, false, w);
      S.on(input, "input", function () { if (field.getAttribute("data-invalid") === "true") commit(false); }, false, w);
      S.on(input, "blur", function () { commit(true); }, false, w);
      S.on(document, "mousedown", function (e) { if (!w.contains(e.target)) close(false); }, false, w);
      /* focusout fires before focus lands on the next element, so check after a tick whether focus left the widget. */
      S.on(w, "focusout", function () { setTimeout(function () { if (!w.contains(document.activeElement)) close(false); }, 0); }, false, w);
      S.on(window, "resize", function () { if (!panel.hidden) position(); }, false, w);
      S.on(window, "scroll", function (e) { if (!panel.hidden && !panel.contains(e.target)) position(); }, true, w);
      S.own(w, function () {
        toggle.remove();
        if (madeErr) err.remove();
        if (describedBefore == null) input.removeAttribute("aria-describedby"); else input.setAttribute("aria-describedby", describedBefore);
      });
    }
    S.own(w, function () { panel.remove(); w.removeAttribute("data-open"); });

    panel.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b || b.disabled) return;
      if (b.classList.contains("sg-datepicker__day")) select(fromIso(b.getAttribute("data-date")));
      else if (b.hasAttribute("data-nav")) {
        show(clamp(addMonths(focusD, parseInt(b.getAttribute("data-nav"), 10))), false);
        if (b.disabled) focusDay();
      } else if (b === todayBtn) select(today());
    });
    panel.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !inline) { e.preventDefault(); e.stopPropagation(); close(true); return; }
      var b = e.target.closest && e.target.closest(".sg-datepicker__day"); if (!b) return;
      var d = fromIso(b.getAttribute("data-date")), off = (d.getDay() - ws + 7) % 7, n = null;
      if (e.key === "ArrowLeft") n = addDays(d, -1);
      else if (e.key === "ArrowRight") n = addDays(d, 1);
      else if (e.key === "ArrowUp") n = addDays(d, -7);
      else if (e.key === "ArrowDown") n = addDays(d, 7);
      else if (e.key === "Home") n = addDays(d, -off);
      else if (e.key === "End") n = addDays(d, 6 - off);
      else if (e.key === "PageUp") n = addMonths(d, e.shiftKey ? -12 : -1);
      else if (e.key === "PageDown") n = addMonths(d, e.shiftKey ? 12 : 1);
      if (!n) return;
      e.preventDefault(); show(clamp(n), true);
    });

    if (inline) show(clamp(sel || today()), false);
    else { focusD = clamp(sel || today()); view = new Date(focusD.getFullYear(), focusD.getMonth(), 1); render(); }
  }
  S.layer(function (container) { return !!container.querySelector('.sg-datepicker[data-open="true"]'); });
  S.register(function (root) { S._each("datepicker", ".sg-datepicker", root, setup); }, "datepicker");
})();
