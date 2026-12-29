<script setup lang="ts">
import { computed } from "vue";

defineOptions({ name: "SgCard", inheritAttrs: false });

const props = withDefaults(
  defineProps<{
    size?: "sm" | "md" | "lg";
    variant?: "default" | "flat";
    /** Makes the whole card one target: a link with `href`, otherwise a button. Never put buttons inside. */
    interactive?: boolean;
    href?: string;
    /** Interactive and unavailable. Renders a plain element with aria-disabled, no tab stop. */
    disabled?: boolean;
    loading?: boolean;
  }>(),
  { size: "md", variant: "default", interactive: false, disabled: false, loading: false },
);

/**
 * Selected state of an interactive button card, as aria-pressed. Leave it unset for a card that
 * is not a toggle; bind `v-model:pressed` (starting at false) to make it one.
 */
const pressed = defineModel<boolean | undefined>("pressed", { default: undefined });

const unavailable = computed(() => props.interactive && props.disabled);
const tag = computed(() => (!props.interactive || props.disabled ? "div" : props.href ? "a" : "button"));
const classes = computed(() => [
  "sg-card",
  props.size !== "md" ? `sg-card--${props.size}` : "",
  props.variant !== "default" ? `sg-card--${props.variant}` : "",
  props.interactive ? "sg-card--interactive" : "",
]);

function onClick() {
  if (tag.value === "button" && pressed.value !== undefined) pressed.value = !pressed.value;
}
</script>

<template>
  <component
    :is="tag"
    v-bind="$attrs"
    :class="classes"
    :href="tag === 'a' ? href : undefined"
    :type="tag === 'button' ? 'button' : undefined"
    :style="tag === 'button' ? { textAlign: 'start' } : undefined"
    :aria-pressed="tag === 'button' && pressed !== undefined ? String(pressed) : undefined"
    :aria-disabled="unavailable ? 'true' : undefined"
    :aria-busy="loading ? 'true' : undefined"
    :data-loading="loading ? 'true' : undefined"
    @click="onClick"
  >
    <div v-if="$slots.media" class="sg-card__media"><slot name="media" /></div>
    <p v-if="$slots.eyebrow" class="sg-card__eyebrow"><slot name="eyebrow" /></p>
    <div v-if="$slots.header" class="sg-card__header">
      <h3 v-if="$slots.title" class="sg-card__title"><slot name="title" /></h3>
      <slot name="header" />
    </div>
    <h3 v-else-if="$slots.title" class="sg-card__title"><slot name="title" /></h3>
    <p v-if="$slots.body" class="sg-card__body"><slot name="body" /></p>
    <slot />
    <div v-if="$slots.footer" class="sg-card__footer"><slot name="footer" /></div>
  </component>
</template>
