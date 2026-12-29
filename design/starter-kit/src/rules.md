# Singularity rules

Short, hard rules. `check.py` enforces the ones marked (checked). Everything here is already decided: do not reopen it.

## Setup
- Put `data-theme` (accretion | blue | aurora) and `data-mode` (dark | light) on `<html>`. Ask the user for both if they did not say. (checked)
- Link `tokens.css` first, then `singularity.css`, in `<head>`. Load `singularity.js` at the end of `<body>`. (checked)
- Add `<meta name="viewport" content="width=device-width, initial-scale=1">` and `lang` on `<html>`. (checked)
- Headings have no default style. Add the small heading style from AGENTS.md once per page, tokens only.

## Do
- Start from the closest file in `examples/`. Copy markup from `components.md` exactly, then change the text.
- Page layout: `<main class="sg-container sg-page">` > `sg-grid` > children with `sg-col-*`. Use `sg-readable` for a centred 40rem column, `sg-stack` (20 between) and `sg-stack--section` (32 between), `sg-pair` for two short fields side by side, `sg-actionbar` for the bottom Cancel and Save row. (checked)
- Space, colour, radius, shadow, type and motion: `var(--token)` from `tokens.md` only. (checked)
- Label every field with a real `<label for>`. Use `placeholder=" "` (one space) on `sg-field__input` so the label floats. Hints go in `sg-field__help`. (checked)
- Give every icon-only button an `aria-label` ("Close", "Add item"). Icons are inline SVG with `class="sg-icon"` and `aria-hidden="true"`. (checked)
- Name buttons after the result, sentence case: "Save changes", "Delete project". Never "OK" or "Yes".
- Footer and action rows: secondary on the left, primary on the right (last in the DOM). (checked)
- Say why a control is disabled, in text next to it.
- Show loading, empty and error states. Empty: explain, then one action.
- Confirm a finished action with a toast: `Singularity.toast({ kind: "success", title: "Saved" })`. After a destructive dialog is confirmed (Delete), also show a toast ("Project deleted", with Undo if you can).
- Hide text from the eye but keep it for screen readers with the helper `sg-sr-only` (for example a label on an icon-only field). There is no `sg-visually-hidden`.
- The select component needs its hidden `<input type="hidden">` and its ids (`id` on the trigger, `for` on the label, `-pop` on the popover). Copy it whole and never remove them.
- A small flex row of your own class is allowed inside a header or a card to put a title and an avatar or button on one line. Allowed: `display: flex`, `flex-wrap: wrap`, `align-items`, `justify-content` and `gap` with a `--space-N` token. Not allowed: widths, grid, media queries, or any use for the page layout.
- Highlight one card (featured, recommended, current): add a class of your own with `border-color: var(--focus-ring)` (the system's own selected-card border) and an `sg-tag` inside, for example "Featured". Do not invent an `sg-card--featured` class. A pricing table or plan card is a gap.
- Validate a field when the user leaves it, then live once an error shows. Error text says how to fix it.

## Don't
- No hex, rgb, hsl or colour names, in CSS or in SVG `fill` and `stroke` (use `currentColor`). No px except 0, 1, 2. No raw z-index above 2. (checked)
- No primitive tokens: `--ember-500`, `--gray-warm-700`, `--blue-500`, `--red-400` and the like. They do not change with the theme. Use `--text-primary`, `--bg-card`, `--fill-primary`, `--status-danger`. (checked)
- No unknown `sg-` class, no unknown `var(--token)`, no unknown `data-sg-*` attribute, no unknown `Singularity.xyz`. (checked)
- No page-layout media queries and no px widths. The grid responds on its own. (checked)
- No inline event handlers (`onclick="..."`), no `javascript:` links. (checked)
- No `style="display:none"`: use the `hidden` attribute. No `hidden="false"`. (checked)
- No nested cards, not even a flat one inside a card. (checked)
- No two primary buttons in one view. (checked)
- No second `<h1>`. (checked)
- No external fonts, CDNs, icon fonts, remote images or frameworks. The kit works offline. (checked)
- No real placeholder text, no asterisks for required: write "(optional)" on optional fields.
- No essential information in a tooltip. No hover-only actions.
- Red, green and grey are never a brand or tag colour. Tag colours are categories, never status.

## Decisions (where the source documents disagreed)
1. **Dialog or modal.** `sg-dialog` is for any short question that needs an answer: confirm, discard, delete. It has a title, one or two sentences and one or two buttons, and never scrolls. `sg-modal` is for a task: a form, settings, long content. If it has a field, it is a modal. If it is only yes or no, it is a dialog. Never use `sg-modal--confirm`; use a dialog.
2. **Danger button.** The class is `sg-btn sg-btn--danger`. It already draws as an outline (red text and border, no fill). There is no filled danger button: never add a background to it. It is never the only way to cancel. Destructive confirms use `sg-dialog sg-dialog--destructive` with the safe button first.
3. **Card anatomy.** `<section class="sg-card" aria-labelledby>` holds, in this order and all optional except the title: `sg-card__eyebrow`, `sg-card__media`, the title, `sg-card__body`, `sg-card__footer`. Wrap the title in `sg-card__header` only when a tag or action sits beside it. The title is an `<h2>` (an `<h3>` if the card sits under an h2). The footer holds buttons only. Use one primary action per card, at most.
4. **One primary button per view.** A view is the page, or one open modal or dialog. Each gets one. The primary action inside the nav bar is chrome and is not counted, but then the page body should not repeat it.
5. **One h1.** The page title. Cards use h2 and h3. Modal and dialog titles are h2.
6. **Floating labels.** `sg-field__input` always has `placeholder=" "` and a `<label class="sg-field__label" for>` after it. The native select, the token field and the select component float their label without a placeholder.
7. **Cards are never nested.** A card sits on the page background. For a group inside a card use a divider or `sg-stack`. (The layout docs show a flat card inside a card as a width test only; do not copy it.)
8. **Toast, banner or dialog.** Toast: something just happened (saved, copied, deleted, with Undo). Banner: a message that stays in the page until handled (maintenance, a failed sync). Dialog: a decision must be made now.
9. **Layout.** Only `sg-container`, `sg-grid`, `sg-col-*`, `sg-page`, `sg-readable`, `sg-stack`, `sg-pair`, `sg-actionbar` and `sg-btn-group`. Do not write your own page flex or grid. Spans never exceed 4 (phone), 8 (tablet), 12 (desktop).
10. **Gaps.** Not built yet: __GAPS__. If no component fits, tell the user in one sentence, build it simply from semantic tokens with your own class names, and mark it `__GAPMARK__`. Do not invent `sg-` classes.
11. **Icons.** Only inline SVGs drawn on a 16 x 16 grid with `stroke="currentColor"` and `stroke-width="1.5"`. The ones in `components.md` are the approved set (add, close, menu, search, calendar, chevrons, info, success, warning, danger).
