<script setup lang="ts">
import { computed, ref } from "vue";
import { usePillGroup } from "../shared/usePillGroup";
import type { SgSegmentedItem } from "./types";

defineOptions({ name: "SgSegmented" });

const props = withDefaults(
  defineProps<{
    /** Two to five items with short labels. */
    items: SgSegmentedItem[];
    size?: "sm" | "md" | "lg";
    /** Fills the row; items share width. */
    block?: boolean;
  }>(),
  { size: "md", block: false },
);

/** The selected item's value. Falls back to the first enabled item. */
const model = defineModel<string>();
const emit = defineEmits<{ change: [value: string] }>();

const group = ref<HTMLElement | null>(null);
const valueOf = (item: SgSegmentedItem) => item.value ?? item.label;
const current = computed(() => model.value ?? props.items.find((i) => !i.disabled)?.value ?? props.items.find((i) => !i.disabled)?.label);
const classes = computed(() => [
  "sg-segmented",
  { "sg-segmented--sm": props.size === "sm", "sg-segmented--lg": props.size === "lg", "sg-segmented--block": props.block },
]);

function select(index: number) {
  const item = props.items[index];
  if (!item) return;
  const value = valueOf(item);
  model.value = value;
  emit("change", value);
}

usePillGroup(group, {
  itemSelector: ".sg-segmented__item",
  selectedAttr: "aria-checked",
  onSelect: (_el, index) => select(index),
  source: current,
});
</script>

<template>
  <div ref="group" :class="classes" role="radiogroup">
    <button
      v-for="item in items"
      :key="valueOf(item)"
      type="button"
      class="sg-segmented__item"
      role="radio"
      :aria-checked="valueOf(item) === current ? 'true' : 'false'"
      :tabindex="valueOf(item) === current ? 0 : -1"
      :disabled="item.disabled"
      :data-value="item.value"
    >
      {{ item.label }}
    </button>
  </div>
</template>
