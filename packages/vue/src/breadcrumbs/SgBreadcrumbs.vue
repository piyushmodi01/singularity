<script setup lang="ts">
import { computed, nextTick, ref, watch } from "vue";

defineOptions({ name: "SgBreadcrumbs", inheritAttrs: false });

export interface BreadcrumbItem {
  label: string;
  href?: string;
}

const props = defineProps<{
  /** Ancestors first. The last item is the current page: plain text with aria-current, never a link. */
  items: BreadcrumbItem[];
}>();

defineSlots<{
  /** Replaces the link (or the current page text) of one item, e.g. to render a router link. */
  item?(props: { item: BreadcrumbItem; index: number; current: boolean }): unknown;
}>();

const root = ref<HTMLElement>();
const collapsed = ref(true);

const count = computed(() => props.items.length);
const collapsible = computed(() => count.value >= 5);
const isHidden = (i: number) => collapsible.value && i >= 1 && i <= count.value - 3;

watch(count, () => (collapsed.value = true));

async function expand() {
  collapsed.value = false;
  await nextTick();
  root.value?.querySelector<HTMLElement>('[data-collapsible="true"] a')?.focus();
}
</script>

<template>
  <nav
    ref="root"
    aria-label="Breadcrumb"
    v-bind="$attrs"
    class="sg-crumbs"
    :data-collapsed="collapsible ? String(collapsed) : undefined"
  >
    <ol class="sg-crumbs__list">
      <template v-for="(item, i) in items" :key="i">
        <li
          class="sg-crumbs__item"
          :data-collapsible="isHidden(i) ? 'true' : undefined"
          :aria-current="i === count - 1 ? 'page' : undefined"
        >
          <slot name="item" :item="item" :index="i" :current="i === count - 1">
            <template v-if="i === count - 1">{{ item.label }}</template>
            <a v-else class="sg-crumbs__link" :href="item.href">{{ item.label }}</a>
          </slot>
        </li>
        <li v-if="i === 0 && collapsible" class="sg-crumbs__item sg-crumbs__ellipsis">
          <button type="button" class="sg-crumbs__more" :aria-label="`Show ${count - 3} hidden levels`" @click="expand">…</button>
        </li>
      </template>
    </ol>
  </nav>
</template>
