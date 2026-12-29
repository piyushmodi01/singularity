<script setup lang="ts">
import { computed } from "vue";

defineOptions({ name: "SgButton", inheritAttrs: false });

const props = withDefaults(
  defineProps<{
    variant?: "primary" | "secondary" | "ghost" | "danger";
    size?: "sm" | "md" | "lg";
    /** Square button for one icon. Needs an aria-label. */
    icon?: boolean;
    loading?: boolean;
    /** Renders an anchor instead of a button. */
    href?: string;
    type?: "button" | "submit" | "reset";
  }>(),
  { variant: "secondary", size: "md", icon: false, loading: false, type: "button" },
);

const tag = computed(() => (props.href ? "a" : "button"));
const classes = computed(() => [
  "sg-btn",
  `sg-btn--${props.variant}`,
  `sg-btn--${props.size}`,
  { "sg-btn--icon": props.icon },
]);

// The primary button's glow follows a fine pointer; the CSS reads --sg-mx / --sg-my.
function move(e: PointerEvent) {
  if (props.variant !== "primary" || e.pointerType !== "mouse") return;
  const el = e.currentTarget as HTMLElement;
  const r = el.getBoundingClientRect();
  el.style.setProperty("--sg-mx", e.clientX - r.left + "px");
  el.style.setProperty("--sg-my", e.clientY - r.top + "px");
}
function leave(e: PointerEvent) {
  const el = e.currentTarget as HTMLElement;
  el.style.removeProperty("--sg-mx");
  el.style.removeProperty("--sg-my");
}
</script>

<template>
  <component
    :is="tag"
    v-bind="$attrs"
    :class="classes"
    :href="href"
    :type="href ? undefined : type"
    :aria-busy="loading ? 'true' : undefined"
    :aria-disabled="href && $attrs.disabled !== undefined ? 'true' : undefined"
    @pointermove="move"
    @pointerleave="leave"
  >
    <span v-if="loading" class="sg-btn__spinner" aria-hidden="true"></span>
    <slot />
  </component>
</template>
