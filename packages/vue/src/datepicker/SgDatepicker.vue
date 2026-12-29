<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, useId, watch, watchEffect } from "vue";
import { SgIcon } from "../shared/SgIcon";
import { addDays, addMonths, fromIso, iso, parse, today } from "./date";

defineOptions({ name: "SgDatepicker" });

const props = withDefaults(
  defineProps<{
    /** Floating label text. Not used when inline. */
    label?: string;
    help?: string;
    /** ISO dates, yyyy-mm-dd. Days outside the range are disabled and the field says why. */
    min?: string;
    max?: string;
    /** 0 is Sunday, 1 is Monday. */
    weekStart?: number;
    /** BCP 47 tag for month and day names and the shown format. Defaults to the page language, else en-US. */
    locale?: string;
    /** Shows the calendar without a field. */
    inline?: boolean;
    id?: string;
    disabled?: boolean;
    readonly?: boolean;
  }>(),
  { inline: false, disabled: false, readonly: false },
);

const model = defineModel<string | null>({ default: null });

const uid = useId();
const inputId = computed(() => props.id ?? `sg-dp-${uid}`);
const baseId = inputId;
const panelId = computed(() => `${baseId.value}-panel`);
const titleId = computed(() => `${panelId.value}-t`);
const errId = computed(() => `${baseId.value}-e`);

const docLang = ref("");
const loc = computed(() => props.locale || docLang.value || "en-US");
const ws = computed(() => (props.weekStart ?? 0) % 7);
const minD = computed(() => fromIso(props.min));
const maxD = computed(() => fromIso(props.max));
const fLong = computed(() => new Intl.DateTimeFormat(loc.value, { weekday: "long", year: "numeric", month: "long", day: "numeric" }));
const fShow = computed(() => new Intl.DateTimeFormat(loc.value, { year: "numeric", month: "short", day: "numeric" }));
const fMonth = computed(() => new Intl.DateTimeFormat(loc.value, { month: "long", year: "numeric" }));
const fWeek = computed(() => new Intl.DateTimeFormat(loc.value, { weekday: "short" }));
const fWeekLong = computed(() => new Intl.DateTimeFormat(loc.value, { weekday: "long" }));

const sel = computed(() => fromIso(model.value));

function inRange(d: Date) {
  return (!minD.value || d >= minD.value) && (!maxD.value || d <= maxD.value);
}
function clamp(d: Date) {
  return minD.value && d < minD.value ? minD.value : maxD.value && d > maxD.value ? maxD.value : d;
}

const startD = clamp(sel.value || today());
const focusD = ref(startD);
const view = ref(new Date(startD.getFullYear(), startD.getMonth(), 1));
const open = ref(false);
const text = ref(sel.value ? fShow.value.format(sel.value) : "");
const invalid = ref(false);
const errorMsg = ref("");
const wrapper = ref<HTMLElement>();
const control = ref<HTMLElement>();
const panel = ref<HTMLElement>();
const input = ref<HTMLInputElement>();
const panelStyle = ref<Record<string, string>>({});
let blurTimer: ReturnType<typeof setTimeout> | undefined;

const toggleDisabled = computed(() => props.disabled || props.readonly);

const weekdays = computed(() =>
  Array.from({ length: 7 }, (_, i) => {
    const d = new Date(2023, 0, 1 + ((ws.value + i) % 7));
    return { short: fWeek.value.format(d), long: fWeekLong.value.format(d) };
  }),
);

const rows = computed(() => {
  const y = view.value.getFullYear();
  const m = view.value.getMonth();
  const lead = (new Date(y, m, 1).getDay() - ws.value + 7) % 7;
  const count = new Date(y, m + 1, 0).getDate();
  const t = +today();
  const out: ({ n: number; date: string; label: string; selected: boolean; focus: boolean; current: boolean; off: boolean } | null)[][] = [];
  for (let r = 0, n = Math.ceil((lead + count) / 7); r < n; r++) {
    const row = [];
    for (let c = 0; c < 7; c++) {
      const day = r * 7 + c - lead + 1;
      if (day < 1 || day > count) {
        row.push(null);
        continue;
      }
      const d = new Date(y, m, day);
      row.push({
        n: day,
        date: iso(d),
        label: fLong.value.format(d),
        selected: !!sel.value && +d === +sel.value,
        focus: +d === +focusD.value,
        current: +d === t,
        off: !inRange(d),
      });
    }
    out.push(row);
  }
  return out;
});

const title = computed(() => fMonth.value.format(view.value));
const prevDisabled = computed(() => !!minD.value && new Date(view.value.getFullYear(), view.value.getMonth(), 0) < minD.value);
const nextDisabled = computed(() => !!maxD.value && new Date(view.value.getFullYear(), view.value.getMonth() + 1, 1) > maxD.value);
const todayDisabled = computed(() => !inRange(today()));

