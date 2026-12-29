<script setup lang="ts">
defineOptions({ name: "SgSidenavGroup" });

defineProps<{ title: string }>();

/** Open the group that holds the current page. */
const open = defineModel<boolean>("open", { default: false });

function onToggle(e: Event) {
  open.value = (e.target as HTMLDetailsElement).open;
}
</script>

<template>
  <details class="sg-sidenav__group" :open="open" @toggle="onToggle">
    <summary class="sg-sidenav__summary">{{ title }}</summary>
    <ul class="sg-sidenav__list"><slot /></ul>
  </details>
</template>
