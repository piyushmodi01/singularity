<script lang="ts">
const FOCUSABLE =
  'a[href],button:not([disabled]),input:not([disabled]):not([type="hidden"]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';
const stack: object[] = [];
let previousOverflow = "";

function inertSiblings(from: Element, on: boolean) {
  let n: Element | null = from;
  while (n && n !== document.body && n.parentElement) {
    for (const s of Array.from(n.parentElement.children)) {
      if (s === n || s.tagName === "SCRIPT" || s.tagName === "STYLE") continue;
      if (on) {
        if (!s.hasAttribute("inert")) {
          s.setAttribute("inert", "");
          s.setAttribute("data-sg-inert", "");
        }
      } else if (s.hasAttribute("data-sg-inert")) {
        s.removeAttribute("inert");
        s.removeAttribute("data-sg-inert");
      }
    }
    n = n.parentElement;
  }
}

function visible(el: HTMLElement) {
  if (el.closest("[hidden]")) return false;
  const cs = getComputedStyle(el);
  return cs.display !== "none" && cs.visibility !== "hidden";
}
</script>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, useId, watch } from "vue";
import { SgIcon } from "../shared/SgIcon";

defineOptions({ name: "SgModal", inheritAttrs: false });

const props = withDefaults(
  defineProps<{
    size?: "sm" | "md" | "lg";
    /** `confirm` drops the close button and footer rule, and starts focus on the safe action. */
    variant?: "default" | "confirm";
    /** Blocks Escape and scrim dismissal. Use only for work in progress. */
    persistent?: boolean;
    /** Rendered as the labelled heading. Use the `header` slot for custom markup. */
    title?: string;
    description?: string;
  }>(),
  { size: "md", variant: "default", persistent: false },
);

const isOpen = defineModel<boolean>({ default: false });
const emit = defineEmits<{ open: []; close: [] }>();

const uid = useId();
const titleId = `${uid}-title`;
const descId = `${uid}-desc`;
const rootEl = ref<HTMLElement>();
const panelEl = ref<HTMLElement>();
const layer = ref(0);
const labelledby = ref<string>();
const describedby = ref<string>();

const token = {};
let active = false;
let opener: HTMLElement | null = null;

const classes = computed(() => [
  "sg-modal",
  props.size !== "md" ? `sg-modal--${props.size}` : "",
  props.variant === "confirm" ? "sg-modal--confirm" : "",
]);

function close() {
  isOpen.value = false;
}

function first(scope: Element | null) {
  return scope ? Array.from(scope.querySelectorAll<HTMLElement>(FOCUSABLE))[0] : undefined;
}

function wire() {
  const m = rootEl.value!;
  const t = m.querySelector<HTMLElement>(".sg-modal__title");
  if (t) {
    if (!t.id) t.id = titleId;
    labelledby.value = t.id;
  } else labelledby.value = undefined;
  const d = m.querySelector<HTMLElement>(".sg-modal__desc");
  if (d) {
    if (!d.id) d.id = descId;
    describedby.value = d.id;
  } else describedby.value = undefined;
}

function initialFocus(): HTMLElement {
  const m = rootEl.value!;
  let f =
    m.querySelector<HTMLElement>("[autofocus]") ||
    first(m.querySelector(".sg-modal__body")) ||
    first(m.querySelector(".sg-modal__footer")) ||
    m.querySelector<HTMLElement>(".sg-modal__close");
  if (props.variant === "confirm") f = m.querySelector<HTMLElement>(".sg-modal__footer .sg-btn--secondary") || f;
  return f || panelEl.value!;
}

function onKeydown(e: KeyboardEvent) {
  if (stack[stack.length - 1] !== token) return;
  if (e.key === "Escape" && !props.persistent) {
    e.preventDefault();
    close();
    return;
  }
  if (e.key !== "Tab") return;
  const items = Array.from(panelEl.value!.querySelectorAll<HTMLElement>(FOCUSABLE)).filter(visible);
  if (!items.length) {
    e.preventDefault();
    return;
  }
  const firstItem = items[0];
  const lastItem = items[items.length - 1];
  const outside = !rootEl.value!.contains(document.activeElement);
  if (e.shiftKey && (document.activeElement === firstItem || outside)) {
    e.preventDefault();
    lastItem.focus();
  } else if (!e.shiftKey && (document.activeElement === lastItem || outside)) {
    e.preventDefault();
    firstItem.focus();
  }
}

function onScrim() {
  if (!props.persistent) close();
}

function beforeOpen() {
  if (active) return;
  active = true;
  opener = document.activeElement instanceof HTMLElement ? document.activeElement : null;
  layer.value = stack.length;
  stack.push(token);
}

function afterOpen() {
  if (!active || !rootEl.value) return;
  inertSiblings(rootEl.value, true);
  if (stack.length === 1) {
    previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
  }
  document.addEventListener("keydown", onKeydown);
  wire();
  initialFocus().focus();
  emit("open");
}

function release(notify: boolean) {
  if (!active) return;
  active = false;
  document.removeEventListener("keydown", onKeydown);
  const i = stack.indexOf(token);
  if (i >= 0) stack.splice(i, 1);
  if (rootEl.value) inertSiblings(rootEl.value, false);
  if (!stack.length) document.body.style.overflow = previousOverflow;
  if (opener && opener.isConnected) opener.focus();
  opener = null;
  if (notify) emit("close");
}

watch(isOpen, (v) => v && beforeOpen(), { flush: "pre" });
watch(isOpen, (v) => (v ? afterOpen() : release(true)), { flush: "post" });
onMounted(() => {
  if (!isOpen.value) return;
  beforeOpen();
  nextTick(afterOpen);
});
onBeforeUnmount(() => release(false));
</script>

<template>
  <Teleport to="body">
    <div
      ref="rootEl"
      v-bind="$attrs"
      :class="classes"
      :hidden="!isOpen"
      :style="isOpen ? { zIndex: `calc(var(--layer-modal) + ${layer})` } : undefined"
      :data-persistent="persistent ? '' : undefined"
    >
      <div class="sg-modal__scrim" @click="onScrim"></div>
      <div
        ref="panelEl"
        class="sg-modal__panel"
        :tabindex="isOpen ? -1 : undefined"
        :role="isOpen ? (variant === 'confirm' ? 'alertdialog' : 'dialog') : undefined"
        :aria-modal="isOpen ? 'true' : undefined"
        :aria-labelledby="isOpen ? labelledby : undefined"
        :aria-describedby="isOpen ? describedby : undefined"
      >
        <div class="sg-modal__header">
          <div>
            <slot name="header" :titleId="titleId" :descriptionId="descId" :close="close">
              <h2 v-if="title" :id="titleId" class="sg-modal__title">{{ title }}</h2>
              <p v-if="description" :id="descId" class="sg-modal__desc">{{ description }}</p>
            </slot>
          </div>
          <button v-if="variant !== 'confirm'" type="button" class="sg-modal__close" data-sg-close="" aria-label="Close" @click="close">
            <SgIcon name="close" />
          </button>
        </div>
        <div v-if="$slots.default" class="sg-modal__body"><slot :close="close" /></div>
        <div v-if="$slots.footer" class="sg-modal__footer"><slot name="footer" :close="close" /></div>
      </div>
    </div>
  </Teleport>
</template>
