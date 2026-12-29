<script setup lang="ts">
import { computed, nextTick, ref } from "vue";
import { SgIcon } from "../shared/SgIcon";

defineOptions({ name: "SgPagination", inheritAttrs: false });

const props = withDefaults(
  defineProps<{
    /** Number of pages. */
    total: number;
    size?: "sm" | "md";
  }>(),
  { size: "md" },
);

/** Current page, one based. */
const page = defineModel<number>("page", { default: 1 });

const root = ref<HTMLElement>();

const pages = computed(() => Math.max(1, Math.floor(props.total) || 1));
const current = computed(() => Math.min(Math.max(1, Math.floor(page.value) || 1), pages.value));

const entries = computed(() => {
  const cur = current.value;
  const last = pages.value;
  const set = new Set<number>();
  for (const p of [1, last, cur - 1, cur, cur + 1]) if (p >= 1 && p <= last) set.add(p);
  const keys = [...set].sort((a, b) => a - b);
  const out: Array<number | "gap"> = [];
  keys.forEach((p, i) => {
    if (i && p - keys[i - 1] > 1) out.push(p - keys[i - 1] === 2 ? p - 1 : "gap");
    out.push(p);
  });
  return out;
});

async function go(n: number) {
  page.value = n;
  await nextTick();
  const target = root.value?.querySelector<HTMLElement>(`[data-go="${n}"]:not([disabled])`) ?? root.value?.querySelector<HTMLElement>("[aria-current]");
  target?.focus();
}
</script>

<template>
  <nav ref="root" aria-label="Pagination" v-bind="$attrs" :class="['sg-pager', { 'sg-pager--sm': size === 'sm' }]">
    <button
      type="button"
      class="sg-pager__item sg-pager__nav"
      :data-go="current - 1"
      aria-label="Previous page"
      :disabled="current <= 1"
      @click="go(current - 1)"
    >
      <SgIcon name="prev" />
    </button>
    <template v-for="(e, i) in entries" :key="e === 'gap' ? `gap-${i}` : e">
      <span v-if="e === 'gap'" class="sg-pager__item sg-pager__gap" aria-hidden="true">…</span>
      <button
        v-else
        type="button"
        class="sg-pager__item sg-pager__page"
        :data-go="e"
        :aria-label="`Page ${e}`"
        :aria-current="e === current ? 'page' : undefined"
        @click="go(e)"
      >
        {{ e }}
      </button>
    </template>
    <span class="sg-pager__status">{{ current }} of {{ pages }}</span>
    <button
      type="button"
      class="sg-pager__item sg-pager__nav"
      :data-go="current + 1"
      aria-label="Next page"
      :disabled="current >= pages"
      @click="go(current + 1)"
    >
      <SgIcon name="next" />
    </button>
  </nav>
</template>
