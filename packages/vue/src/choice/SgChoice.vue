<script setup lang="ts">
import { computed, inject, onMounted, useAttrs, useSlots, ref, watch } from "vue";
import { choiceGroupKey } from "./group";

// class and style go on the label; every other attribute (name, disabled, required, id, aria-*) goes on the real input.
defineOptions({ name: "SgChoice", inheritAttrs: false });

const props = withDefaults(
  defineProps<{
    type?: "check" | "radio" | "switch";
    /** One line under the label. */
    hint?: string;
    /** Value of a radio, or the member a checkbox adds to an array model. */
    value?: string | number;
    invalid?: boolean;
    /** Forces the focus or hover look, for documentation. */
    state?: "hover" | "focus";
  }>(),
  { type: "check", invalid: false },
);

/**
 * Checkbox and switch: boolean, or an array when `value` is set.
 * Radio: the selected value (shared through SgChoiceGroup when inside one).
 */
const model = defineModel<unknown>();
/** Checkbox only; cleared on the first change, as the vanilla script does. */
const indeterminate = defineModel<boolean>("indeterminate", { default: false });

const attrs = useAttrs();
const slots = useSlots();
const group = inject(choiceGroupKey, null);
const input = ref<HTMLInputElement | null>(null);

const rest = computed(() => {
  const { class: _c, style: _s, ...others } = attrs;
  return props.value !== undefined ? { ...others, value: props.value } : others;
});
const name = computed(() => (attrs.name as string | undefined) ?? (props.type === "radio" ? group?.name.value : undefined));
const source = computed(() => (props.type === "radio" && group ? group.model.value : model.value));

const checked = computed(() => {
  const v = source.value;
  if (props.type === "radio") return v !== undefined && v === props.value;
  if (Array.isArray(v)) return v.includes(props.value);
  return !!v;
});

function onChange(e: Event) {
  const el = e.target as HTMLInputElement;
  if (indeterminate.value) indeterminate.value = false;
  if (props.type === "radio") {
    if (!el.checked) return;
    if (group) group.model.value = props.value;
    else model.value = props.value;
    return;
  }
  const v = model.value;
  if (Array.isArray(v)) model.value = el.checked ? [...v, props.value] : v.filter((x) => x !== props.value);
  else model.value = el.checked;
}

function applyIndeterminate() {
  if (input.value) input.value.indeterminate = props.type === "check" && indeterminate.value;
}
onMounted(applyIndeterminate);
watch(indeterminate, applyIndeterminate, { flush: "post" });
</script>

<template>
  <label
    :class="['sg-choice', `sg-choice--${type}`, $attrs.class]"
    :style="$attrs.style as string"
    :data-invalid="invalid ? 'true' : undefined"
    :data-state="state"
  >
    <input
      v-bind="rest"
      ref="input"
      :type="type === 'radio' ? 'radio' : 'checkbox'"
      class="sg-choice__input"
      :role="type === 'switch' ? 'switch' : undefined"
      :name="name"
      :checked="checked"
      :aria-invalid="invalid ? 'true' : undefined"
      @change="onChange"
    />
    <span class="sg-choice__box"></span>
    <span class="sg-choice__label">
      <slot />
      <span v-if="hint || slots.hint" class="sg-choice__hint"><slot name="hint">{{ hint }}</slot></span>
    </span>
  </label>
</template>
