<script setup lang="ts">
defineOptions({ name: "SgTooltip" });
</script>

<template>
  <span class="sg-tooltip sg-tooltip--static" data-open="true" style="opacity: 1; transform: none"><slot /></span>
</template>
