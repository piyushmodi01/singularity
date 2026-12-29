# @singularity-ds/vue

Singularity design system components for Vue 3. Typed props, `v-model`, slots, and the keyboard and focus behaviour built in. Styled by `@singularity-ds/css` and `@singularity-ds/tokens`, so the markup is the same as the plain HTML version.

Status: 0.1, draft. 18 components. Personal project, MIT licence.

## Install

```sh
npm install @singularity-ds/vue
```

or let the CLI install the packages and the AI skill together:

```sh
npx @singularity-ds/cli init
```

## Use

```ts
// main.ts
import "@singularity-ds/vue/styles.css";
```

```html
<html lang="en" data-theme="accretion" data-mode="dark">
```

Themes: `accretion`, `blue`, `aurora`. Modes: `dark`, `light`.

```vue
<script setup lang="ts">
import { ref } from "vue";
import { SgButton, SgField, SgSelect, SgModal, SgToaster, useToast } from "@singularity-ds/vue";

const name = ref("");
const team = ref("design");
const open = ref(false);
const toast = useToast();
</script>

<template>
  <SgField label="Team name" helper="Shown to everyone in the team." v-model="name" />
  <SgSelect label="Team lead" :options="[{ value: 'ada', label: 'Ada' }, { value: 'bo', label: 'Bo' }]" v-model="team" />
  <SgButton variant="primary" @click="toast.show({ kind: 'success', title: 'Saved' })">Save changes</SgButton>
  <SgButton variant="danger" @click="open = true">Delete team</SgButton>
  <SgModal v-model="open" variant="confirm" title="Delete this team?" description="This cannot be undone.">
    <template #footer="{ close }">
      <SgButton @click="close">Keep team</SgButton>
      <SgButton variant="danger" @click="close">Delete team</SgButton>
    </template>
  </SgModal>
  <SgToaster />
</template>
```

## Components

Atoms: `SgButton`, `SgChoice` (+ `SgChoiceGroup`), `SgField`, `SgTag`, `vSgTooltip` (directive) and `SgTooltip` (static specimen).
Molecules: `SgBreadcrumbs`, `SgCard`, `SgDatepicker`, `SgPagination`, `SgSegmented`, `SgSelect`, `SgTabs`, `SgToaster` + `useToast`, `SgTokenfield`.
Organisms: `SgFooter`, `SgModal`, `SgNav` (+ `SgSubnav`), `SgSidenav` (+ group, link, label, top).

Props mirror the design spec: the same names and values as the variants, sizes and states in the documentation. The full typed list per component is in the catalogue the skill reads (`reference/catalog-vue.md`) and in the shipped `.d.ts` files.

## Conventions

- Every control that holds a value uses `v-model`. Selects and token fields use arrays when they are multiple.
- `id` on a field-like component is the id of its input.
- Attributes you pass (`class`, `aria-*`, `data-*`, listeners) reach the root element, or the real input for `SgChoice` and `SgField`.
- SSR safe: nothing touches `document` during setup. The datepicker reads the page language after mount.
- Tooltips: use `v-sg-tooltip` or the vanilla attribute, not both on one page.
- Do not load the vanilla `singularity.js` next to these components.

## Not in this version

No table, tree, chart, file upload or stepper. If a screen needs one, it needs designing into the system first.

## Tests

`npm test` runs 260 tests. Each component renders the markup from the catalogue and compares it with the plain HTML version run through its own script, then exercises the keyboard map, aria states and `v-model`. jsdom has no layout, so focus rings, positioning and the sliding thumb were checked separately in a real browser (26 checks, see the repository notes).
