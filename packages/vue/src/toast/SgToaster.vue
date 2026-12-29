<script setup lang="ts">
import SgToast from "./SgToast.vue";
import { holdToast, removeToast, toastRecords, useToast, type ToastRecord } from "./useToast";

defineOptions({ name: "SgToaster" });

const { dismiss } = useToast();

function onAction(t: ToastRecord) {
  t.action?.onClick?.();
  dismiss(t.id);
}

function onFocusOut(id: number, e: FocusEvent) {
  const next = e.relatedTarget;
  if (next instanceof Node && (e.currentTarget as HTMLElement).contains(next)) return;
  holdToast(id, "focus", false);
}
</script>

<template>
  <Teleport to="body">
    <div class="sg-toasts" role="region" aria-label="Notifications" aria-live="polite">
      <SgToast
        v-for="t in toastRecords"
        :key="t.id"
        :kind="t.kind"
        :title="t.title"
        :message="t.message"
        :action="t.action"
        :data-leaving="t.leaving ? 'true' : undefined"
        @mouseenter="holdToast(t.id, 'hover', true)"
        @mouseleave="holdToast(t.id, 'hover', false)"
        @focusin="holdToast(t.id, 'focus', true)"
        @focusout="onFocusOut(t.id, $event)"
        @animationend="t.leaving && removeToast(t.id)"
        @action="onAction(t)"
        @dismiss="dismiss(t.id)"
      />
    </div>
  </Teleport>
</template>
