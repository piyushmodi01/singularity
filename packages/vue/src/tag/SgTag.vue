<script setup lang="ts">
import { computed, useSlots } from "vue";
import { SgIcon } from "../shared/SgIcon";

defineOptions({ name: "SgTag" });

const props = withDefaults(
  defineProps<{
    color?: "neutral" | "ember" | "blue" | "violet" | "cyan" | "fuchsia" | "slate";
    size?: "sm" | "md";
    /** Adds a remove button. Emits `remove`. */
    removable?: boolean;
    /** Accessible name of the remove button; defaults to "Remove" plus the tag text. */
    removeLabel?: string;
    /** Renders a toggle button. Use v-model:pressed. */
    selectable?: boolean;
    pressed?: boolean;
    disabled?: boolean;
  }>(),
  { color: "neutral", size: "md", removable: false, selectable: false, pressed: false, disabled: false },
);

const emit = defineEmits<{ remove: []; "update:pressed": [value: boolean] }>();
const slots = useSlots();

const classes = computed(() => [
  "sg-tag",
  { "sg-tag--sm": props.size === "sm", "sg-tag--icon": !!slots.icon },
  props.color !== "neutral" ? `sg-tag--${props.color}` : "",
]);
</script>

<template>
  <button
    v-if="selectable"
    type="button"
    :class="classes"
    :aria-pressed="pressed ? 'true' : 'false'"
    :disabled="disabled"
    @click="emit('update:pressed', !pressed)"
  >
    <slot name="icon" /><slot />
  </button>
  <span v-else :class="classes" :aria-disabled="disabled ? 'true' : undefined">
    <slot name="icon" /><slot />
    <button
      v-if="removable"
      type="button"
      class="sg-tag__remove"
      :aria-label="removeLabel"
      :disabled="disabled"
      @click="emit('remove')"
    >
      <SgIcon name="close" />
    </button>
  </span>
</template>
