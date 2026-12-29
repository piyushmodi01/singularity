---
name: singularity
description: Build or review a UI with the Singularity design system. Use when asked to build a screen, page, flow or prototype for a product, or to check one for responsive and touch behaviour. Uses only existing Singularity components, tokens and standards; pushes back when something the request needs does not exist yet.
---

# Singularity: build and review

Singularity is a small design system of plain HTML, CSS and vanilla JavaScript. This skill makes you build with it faithfully, tell the requester what it does not have, and check the result.

Read first, every time:
- `reference/catalog.md`: every component, its classes, markup and keyboard rules. This is the whole inventory.
- `reference/tokens.md`: the only values you may use.
- `reference/standards.md`: forms, navigation, overlays, modals, feedback, layout grid, responsive.
- `reference/patterns.md`: page layouts (settings form, page header with nav, detail with side panel, empty and confirm). Pick one before you write markup; never improvise a page layout.
- `reference/page-skeleton.html`: the page to start from (the settings-form pattern).

## Mode 1: build

1. **Restate the request as a list of UI parts** (a settings form, a table of results, a confirm dialog...). One line each.
2. **Triage every part** against the catalogue. Be strict. Put each in one bucket:
   - **Exists**: a component covers it as is. Use it.
   - **Compose**: several components together cover it (a card holding a form, a toolbar of a segmented control plus a button). Use them, and name which.
   - **Gap**: nothing covers it (a table, a chart, progress, a combobox, a stepper, a link style, file upload, a tree, a carousel, a date range, a time picker, drag and drop, a pricing or featured card). **Do not invent it.** **Do not invent it.**
3. **If there is any gap, tell the requester in one sentence before you build.** Say what is missing and which parts of the request depend on it. Then act by mode:
   - **Downloader mode** (a downloaded starter: `AGENTS.md` is in the folder, or there is no design-system owner to ask): build the gap simply from semantic tokens with your own class names (not `sg-`), put `<!-- singularity-gap: name -->` on the line before it, and list it under Gaps in your report. Do not stop and do not ask the requester to contact anyone.
   - **Owner mode** (you work inside the Singularity repository, with a design-system owner): the right move is for the owner to design and build the component first, with its states, keyboard rules and spec. Build the rest. Build a **one-off for the gap only if the requester explicitly asks for it anyway**. A one-off must use tokens only, carry `data-sg-oneoff="<what it is>"` on its root and a comment listing what a real component would still need, and be listed in your final message under "One-offs, need owner review". Never present a one-off as part of the system.
4. **Build** the page:
   - Start from `reference/page-skeleton.html`. Load `tokens.css`, `singularity.css` and `singularity.js` (paths as in your project).
   - Use only classes from the catalogue. Use only `var(--token)` for colour, space, radius, shadow, motion. No hex, no rgb, no px apart from 0, 1 and 2. Page layout follows a pattern from `reference/patterns.md`: `main` is `sg-container sg-page`, with `sg-grid` and `sg-col-*` spans (4 columns phone, 8 tablet from 48rem, 12 desktop from 64rem and wide from 90rem); never a page-layout media query or a px width.
   - Put components on the page background (`--bg-page`). A card (`--bg-card`) sits on the page and never inside another card.
   - Follow the standards: label every field and never use a real placeholder (`placeholder=" "`); validate on blur; one primary button per view; one h1; modals for decisions only; toast for confirmations.
   - Every state must be reachable: loading, empty, error, disabled with a reason nearby.
5. **Check** before you hand over. In a downloaded starter run `python3 singularity/check.py <your.html>`. In the repository run `python3 components/check_page.py <your.html> --responsive` from the system folder. Fix every issue (a `one-off` finding is expected only for approved one-offs). If you cannot run it, say so and walk the same checks by hand.
6. **Report** in this shape and nothing longer:
   - Built: what, using which components.
   - Gaps: what is missing and what you built instead (owner mode: the recommendation), or "none".
   - One-offs, need owner review (owner mode only): list, or "none".
   - Checked: what ran, what did not.

## Mode 2: responsive and interaction review

Use when asked to check a page, or after building. Goal: recommendations by device size and by how people interact (mouse, touch, keyboard).

1. Render the page at the five device widths, in CSS px: 393 x 852 (phone, 4 columns), 834 x 1194 (tablet portrait, 8), 1194 x 834 (tablet landscape, desktop, 12), 1470 x 956 (laptop, wide, 12) and 1728 x 1117 (laptop large, wide, 12). Look at each, with the grid overlay on if you have one. Then check the landscape phone (852 x 393) and the neutral sizes 430, 744, 820, 1024 and 1280 wide. `python3 components/check_responsive.py` does this in a browser for the whole system.
2. Run `python3 components/check_page.py <file> --responsive`.
3. Walk this list and report only real findings:
   - **Layout:** one `sg-container`, one `sg-grid`, every child has a span, spans never exceed the columns of their breakpoint (4, 8, 12), no horizontal scroll at any of the five sizes, reading order equals source order.
- **Phone (393):** modal becomes a bottom sheet; nav is a menu; pagination collapses; toasts span the width; no horizontal scroll; text is not clipped; dialogs stack their buttons, primary on top.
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