function focusDay() {
  panel.value?.querySelector<HTMLElement>(`[data-date="${iso(focusD.value)}"]`)?.focus();
}
function show(d: Date, focus: boolean) {
  focusD.value = d;
  view.value = new Date(d.getFullYear(), d.getMonth(), 1);
  if (focus) nextTick(focusDay);
}

function setError(msg: string | null) {
  if (props.inline) return;
  if (msg) {
    errorMsg.value = msg;
    invalid.value = true;
  } else invalid.value = false;
}
function fmtRange() {
  const f = fShow.value;
  return minD.value && maxD.value
    ? `Choose a date from ${f.format(minD.value)} to ${f.format(maxD.value)}.`
    : minD.value
      ? `Choose ${f.format(minD.value)} or later.`
      : `Choose ${f.format(maxD.value!)} or earlier.`;
}
function commit(reformat: boolean) {
  const v = text.value.trim();
  const before = model.value ?? "";
  if (!v) {
    setError(null);
    if (before) model.value = null;
    return;
  }
  if (sel.value && v === fShow.value.format(sel.value)) return setError(null);
  const d = parse(v);
  if (!d) return setError("Enter a date like 2026-11-03.");
  if (!inRange(d)) return setError(fmtRange());
  setError(null);
  if (reformat) text.value = fShow.value.format(d);
  if (before !== iso(d)) model.value = iso(d);
}
function select(d: Date) {
  if (!inRange(d)) return;
  model.value = iso(d);
  if (!props.inline) {
    text.value = fShow.value.format(d);
    setError(null);
  }
  if (props.inline) show(d, true);
  else closePanel(true);
}

function position() {
  const c = control.value;
  const w = wrapper.value;
  const p = panel.value;
  if (!c || !w || !p) return;
  const cr = c.getBoundingClientRect();
  const below = window.innerHeight - cr.bottom;
  const above = cr.top;
  panelStyle.value =
    below < p.offsetHeight + 8 && above > below
      ? { top: "auto", bottom: w.offsetHeight - c.offsetTop + 4 + "px" }
      : { bottom: "auto", top: c.offsetTop + c.offsetHeight + 4 + "px" };
}
function openPanel() {
  if (open.value || toggleDisabled.value) return;
  open.value = true;
  show(clamp(sel.value || today()), true);
  nextTick(position);
}
function closePanel(refocus: boolean) {
  if (!open.value) return;
  open.value = false;
  if (refocus) input.value?.focus();
}

function onInputKeydown(e: KeyboardEvent) {
  if (e.key === "ArrowDown" && !props.readonly && !props.disabled) {
    e.preventDefault();
    openPanel();
  } else if (e.key === "Escape" && open.value) {
    e.preventDefault();
    closePanel(false);
  } else if (e.key === "Enter") commit(true);
}
function onInput(e: Event) {
  text.value = (e.target as HTMLInputElement).value;
  if (invalid.value) commit(false);
}

function onPanelClick(e: MouseEvent) {
  const b = (e.target as Element).closest("button");
  if (!b || b.disabled) return;
  if (b.classList.contains("sg-datepicker__day")) select(fromIso(b.getAttribute("data-date"))!);
  else if (b.hasAttribute("data-nav")) {
    show(clamp(addMonths(focusD.value, parseInt(b.getAttribute("data-nav")!, 10))), false);
    nextTick(() => {
      if (prevDisabled.value || nextDisabled.value) focusDay();
    });
  } else if (b.classList.contains("sg-datepicker__today")) select(today());
}
function onPanelKeydown(e: KeyboardEvent) {
  if (e.key === "Escape" && !props.inline) {
    e.preventDefault();
    e.stopPropagation();
    closePanel(true);
    return;
  }
  const b = (e.target as Element).closest?.(".sg-datepicker__day");
  if (!b) return;
  const d = fromIso(b.getAttribute("data-date"))!;
  const off = (d.getDay() - ws.value + 7) % 7;
  let n: Date | null = null;
  if (e.key === "ArrowLeft") n = addDays(d, -1);
  else if (e.key === "ArrowRight") n = addDays(d, 1);
  else if (e.key === "ArrowUp") n = addDays(d, -7);
  else if (e.key === "ArrowDown") n = addDays(d, 7);
  else if (e.key === "Home") n = addDays(d, -off);
  else if (e.key === "End") n = addDays(d, 6 - off);
  else if (e.key === "PageUp") n = addMonths(d, e.shiftKey ? -12 : -1);
  else if (e.key === "PageDown") n = addMonths(d, e.shiftKey ? 12 : 1);
  if (!n) return;
  e.preventDefault();
  show(clamp(n), true);
}

