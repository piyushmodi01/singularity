---
name: singularity
description: Build or review a UI with the Singularity design system (Vue 3 components or plain HTML/CSS). Use when asked to build a screen, page, flow or prototype for a product, or to check one for responsive and touch behaviour. Uses only existing Singularity components, tokens and standards; pushes back when something the request needs does not exist yet.
---

# Singularity: build and review

Singularity ships as npm packages: `@singularity-ds/vue` (Vue 3 components), `@singularity-ds/css` (plain CSS and vanilla JS) and `@singularity-ds/tokens`. This skill makes you build with it faithfully, tell the requester what it does not have, and check the result.

## Before anything: is it installed?
1. Read `package.json`. If `@singularity-ds/vue` (or `@singularity-ds/css`) is missing, run `npx @singularity-ds/cli init` (it detects Vue and installs the right packages). Tell the requester you did.
2. Pick the catalogue by framework, and read it fully before you write code:
   - Vue project: `reference/catalog-vue.md` (imports, typed props, v-model, slots, keyboard).
   - Anything else: `reference/catalog.md` (classes and markup).
3. Always read `reference/tokens.md` (the only values you may use) and `reference/standards.md` (forms, navigation, overlays, feedback, responsive).

## Mode 1: build

1. **Restate the request as a list of UI parts** (a settings form, a table of results, a confirm dialog...). One line each.
2. **Triage every part** against the catalogue. Be strict. Put each in one bucket:
   - **Exists**: a component covers it as is. Use it.
   - **Compose**: several components together cover it. Use them, and name which.
   - **Gap**: nothing covers it (a table, a chart, progress, a combobox, a stepper, a link style, file upload, a tree, a carousel, a date range, a time picker, drag and drop, a pricing or featured card). **Do not invent it.** **Do not invent it.**
3. **If there is any gap, tell the requester in one sentence before you build.** Say what is missing and which parts of the request depend on it. Then act by mode:
   - **Downloader mode** (a downloaded starter: `AGENTS.md` is in the folder, or there is no design-system owner to ask): build the gap simply from semantic tokens with your own class names (not `sg-`), put `<!-- singularity-gap: name -->` on the line before it, and list it under Gaps in your report. Do not stop and do not ask the requester to contact anyone.
   - **Owner mode** (you work inside the Singularity repository, with a design-system owner): the right move is for the owner to design and build the component first, with its states, keyboard rules and spec. Build the rest. Build a **one-off for the gap only if the requester explicitly asks for it anyway**. A one-off must use tokens only, carry `data-sg-oneoff="<what it is>"` on its root and a comment listing what a real component would still need, and be listed in your final message under "One-offs, need owner review". Never present a one-off as part of the system.
4. **Build.**
   - Vue: import from `@singularity-ds/vue`, once in the entry file import `@singularity-ds/vue/styles.css`, and set `data-theme="accretion"` and `data-mode="dark"` on `<html>`. Use the props, `v-model` and slots exactly as the catalogue lists them. Do not re-implement keyboard or focus behaviour; do not load the vanilla `singularity.js`. Mount `<SgToaster />` once if you use toasts.
   - Plain HTML: start from `reference/page-skeleton.html`; load `tokens.css`, `singularity.css` and `singularity.js` from `node_modules/@singularity-ds/...`.
   - Colour, space, radius, shadow and motion come only from `var(--token)`. No hex, rgb, or px apart from 0, 1 and 2. Widths use rem.
   - Put components on the page background (`--bg-page`). A card (`--bg-card`) sits on the page and never inside another card.
   - Follow the standards: label every field and never use a real placeholder; validate on blur; one primary button per view; one h1; modals for decisions only; toast for confirmations.
   - Every state must be reachable: loading, empty, error, disabled with a reason nearby.
5. **Check** before you hand over:
   - `npx singularity check src` (raw colours, raw px, unknown `sg-` classes, unknown tokens). Fix every finding.
   - Vue: run the project's type check (`vue-tsc --noEmit`); props are typed, so a wrong prop or value fails here.
   - Open the page in a browser and walk the keyboard path of each interactive part if you can; if you cannot, say so.
6. **Report** in this shape and nothing longer:
   - Built: what, using which components.
   - Gaps: what is missing and what you built instead (owner mode: the recommendation), or "none".
   - One-offs, need owner review (owner mode only): list, or "none".
   - Checked: what ran, what did not.

## Mode 2: responsive and interaction review

Use when asked to check a page, or after building. Goal: recommendations by device size and by how people interact (mouse, touch, keyboard).

1. Render the page at 375 (phone), 768 (tablet) and 1280 (laptop) wide. Look at each.
2. Run `npx singularity check <paths>`. Resize the page yourself at the three widths if a browser is available.
3. Walk this list and report only real findings:
   - **Phone (375):** modal becomes a bottom sheet; nav is a menu; pagination collapses; toasts span the width; no horizontal scroll; text is not clipped; dialogs stack their buttons, primary on top.
   - **Touch:** nothing requires hover. Primary actions are md (40) or lg (48), not sm (32). 8 between targets. Tooltips are not the only place for information. Prefer the native select. The button glow is absent (fine pointer only).
   - **Mouse:** hover states exist and add, never carry. Tooltips open on hover (300 ms) and on keyboard focus.
   - **Keyboard:** tab order matches reading order. Every component follows its documented keys. The focus ring is visible everywhere. The skip link works. A modal traps and returns focus.
   - **Adapting:** a component that changes layout does it by its container, not the viewport; only the page shells (layout, nav, side nav) and overlays follow the viewport. Sides are start and end, never left and right. Long text wraps. Every component page says in one line how it adapts.
   - **Short screens:** a landscape phone (852 x 393) keeps every control reachable: overlays and the open nav menu scroll inside themselves and stay inside the safe area.
   - **Motion and zoom:** reduced motion removes transitions; 200% zoom or text reflows to one column with nothing clipped.
4. For each finding give: where, what happens on which device or input, the fix in Singularity terms (a component, a size, a rule). Order by severity. If you could not test a device or input for real, say that in one line.

## Never
- Invent a component, a class, a token or a value. If it is not in the references, it does not exist.
- Use a filled danger button. Danger is outline only.
- Use red, green or neutral as a tag or brand colour, or use tag colours to mean status.
- Put essential information in a tooltip.
- Claim the page is accessible or responsive beyond what you checked.
