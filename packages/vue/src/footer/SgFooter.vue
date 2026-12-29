<script setup lang="ts">
import SgLogo from "./SgLogo.vue";
import type { SgFooterGroup } from "./types";

defineOptions({ name: "SgFooter" });

withDefaults(
  defineProps<{
    /** Logo and legal row only, for sites that already have a side nav. */
    slim?: boolean;
    /** Where the logo links to. */
    href?: string;
    /** Link groups. Use the `groups` slot for custom markup. */
    groups?: SgFooterGroup[];
    /** Legal line. Use the `legal` slot for custom content. */
    legal?: string;
    version?: string;
  }>(),
  { slim: false, href: "/", groups: () => [] },
);
</script>

<template>
  <footer :class="['sg-footer', { 'sg-footer--slim': slim }]">
    <a v-if="slim" class="sg-footer__logo" :href="href"><SgLogo /><span><slot name="name">Singularity</slot></span></a>
    <div v-else class="sg-footer__grid">
      <div class="sg-footer__brand">
        <a class="sg-footer__logo" :href="href"><SgLogo /><span><slot name="name">Singularity</slot></span></a>
        <p v-if="$slots.description"><slot name="description" /></p>
      </div>
      <slot name="groups">
        <div v-for="g in groups" :key="g.heading">
          <h3 class="sg-footer__heading">{{ g.heading }}</h3>
          <ul class="sg-footer__list">
            <li v-for="l in g.links" :key="l.href + l.label"><a class="sg-footer__link" :href="l.href">{{ l.label }}</a></li>
          </ul>
        </div>
      </slot>
    </div>
    <div v-if="$slots.legal || legal || version" class="sg-footer__legal">
      <slot name="legal">
        <span v-if="legal">{{ legal }}</span>
        <span v-if="version">{{ version }}</span>
      </slot>
    </div>
  </footer>
</template>
