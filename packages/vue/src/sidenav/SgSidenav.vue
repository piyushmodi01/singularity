<script setup lang="ts">
import { onMounted, ref, useId } from "vue";
import SgLogo from "../footer/SgLogo.vue";

defineOptions({ name: "SgSidenav" });

withDefaults(
  defineProps<{
    brandHref?: string;
    /** Name of the open page, shown on the mobile Browse button. */
    currentLabel?: string;
    toggleLabel?: string;
  }>(),
  { brandHref: "/", toggleLabel: "Browse" },
);

/** Mobile tree state. */
const open = defineModel<boolean>("open", { default: false });

const root = ref<HTMLElement | null>(null);
const treeId = useId();

onMounted(() => {
  const n = root.value;
  const cur = n?.querySelector<HTMLElement>('[aria-current="page"]');
  if (n && cur && n.scrollHeight > n.clientHeight) n.scrollTop = Math.max(0, cur.offsetTop - n.clientHeight / 2 + cur.offsetHeight / 2);
});
</script>

<template>
  <nav ref="root" class="sg-sidenav" :data-open="open ? 'true' : undefined">
    <a class="sg-sidenav__brand" :href="brandHref"><SgLogo /><span><slot name="brand">Singularity</slot></span></a>
    <button type="button" class="sg-sidenav__toggle" :aria-expanded="open ? 'true' : 'false'" :aria-controls="treeId" @click="open = !open">
      {{ toggleLabel }}
      <span v-if="currentLabel" class="sg-sidenav__current">{{ currentLabel }}</span>
    </button>
    <div :id="treeId" class="sg-sidenav__tree"><slot /></div>
  </nav>
</template>
