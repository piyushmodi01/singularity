<script setup lang="ts">
import { SgIcon } from "../shared/SgIcon";
import type { ToastKind } from "./useToast";

defineOptions({ name: "SgToast" });

withDefaults(
  defineProps<{
    kind?: ToastKind;
    title: string;
    message?: string;
    action?: { label: string };
  }>(),
  { kind: "info" },
);

const emit = defineEmits<{ dismiss: []; action: [] }>();
</script>

<template>
  <div :class="['sg-toast', `sg-toast--${kind}`]" :role="kind === 'danger' ? 'alert' : 'status'">
    <span class="sg-toast__icon"><SgIcon :name="kind" /></span>
    <div class="sg-toast__body">
      <p class="sg-toast__title">{{ title }}</p>
      <p v-if="message" class="sg-toast__message">{{ message }}</p>
    </div>
    <button v-if="action" type="button" class="sg-toast__action" @click="emit('action')">{{ action.label }}</button>
    <button type="button" class="sg-toast__close" aria-label="Dismiss" @click="emit('dismiss')">
      <SgIcon name="close" />
    </button>
  </div>
</template>
