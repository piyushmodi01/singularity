<script setup lang="ts">
defineOptions({ name: "SgSidenavTop" });

defineProps<{ href: string; current?: boolean }>();
</script>

<template>
  <a class="sg-sidenav__top" :href="href" :aria-current="current ? 'page' : undefined"><slot /></a>
</template>
