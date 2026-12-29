<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, useId } from "vue";
import SgLogo from "../footer/SgLogo.vue";

defineOptions({ name: "SgNav" });

const props = withDefaults(
  defineProps<{
    /** Hide on scroll down, show on scroll up. Never hides while focus is inside or the menu is open. */
    autohide?: boolean;
    brandHref?: string;
    /** Accessible name of the links landmark. */
    linksLabel?: string;
    /** Accessible name of the mobile menu toggle. */
    menuLabel?: string;
  }>(),
  { autohide: false, brandHref: "/", linksLabel: "Primary", menuLabel: "Menu" },
);

/** Mobile menu state. */
const open = defineModel<boolean>("open", { default: false });

const OFFSET = "calc(var(--control-lg) + var(--space-24))";
const root = ref<HTMLElement | null>(null);
const toggle = ref<HTMLButtonElement | null>(null);
const hidden = ref<boolean | null>(null);
const id = useId();
let last = 0;

function setOffset(v: string) {
  document.documentElement.style.setProperty("--sg-nav-offset", v);
}
function onScroll() {
  if (!props.autohide) return;
  const y = window.scrollY;
  const dy = y - last;
  if (Math.abs(dy) < 8) return;
  const focusInside = !!root.value?.contains(document.activeElement);
  const hide = y > 120 && dy > 0 && !focusInside && !open.value;
  hidden.value = hide;
  setOffset(hide ? "0px" : OFFSET);
  last = y;
}
function onFocusin() {
  if (!props.autohide) return;
  hidden.value = false;
  setOffset(OFFSET);
}
function onDocClick(e: MouseEvent) {
  if (open.value && root.value && !root.value.contains(e.target as Node)) open.value = false;
}
function onKeydown(e: KeyboardEvent) {
  if (e.key === "Escape" && open.value) {
    open.value = false;
    toggle.value?.focus();
  }
}

onMounted(() => {
  last = window.scrollY;
  if (props.autohide) setOffset(OFFSET);
  window.addEventListener("scroll", onScroll, { passive: true });
  document.addEventListener("click", onDocClick);
});
onBeforeUnmount(() => {
  window.removeEventListener("scroll", onScroll);
  document.removeEventListener("click", onDocClick);
  if (props.autohide) document.documentElement.style.removeProperty("--sg-nav-offset");
});
</script>

<template>
  <header
    ref="root"
    :id="id"
    class="sg-nav"
    :data-autohide="autohide ? '' : undefined"
    :data-open="open ? 'true' : undefined"
    :data-hidden="hidden === null ? undefined : hidden ? 'true' : 'false'"
    @keydown="onKeydown"
    @focusin="onFocusin"
  >
    <div class="sg-nav__bar">
      <a class="sg-nav__brand" :href="brandHref"><SgLogo /><slot name="brand">Singularity</slot></a>
      <nav class="sg-nav__links" :aria-label="linksLabel"><slot name="links" /></nav>
      <div class="sg-nav__actions"><slot name="actions" /></div>
      <button
        ref="toggle"
        type="button"
        class="sg-nav__toggle"
        :aria-label="menuLabel"
        :aria-controls="id"
        :aria-expanded="open ? 'true' : 'false'"
        @click="open = !open"
      >
        <svg class="sg-icon" viewBox="0 0 16 16" fill="none"><path d="M2.5 5h11M2.5 11h11" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" /></svg>
      </button>
    </div>
  </header>
</template>
