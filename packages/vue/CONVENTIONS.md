# Conventions for porting a component to Vue

Reference implementations: `src/button/SgButton.vue`, `src/tag/SgTag.vue`, tests `test/button.test.ts`, `test/tag.test.ts`.

## Contract
- The vanilla markup, classes, aria attributes and keyboard behaviour in `components/<name>/` (css, js, spec.json) and the docs examples in `spec.json` are the contract. The CSS is not touched and not copied: Vue renders the same DOM and the shared CSS styles it.
- Never import or depend on the vanilla `singularity.js` at runtime (tests load it only to compare).

## Files
- `src/<name>/Sg<Pascal>.vue` (one per exported component; sub-parts like `SgTab`, `SgTabs` may be separate files), `src/<name>/index.ts` (named exports only), `test/<name>.test.ts`.
- Edit only your own folder and test file. Do not edit `src/index.ts` (generated), `test/helpers.ts`, `package.json`, configs. If you need a shared change, say so in your report.

## Component rules
- `<script setup lang="ts">`, `defineOptions({ name })`, typed props with `withDefaults`, JSDoc on non-obvious props.
- Prop names and values mirror `spec.json` (`variants`, `sizes`, states): the same names will be used by Figma variants later. No invented variants.
- Controlled state with `defineModel` (works controlled and uncontrolled). Emits are typed.
- Root element receives `$attrs` (class, aria-*, data-*, listeners) unless a different element should; say which in a comment only if non-obvious.
- Ids: `useId()` from vue. Labels, aria-controls and aria-describedby must resolve.
- SSR safe: no `document`/`window` in setup; use onMounted/onBeforeUnmount and always remove listeners.
- Keyboard map, focus management and aria states must match the vanilla JS exactly (read `components/<name>/<name>.js`) and the "Keyboard" list in `skills/singularity/reference/catalog.md`.
- Slots for content; no raw HTML props. Icons: `SgIcon` from `../shared/SgIcon`.
- No comments unless the why is non-obvious. Vanilla TypeScript types, no `any` unless unavoidable.

## Tests (vitest + jsdom, ~30 s startup; run only your file: `npx vitest run test/<name>.test.ts`)
1. Parity: for every example in `spec.json`, render the equivalent Vue usage and compare with `parity(vanillaHtml, mountVue(...))`. Document each allowed difference in a comment next to the test (the helper already ignores generated ids, `--sg-*` inline vars, `data-sg-ready`, and `type="button"`).
2. Behaviour: each line of the keyboard list, aria state changes, v-model round trip, events, focus return.
3. State what jsdom cannot verify (layout, :focus-visible, positioning) in your report.
`npx vue-tsc --noEmit` must be clean.

## Report back
Files created, parity differences you allowed and why, anything in the vanilla behaviour that looked like a bug or that you deliberately changed, what jsdom could not verify.