function onDocMousedown(e: MouseEvent) {
  if (!wrapper.value?.contains(e.target as Node)) closePanel(false);
}
function onFocusout() {
  blurTimer = setTimeout(() => {
    if (!wrapper.value?.contains(document.activeElement)) closePanel(false);
  }, 0);
}
function onResize() {
  if (open.value) position();
}

// Set as a property, not a bound value, so the DOM carries no value attribute (matches the vanilla markup).
watchEffect(
  () => {
    const el = input.value;
    if (el && el.value !== text.value) el.value = text.value;
  },
  { flush: "post" },
);

watch(model, (v) => {
  const d = fromIso(v);
  if (!d) {
    if (!props.inline && !v && parse(text.value)) text.value = "";
    return;
  }
  if (!props.inline && v !== iso(parse(text.value) ?? new Date(NaN))) text.value = fShow.value.format(d);
  if (d.getFullYear() !== view.value.getFullYear() || d.getMonth() !== view.value.getMonth()) show(clamp(d), false);
});

onMounted(() => {
  docLang.value = document.documentElement.lang;
  if (props.inline) return;
  document.addEventListener("mousedown", onDocMousedown);
  window.addEventListener("resize", onResize);
});
onBeforeUnmount(() => {
  document.removeEventListener("mousedown", onDocMousedown);
  window.removeEventListener("resize", onResize);
  clearTimeout(blurTimer);
});
</script>

<template>
  <div
    ref="wrapper"
    class="sg-datepicker"
    :class="{ 'sg-datepicker--inline': inline }"
    data-sg-datepicker
    :data-value="model || undefined"
    :data-min="min"
    :data-max="max"
    :data-week-start="weekStart"
    :data-locale="locale"
    :data-open="!inline && open ? 'true' : undefined"
    @focusout="!inline && onFocusout()"
  >
    <div v-if="!inline" class="sg-field" :data-invalid="invalid ? 'true' : undefined">
      <div ref="control" class="sg-field__control">
        <input
          :id="inputId"
          ref="input"
          class="sg-field__input"
          placeholder=" "
          autocomplete="off"
          :disabled="disabled"
          :readonly="readonly"
          :aria-invalid="invalid ? 'true' : undefined"
          :aria-describedby="errId"
          @keydown="onInputKeydown"
          @input="onInput"
          @blur="commit(true)"
        />
        <label class="sg-field__label" :for="inputId">{{ label }}</label>
        <button
          type="button"
          class="sg-datepicker__toggle"
          aria-label="Choose date"
          aria-haspopup="dialog"
          :aria-expanded="open ? 'true' : 'false'"
          :aria-controls="panelId"
          :disabled="toggleDisabled"
          @click="open ? closePanel(false) : openPanel()"
        >
          <SgIcon name="calendar" />
        </button>
      </div>
      <div class="sg-field__foot">
        <p v-if="help" class="sg-field__help">{{ help }}</p>
        <p :id="errId" class="sg-field__error">{{ errorMsg }}</p>
      </div>
    </div>
    <div
      :id="panelId"
      ref="panel"
      class="sg-datepicker__panel"
      role="dialog"
      :aria-label="inline ? 'Calendar' : 'Choose date'"
      :hidden="!inline && !open"
      :style="panelStyle"
      @click="onPanelClick"
      @keydown="onPanelKeydown"
    >
      <div class="sg-datepicker__head">
        <button type="button" class="sg-datepicker__nav" data-nav="-1" aria-label="Previous month" :disabled="prevDisabled">
          <SgIcon name="prev" />
        </button>
        <div :id="titleId" class="sg-datepicker__title" aria-live="polite">{{ title }}</div>
        <button type="button" class="sg-datepicker__nav" data-nav="1" aria-label="Next month" :disabled="nextDisabled">
          <SgIcon name="next" />
        </button>
      </div>
      <table class="sg-datepicker__grid" role="grid" :aria-labelledby="titleId">
        <thead>
          <tr>
            <th v-for="w in weekdays" :key="w.long" class="sg-datepicker__weekday" scope="col" :aria-label="w.long">{{ w.short }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, r) in rows" :key="r">
            <template v-for="(c, i) in row" :key="i">
              <td v-if="!c" class="sg-datepicker__cell"></td>
              <td v-else class="sg-datepicker__cell" role="gridcell" :aria-selected="c.selected ? 'true' : 'false'">
                <button
                  type="button"
                  class="sg-datepicker__day"
                  :data-date="c.date"
                  :tabindex="c.focus ? '0' : '-1'"
                  :aria-label="c.label"
                  :aria-current="c.current ? 'date' : undefined"
                  :disabled="c.off"
                >
                  {{ c.n }}
                </button>
              </td>
            </template>
          </tr>
        </tbody>
      </table>
      <div class="sg-datepicker__foot">
        <button type="button" class="sg-datepicker__today" :disabled="todayDisabled">Today</button>
      </div>
    </div>
  </div>
</template>
