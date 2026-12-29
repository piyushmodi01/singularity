<script setup lang="ts">
import { computed, provide, useId } from "vue";
import { choiceGroupKey } from "./group";

defineOptions({ name: "SgChoiceGroup" });

const props = withDefaults(
  defineProps<{
    /** Renders a fieldset with this legend. Use it for radios and related checkboxes. */
    legend?: string;
    layout?: "column" | "row";
    /** Shared name of the radios inside. Generated when left out. */
    name?: string;
  }>(),
  { layout: "column" },
);

/** The selected value of the radios inside. */
const model = defineModel<unknown>();
const generated = useId();
provide(choiceGroupKey, { name: computed(() => props.name ?? generated), model });

const classes = computed(() => ["sg-choice-group", { "sg-choice-group--row": props.layout === "row" }]);
</script>

<template>
  <fieldset v-if="legend" :class="classes">
    <legend class="sg-choice-group__legend">{{ legend }}</legend>
    <slot />
  </fieldset>
  <div v-else :class="classes"><slot /></div>
</template>
