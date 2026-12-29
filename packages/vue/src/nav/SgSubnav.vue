<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from "vue";
import type { SgSubnavItem } from "./types";

defineOptions({ name: "SgSubnav" });

const props = withDefaults(
  defineProps<{
    items: SgSubnavItem[];
    /** Marks the link whose section is in view while scrolling. */
    spy?: boolean;
    label?: string;
  }>(),
  { spy: true, label: "On this page" },
);

/** href of the current link; defaults to the first. */
const current = defineModel<string>("current");

const root = ref<HTMLElement | null>(null);

function sectionOf(href: string) {
  return document.getElementById(href.split("/").pop()!.replace(/^#/, ""));
}
function mark(i: number) {
  const item = props.items[i];
  if (!item) return;
  current.value = item.href;
  const s = root.value;
  const a = s?.querySelectorAll<HTMLElement>(".sg-subnav__link")[i];
  if (s && a && s.scrollWidth > s.clientWidth) s.scrollLeft = a.offsetLeft - (s.clientWidth - a.offsetWidth) / 2;
}
function onScroll() {
  const y = (root.value?.offsetHeight || 0) + 24;
  let cur = 0;
  props.items.forEach((it, i) => {
    const sec = sectionOf(it.href);
    if (sec && sec.getBoundingClientRect().top <= y + 8) cur = i;
  });
  mark(cur);
}
function isCurrent(href: string, i: number) {
  return current.value === undefined ? i === 0 : current.value === href;
}

onMounted(() => {
  if (!props.spy) return;
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
});
onBeforeUnmount(() => window.removeEventListener("scroll", onScroll));
</script>

<template>
  <nav ref="root" class="sg-subnav" :aria-label="label" :data-sg-spy="spy ? '' : undefined">
    <a
      v-for="(it, i) in items"
      :key="it.href"
      class="sg-subnav__link"
      :href="it.href"
      :aria-current="isCurrent(it.href, i) ? 'true' : undefined"
      @click="mark(i)"
    >{{ it.label }}</a>
  </nav>
</template>
