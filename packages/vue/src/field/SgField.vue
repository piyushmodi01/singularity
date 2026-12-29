<script setup lang="ts">
import { computed, ref, useAttrs, useId, useSlots } from "vue";
import { SgIcon } from "../shared/SgIcon";

// class and style go on the field wrapper; every other attribute (id, name, disabled, readonly, autocomplete...) goes on the control.
defineOptions({ name: "SgField", inheritAttrs: false });

const props = withDefaults(
  defineProps<{
    /** Always visible, never replaced by a placeholder. */
    label: string;
    /** "search" adds the magnifier and the clear button; "textarea" and "select" switch the control. Anything else is a native input type. */
    type?: string;
    helper?: string;
    /** Says what is wrong and how to fix it. Marks the field invalid. */
    error?: string;
    /** Adds the counter. */
    maxlength?: number | string;
    /** Forces the hover or focus look, for documentation. */
    state?: "hover" | "focus";
    clearLabel?: string;
  }>(),
  { type: "text", clearLabel: "Clear search" },
);

const model = defineModel<string>();
const emit = defineEmits<{ clear: [] }>();

const attrs = useAttrs();
const slots = useSlots();
const generated = useId();
const control = ref<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement | null>(null);

const id = computed(() => (attrs.id as string | undefined) ?? generated);
const errorId = computed(() => `${id.value}-error`);
const isSearch = computed(() => props.type === "search");
const isTextarea = computed(() => props.type === "textarea");
const isSelect = computed(() => props.type === "select");
const hasCount = computed(() => props.maxlength !== undefined && props.maxlength !== "" && !isSelect.value);
const count = computed(() => `${(model.value ?? "").length} / ${props.maxlength}`);
const hasFoot = computed(() => !!(props.helper || props.error || hasCount.value || slots.helper));

const rest = computed(() => {
  const { class: _c, style: _s, id: _i, ...others } = attrs;
  const extra: Record<string, unknown> = {};
  if (!isSelect.value) extra.placeholder = " ";
  if (hasCount.value) extra.maxlength = props.maxlength;
  if (props.error) {
    extra["aria-invalid"] = "true";
    extra["aria-describedby"] = errorId.value;
  }
  return { ...extra, ...others };
});

const classes = computed(() => [
  "sg-field",
  { "sg-field--search": isSearch.value, "sg-field--textarea": isTextarea.value, "sg-field--select": isSelect.value },
  attrs.class,
]);

function onInput(e: Event) {
  model.value = (e.target as HTMLInputElement).value;
}
function onChange(e: Event) {
  model.value = (e.target as HTMLSelectElement).value;
}
function clear() {
  model.value = "";
  emit("clear");
  control.value?.focus();
}
function onKeydown(e: KeyboardEvent) {
  if (e.key === "Escape" && isSearch.value && model.value) {
    e.preventDefault();
    clear();
  }
}
</script>

<template>
  <div :class="classes" :style="attrs.style as string" :data-invalid="error ? 'true' : undefined">
    <div class="sg-field__control" :data-state="state">
      <span v-if="isSearch" class="sg-field__affix"><SgIcon name="search" /></span>
      <textarea
        v-if="isTextarea"
        v-bind="rest"
        :id="id"
        ref="control"
        class="sg-field__input"
        :value="model ?? ''"
        @input="onInput"
      ></textarea>
      <select
        v-else-if="isSelect"
        v-bind="rest"
        :id="id"
        ref="control"
        class="sg-field__input"
        :value="model"
        @change="onChange"
      >
        <slot />
      </select>
      <input
        v-else
        v-bind="rest"
        :id="id"
        ref="control"
        class="sg-field__input"
        :type="type === 'text' ? undefined : type"
        :value="model ?? ''"
        @input="onInput"
        @keydown="onKeydown"
      />
      <label class="sg-field__label" :for="id">{{ label }}</label>
      <button v-if="isSearch" type="button" class="sg-field__clear" :aria-label="clearLabel" @click="clear">
        <SgIcon name="close" />
      </button>
    </div>
    <div v-if="hasFoot" class="sg-field__foot">
      <p v-if="helper || slots.helper" class="sg-field__help"><slot name="helper">{{ helper }}</slot></p>
      <p v-if="error" :id="errorId" class="sg-field__error">{{ error }}</p>
      <span v-if="hasCount" class="sg-field__count">{{ count }}</span>
    </div>
  </div>
</template>
