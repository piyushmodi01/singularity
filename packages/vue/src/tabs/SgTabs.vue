<script setup lang="ts">
import { computed, onMounted, ref, useId, watch } from "vue";
import { usePillGroup } from "../shared/usePillGroup";
import type { SgTabItem } from "./types";

defineOptions({ name: "SgTabs" });

const props = defineProps<{
  /** One tab per panel, in the same order. Panel content goes in the slot named by `key` (or the index). */
  tabs: SgTabItem[];
  /** Accessible name of the tab list. */
  label?: string;
}>();

/** Index of the selected tab. Falls back to the first enabled tab. */
const model = defineModel<number>();
const emit = defineEmits<{ change: [detail: { index: number; id: string }] }>();

const base = useId();
const list = ref<HTMLElement | null>(null);
const tabId = (tab: SgTabItem, i: number) => tab.id ?? `${base}-tab-${i}`;
const panelId = (tab: SgTabItem, i: number) => `${tabId(tab, i)}-panel`;
const slotName = (tab: SgTabItem, i: number) => tab.key ?? String(i);
const current = computed(() => {
  if (model.value !== undefined) return model.value;
  const first = props.tabs.findIndex((t) => !t.disabled);
  return first < 0 ? 0 : first;
});

function select(index: number) {
  const tab = props.tabs[index];
  if (!tab) return;
  model.value = index;
  emit("change", { index, id: tabId(tab, index) });
}

function reveal() {
  const l = list.value;
  const tab = l?.querySelectorAll<HTMLElement>(".sg-tabs__tab")[current.value];
  if (l && tab && l.scrollWidth > l.clientWidth) l.scrollLeft = tab.offsetLeft - (l.clientWidth - tab.offsetWidth) / 2;
}

usePillGroup(list, {
  itemSelector: ".sg-tabs__tab",
  selectedAttr: "aria-selected",
  onSelect: (_el, index) => select(index),
  source: current,
});
onMounted(reveal);
watch(current, reveal, { flush: "post" });
</script>

<template>
  <div class="sg-tabs">
    <div ref="list" class="sg-tabs__list" role="tablist" :aria-label="label">
      <button
        v-for="(tab, i) in tabs"
        :id="tabId(tab, i)"
        :key="tabId(tab, i)"
        type="button"
        class="sg-tabs__tab"
        role="tab"
        :aria-controls="panelId(tab, i)"
        :aria-selected="i === current ? 'true' : 'false'"
        :tabindex="i === current ? 0 : -1"
        :disabled="tab.disabled"
      >
        {{ tab.label }}
      </button>
    </div>
    <div
      v-for="(tab, i) in tabs"
      :id="panelId(tab, i)"
      :key="panelId(tab, i)"
      class="sg-tabs__panel"
      role="tabpanel"
      :aria-labelledby="tabId(tab, i)"
      tabindex="0"
      :hidden="i !== current"
    >
      <slot :name="slotName(tab, i)" />
    </div>
  </div>
</template>
