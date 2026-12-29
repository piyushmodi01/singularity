# Singularity page patterns

Hand-written. Pick the pattern that matches the page, copy its markup, swap the content. Components stay as in `catalog.md`. Every page: `main` is `sg-container sg-page` (the `sg-page` class clears the fixed nav pill, so the title never sits under it), one `sg-grid` inside, a `sg-col-*` on every child.

Layout helpers (the only classes beyond the grid): `sg-page` (nav clearance), `sg-readable` (centred column, 40rem max), `sg-stack` (20 between children) and `sg-stack--section` (32), `sg-pair` (two fields side by side from 48rem, one column below), `sg-actionbar` (sticky bottom action row).

Spacing between things, always tokens: header to content 32 (`sg-stack--section`), card to card 32, field to field 20 (`sg-stack`), pair gap 16, inside a card 20 (card padding). Never a px.

Widths at the five test sizes: phone 393 = 4 columns, tablet 834 = 8, desktop 1194 = 12, wide 1470 and 1728 = 12 capped at 90rem.

## a. Settings form page
Use for: a page of grouped fields with one Save (team settings, profile, preferences).
```html
<main class="sg-container sg-page" id="main">
  <div class="sg-grid"><div class="sg-col-full">
    <div class="sg-readable sg-stack sg-stack--section">
      <header><h1>Team settings</h1><p class="lead">One sentence.</p></header>
      <form class="sg-stack sg-stack--section" novalidate>
        <section class="sg-card" aria-labelledby="h-a">
          <h2 class="sg-card__title" id="h-a">General</h2>
          <div class="sg-stack">
            <div class="sg-field">...</div>
            <div class="sg-pair"><div class="sg-field">...</div><div class="sg-field">...</div></div>
          </div>
        </section>
        <div class="sg-actionbar">
          <button type="button" class="sg-btn sg-btn--ghost sg-btn--md">Cancel</button>
          <button type="submit" class="sg-btn sg-btn--primary sg-btn--md">Save changes</button>
        </div>
      </form>
      <section class="sg-card" aria-labelledby="h-d"><h2 class="sg-card__title" id="h-d">Danger zone</h2><p class="sg-card__body">...</p><div class="sg-card__footer"><button type="button" class="sg-btn sg-btn--danger sg-btn--md" data-sg-open="m-delete">Delete team</button></div></section>
    </div>
  </div></div>
</main>
```
- Fields fill the card width (no `max-width`, no 4-of-12 columns). The column is the width limit: 40rem, centred. On a wide screen the empty sides are the margin, not a layout fault; do not widen the form to fill them.
- Pair only short, related fields (first and last name, start and end date, city and postcode). Long fields, textareas and token fields stay full width.
- One primary in the action bar (the only primary on the page). The danger zone is last, outside the form, outline button only, opens a confirm modal (pattern d).
- Phone: one column, pairs stack, action bar stacks with Save on top. Tablet: pairs go two-up, bar goes right-aligned in a row. Desktop and wide: same as tablet, column centred.

## b. Page header with nav
Use for: the top of every page that has the nav pill.
```html
<header class="sg-nav" data-autohide>...</header>
<main class="sg-container sg-page" id="main">
  <div class="sg-grid"><div class="sg-col-full">
    <header class="sg-readable"><h1>Title</h1><p class="lead">One sentence.</p></header>
```
- The nav pill is fixed at 16 from the top and 48 high. `sg-page` adds 16 + 48 + 32 above the title. Never set your own `padding-top` on `main`.
- Breadcrumbs (depth 3 or more) go above the h1, inside the same column. Sub-nav goes below the lead.
- h1 margin-bottom 12 to the lead; lead has no bottom margin, the stack gap supplies 32.
- All sizes: the title starts 32 below the pill. On phone the pill is the same height, so the same clearance holds.

## c. Detail page with side panel
Use for: one record with its facts beside it (a project, an order).
```html
<main class="sg-container sg-page" id="main">
  <div class="sg-grid">
    <header class="sg-col-full"><h1>Project name</h1><p class="lead">...</p></header>
    <div class="sg-col-4 sg-col-tablet-8 sg-col-desktop-8 sg-stack sg-stack--section">
      <section class="sg-card">...main content...</section>
    </div>
    <aside class="sg-col-4 sg-col-tablet-8 sg-col-desktop-4 sg-stack" aria-label="Details">
      <section class="sg-card sg-card--flat">...facts, owner, status tags...</section>
    </aside>
  </div>
</main>
```
- Source order is main then aside, so on phone and tablet the panel stacks under the content. From desktop (64rem) it sits right, 8 + 4 columns. Wide is the same split.
- Keep the actions in the header or the first card; the aside is for facts, not for the primary action.
- Wide pages longer than the viewport: the aside may use the sticky card in a later release; do not invent it now.

## d. Empty or confirm state
Use for: no data yet, no results, or confirming a destructive action.
Empty, inside a page or card:
```html
<section class="sg-card sg-readable" aria-labelledby="h-e">
  <h2 class="sg-card__title" id="h-e">No projects yet</h2>
  <p class="sg-card__body">Why it is empty and what a project is.</p>
  <div class="sg-card__footer"><button type="button" class="sg-btn sg-btn--primary sg-btn--md">Create project</button></div>
</section>
```
- Explain, then one primary action. No illustration is required; never invent one.
- Empty search results: same card, the action is "Clear filters" (secondary).
Confirm: use the Modal `sm` confirm from the catalogue. Title names the decision, description says what is removed and that it cannot be undone, buttons name the result (Keep team, Delete team), the safe one first and focused, the destructive one an outline danger button.
- Phone: the modal becomes a bottom sheet and the buttons stack, primary on top. Tablet and up: centred, buttons in a row.
