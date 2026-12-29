<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, useId } from "vue";
import type { SgSelectOption } from "./types";

defineOptions({ name: "SgSelect" });

const props = withDefaults(
  defineProps<{
    options: SgSelectOption[];
    /** Floating label text. */
    label: string;
    /** Multi-select: the list stays open and the model is a string[]. */
    multiple?: boolean;
    /** Renders the hidden input that carries the value in a form (multi is comma separated). */
    name?: string;
    /** Id of the trigger, so the label and outside labels resolve. */
    id?: string;
    disabled?: boolean;
  }>(),
  { multiple: false, disabled: false },
);

const model = defineModel<string | string[]>();

const uid = useId();
const triggerId = computed(() => props.id ?? `sg-sel-${uid}`);
const listId = computed(() => `${triggerId.value}-list`);
const optId = (i: number) => `${triggerId.value}-o${i}`;

const open = ref(false);
const active = ref(-1);
const root = ref<HTMLElement>();
const trigger = ref<HTMLButtonElement>();
const listEl = ref<HTMLElement>();
let buf = "";
let bufTimer: ReturnType<typeof setTimeout> | undefined;
let blurTimer: ReturnType<typeof setTimeout> | undefined;

const selectedValues = computed<string[]>(() => {
  const m = model.value;
  if (props.multiple) return Array.isArray(m) ? m : m ? [m] : [];
  const one = Array.isArray(m) ? m[0] : m;
  return one ? [one] : [];
});
const isSelected = (o: SgSelectOption) => selectedValues.value.includes(o.value);
const isDisabled = (o: SgSelectOption) => !!o.disabled;
const enabledIdx = computed(() => props.options.map((o, i) => (isDisabled(o) ? -1 : i)).filter((i) => i >= 0));

const selectedOptions = computed(() => props.options.filter(isSelected));
const text = computed(() => {
  const sel = selectedOptions.value;
  if (props.multiple) return sel.length > 2 ? `${sel.length} selected` : sel.map((o) => o.label.trim()).join(", ");
  return sel[0] ? sel[0].label.trim() : "";
});
const hiddenValue = computed(() => selectedOptions.value.map((o) => o.value).join(","));

function setActive(i: number | undefined) {
  if (i === undefined) return;
  active.value = i;
  listEl.value?.children[i]?.scrollIntoView?.({ block: "nearest" });
}

function openList() {
  if (open.value || props.disabled) return;
  open.value = true;
  const sel = props.options.findIndex(isSelected);
  setActive(sel >= 0 ? sel : enabledIdx.value[0]);
}
function closeList(refocus: boolean) {
  if (!open.value) return;
  open.value = false;
  active.value = -1;
  if (refocus) trigger.value?.focus();
}
function choose(i: number) {
  const o = props.options[i];
  if (!o || isDisabled(o)) return;
  if (props.multiple) {
    const on = !isSelected(o);
    model.value = props.options.filter((x) => (x === o ? on : isSelected(x))).map((x) => x.value);
  } else {
    model.value = o.value;
    closeList(true);
  }
}

function onKeydown(e: KeyboardEvent) {
  const en = enabledIdx.value;
  const openNow = open.value;
  const i = en.indexOf(active.value);
  if (e.key === "ArrowDown" || e.key === "ArrowUp") {
    e.preventDefault();
    if (!openNow) {
      openList();
      return;
    }
    setActive(en[e.key === "ArrowDown" ? Math.min(en.length - 1, i + 1) : Math.max(0, i - 1)]);
  } else if (e.key === "Home" && openNow) {
    e.preventDefault();
    setActive(en[0]);
  } else if (e.key === "End" && openNow) {
    e.preventDefault();
    setActive(en[en.length - 1]);
  } else if (e.key === "Enter" || e.key === " ") {
    if (e.key === " " && buf) return;
    e.preventDefault();
    if (!openNow) openList();
    else if (active.value >= 0) choose(active.value);
  } else if (e.key === "Escape" && openNow) {
    e.preventDefault();
    closeList(true);
  } else if (e.key === "Tab") closeList(false);
  else if (e.key.length === 1 && !e.metaKey && !e.ctrlKey) {
    buf += e.key.toLowerCase();
    clearTimeout(bufTimer);
    bufTimer = setTimeout(() => (buf = ""), 600);
    const hit = en.find((n) => props.options[n].label.trim().toLowerCase().startsWith(buf));
    if (hit !== undefined) {
      if (!openNow) openList();
      setActive(hit);
    }
  }
}

function onHover(i: number) {
  if (!isDisabled(props.options[i])) setActive(i);
}
function onBlur() {
  blurTimer = setTimeout(() => {
    if (!root.value?.contains(document.activeElement)) closeList(false);
  }, 0);
}
function onDocMousedown(e: MouseEvent) {
  if (!root.value?.contains(e.target as Node)) closeList(false);
}

onMounted(() => document.addEventListener("mousedown", onDocMousedown));
onBeforeUnmount(() => {
  document.removeEventListener("mousedown", onDocMousedown);
  clearTimeout(bufTimer);
  clearTimeout(blurTimer);
});
</script>

<template>
  <div
    ref="root"
    class="sg-field sg-select"
    :data-multiple="multiple ? '' : undefined"
    :data-filled="text ? 'true' : 'false'"
    :data-open="open ? 'true' : undefined"
  >
    <div class="sg-field__control">
      <button
        :id="triggerId"
        ref="trigger"
        type="button"
        class="sg-select__trigger"
        role="combobox"
        aria-haspopup="listbox"
        :aria-controls="listId"
        :aria-expanded="open ? 'true' : 'false'"
        :aria-activedescendant="open && active >= 0 ? optId(active) : undefined"
        :disabled="disabled"
        @click="open ? closeList(false) : openList()"
        @keydown="onKeydown"
        @blur="onBlur"
      >
        <span class="sg-select__value">{{ text }}</span>
      </button>
      <label class="sg-field__label" :for="triggerId">{{ label }}</label>
    </div>
    <ul
      :id="listId"
      ref="listEl"
      class="sg-select__list"
      role="listbox"
      :aria-multiselectable="multiple ? 'true' : undefined"
      :hidden="!open"
      @mousedown.prevent
    >
      <li
        v-for="(o, i) in options"
        :id="optId(i)"
        :key="o.value"
        class="sg-select__option"
        role="option"
        :aria-selected="isSelected(o) ? 'true' : 'false'"
        :aria-disabled="o.disabled ? 'true' : undefined"
        :data-value="o.value"
        :data-active="open && active === i ? 'true' : undefined"
        @click="choose(i)"
        @mousemove="onHover(i)"
      >
        {{ o.label }}
      </li>
    </ul>
    <input v-if="name" type="hidden" :name="name" :value="hiddenValue" />
  </div>
</template>
