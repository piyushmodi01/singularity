<script setup lang="ts">
defineOptions({ name: "SgSidenavLink", inheritAttrs: false });

defineProps<{
  href?: string;
  /** Marks the open page with aria-current="page". */
  current?: boolean;
  /** Placeholder entry: plain text, not a tab stop. */
  disabled?: boolean;
}>();
</script>

<template>
  <li>
    <span v-if="disabled" v-bind="$attrs" class="sg-sidenav__link" aria-disabled="true"><slot /></span>
    <a v-else v-bind="$attrs" class="sg-sidenav__link" :href="href" :aria-current="current ? 'page' : undefined"><slot /></a>
  </li>
</template>
