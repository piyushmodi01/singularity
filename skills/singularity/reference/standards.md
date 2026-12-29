# Singularity standards (condensed for agents)

Full pages: design/ds/standards-*.html. Numbers here are recommendations, not measured on users.

## Forms
- One column; field is 56px tall with a floating label inside; no placeholders (helper text for hints); width follows content, 40ch max.
- Mark optional fields "(optional)"; never asterisks.
- Validate on blur, then live once an error shows. Never on keystroke first. Never validate untouched fields.
- Never disable submit to signal invalid; disable only while loading.
- Error text: what is wrong and how to fix it, one sentence, no blame, never colour alone (icon glyph and text; aria-invalid and aria-describedby). Keep the user's input.
- More than 5 fields: summary at top on submit, links to fields, focus moves to it.
- Action row: secondary first, primary last, right-aligned; stacked on phones, primary on top.
- Correct type, autocomplete and inputmode on every input. 16px text.
- Radios up to 7 options, select for more, token field for open lists. Switch only for immediate settings.
- Success: toast for settings, own page for flows.

## Navigation
- Page order: skip link, nav bar (one, max 5 links, one primary action), breadcrumbs (only at depth 3 or more), h1 and lead, secondary nav (sections of this page), content, footer.
- Current link = pill + aria-current, never colour alone. Breadcrumbs are hierarchy, not history; current page is text.
- Pagination: filters, sort and page in the URL; show the total; not with infinite scroll.
- Links navigate, buttons act. Nav bar hides on scroll down, returns on scroll up and on focus; menu below 48rem.

## Overlays
- Inline first. Tooltip names one control (non-essential). Select for choosing. Toast confirms what happened. Modal for a decision or short task that must finish (sheet below 40rem). Long or complex: a page.
- One overlay at a time (tooltips excepted). Modal never opens a modal. Every overlay: visible dismiss, Escape, focus returns, announced.
- Layers from tokens only: sticky 20, nav 30, dropdown 40, overlay 50, modal 60, toast 70.

## Modals
- Sizes: sm 24rem (confirm), md 32rem (up to 4 fields), lg 44rem (content, not forms).
- Title names the decision; description says what will happen and if it can be undone. Buttons name the result (Save changes, Delete project), never OK or Yes. Secondary left, primary right; destructive: safe action first and focused.
- Danger stays an outline (white on the dark-mode danger colour is 3.08:1, below 4.5).
- Persistent only to protect unsaved work. Page behind is inert.

## Feedback
- Loading: under 300ms nothing; 300ms-3s skeleton or button spinner (label stays); over 3s say what is happening.
- Empty: explain, then one action. Error: what happened, whether anything was lost, what to do; inline where it happened. Success: toast with Undo for quick reversible actions. Disabled always has a reason nearby.

## Layout grid
- Four breakpoints, mobile first, open upward: phone (default, 4 columns), tablet from 48rem (8), desktop from 64rem (12), wide from 90rem (12, container capped at 90rem). Margin space-16, 24, 32, 40; gutter space-16, 16, 24, 24.
- Wrap the page in `sg-container`, put `sg-grid` inside it, give each child `sg-col-N` (phone) and add `sg-col-tablet-N`, `sg-col-desktop-N`, `sg-col-wide-N` only where it changes. `sg-col-full` spans every column. One container per page; never nest containers.
- No page-layout media queries and no px widths. Source order is reading order; the grid never reorders it.
- Test sizes (CSS px): iPhone 393x852 (phone), iPad portrait 834x1194 (tablet), iPad landscape 1194x834 (desktop), laptop 1470x956 and laptop large 1728x1117 (both wide). iPhone landscape 852x393 is not designed yet.

## Responsive and input
- Component thresholds: below 40rem: sheet, one-column footer, collapsed pager, full-width toasts. Below 48rem: nav menu.
- Hover adds, never carries. Tooltips and the button glow only on fine pointers. Touch: md (40) or lg (48) for primary actions, sm (32) only dense desktop; 8 between targets; prefer native select.
- Reduced motion removes transitions. Focus ring always the focus token.

## Colour rules
- Red, green and neutral are reserved; never a brand or tag colour. Tag colours (ember, blue, violet, teal, rose, slate) are categorical, never status.
- Status colours are locked and used only for status.
