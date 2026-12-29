<script setup lang="ts">
import { computed, ref, useId, watchEffect } from "vue";
import { SgIcon } from "../shared/SgIcon";

defineOptions({ name: "SgTokenfield" });

const props = withDefaults(
  defineProps<{
    label: string;
    /** Helper text under the field. */
    help?: string;
    /** Maximum number of tokens; 0 means no limit. The input hides at the limit. */
    max?: number;
    /** Tag colour for tokens. */
    color?: "neutral" | "ember" | "blue" | "violet" | "cyan" | "fuchsia" | "slate";
    id?: string;
  }>(),
  { max: 0 },
);

const model = defineModel<string[]>({ default: () => [] });

const uid = useId();
const inputId = computed(() => props.id ?? `sg-tf-${uid}`);
const text = ref("");
const live = ref("");
const invalid = ref(false);
const input = ref<HTMLInputElement>();

const filled = computed(() => model.value.length > 0 || text.value !== "");
const maxReached = computed(() => props.max > 0 && model.value.length >= props.max);
const tagClass = computed(() => ["sg-tag", props.color && props.color !== "neutral" ? `sg-tag--${props.color}` : ""]);

// Set as a property, not a bound value, so the DOM carries no value attribute (matches the vanilla markup).
watchEffect(
  () => {
    const el = input.value;
    if (el && el.value !== text.value) el.value = text.value;
  },
  { flush: "post" },
);

const say = (t: string) => (live.value = t);

function tryAdd(raw: string, items: string[]): boolean {
  const v = raw.trim().replace(/,$/, "").trim();
  if (!v) return false;
  if (items.some((x) => x.toLowerCase() === v.toLowerCase())) {
    say(`${v} is already added`);
    invalid.value = true;
    return false;
  }
  if (props.max && items.length >= props.max) {
    say(`Limit of ${props.max} reached`);
    return false;
  }
  invalid.value = false;
  items.push(v);
  say(`${v} added`);
  return true;
}

function add(raw: string): boolean {
  const items = [...model.value];
  if (!tryAdd(raw, items)) return false;
  model.value = items;
  return true;
}

function removeAt(i: number) {
  const v = model.value[i];
  model.value = model.value.filter((_, n) => n !== i);
  say(`${v} removed`);
  input.value?.focus();
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === "Enter" || e.key === ",") {
    e.preventDefault();
    if (add(text.value)) text.value = "";
  } else if (e.key === "Backspace" && !text.value && model.value.length) removeAt(model.value.length - 1);
}

function onPaste(e: ClipboardEvent) {
  const pasted = e.clipboardData?.getData("text") ?? "";
  if (!/[,\n]/.test(pasted)) return;
  e.preventDefault();
  const items = [...model.value];
  let changed = false;
  for (const part of pasted.split(/[,\n]/)) changed = tryAdd(part, items) || changed;
  if (changed) model.value = items;
}

function onInput(e: Event) {
  text.value = (e.target as HTMLInputElement).value;
  invalid.value = false;
}

function onBlur() {
  if (text.value && add(text.value)) text.value = "";
}

function onClick(e: MouseEvent) {
  if (!(e.target as Element).closest(".sg-tag__remove")) input.value?.focus();
}
</script>

<template>
  <div
    class="sg-field sg-tokenfield"
    data-sg-tokenfield
    :data-max="max || undefined"
    :data-color="color"
    :data-filled="filled ? 'true' : 'false'"
    :data-max-reached="maxReached ? 'true' : 'false'"
    :data-invalid="invalid ? 'true' : undefined"
    @click="onClick"
  >
    <div class="sg-field__control">
      <ul class="sg-tokenfield__list" role="list">
        <li v-for="(v, i) in model" :key="v.toLowerCase()">
          <span :class="tagClass" :data-value="v">
            {{ v }}
            <button type="button" class="sg-tag__remove" :aria-label="`Remove ${v}`" @click="removeAt(i)">
              <SgIcon name="close" />
            </button>
          </span>
        </li>
      </ul>
      <input
        :id="inputId"
        ref="input"
        class="sg-tokenfield__input"
        autocomplete="off"
        @keydown="onKeydown"
        @input="onInput"
        @blur="onBlur"
        @paste="onPaste"
      />
      <label class="sg-field__label" :for="inputId">{{ label }}</label>
    </div>
    <div v-if="help" class="sg-field__foot">
      <p class="sg-field__help">{{ help }}</p>
    </div>
    <span class="sg-sr-only" data-sg-live aria-live="polite">{{ live }}</span>
  </div>
</template>
