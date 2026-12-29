# Singularity: instructions for AI coding agents

Build every UI with the Singularity design system: plain HTML, CSS and JavaScript. No framework, no install, no internet. Work only from the files in this folder.

## Read first, in this order
1. singularity/rules.md (do and don't, and the decisions already made)
2. singularity/components.md: read the cheat sheet (top), then the section of every component you use (search for its heading; the contents list at the top gives line numbers). Small chat window? Use singularity/components-compact.md.
3. singularity/tokens.md (the only colours, spaces and sizes you may use)
4. examples/ (copy the closest one: login, settings, cards-dialog, dashboard, page-skeleton)
5. singularity/API.md (only if you add content with JavaScript: init, toasts, modals)

## Ask first
If the user has not said, ask two things, then wait: 1) theme: accretion, blue or aurora. 2) mode: dark or light.

## Every page starts like this
Paths below are for a page in the folder containing AGENTS.md. In a subfolder, write ../singularity/ instead (examples/ does this).
```html
<!doctype html>
<html lang="en" data-theme="accretion" data-mode="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Page name</title>
  <link rel="stylesheet" href="singularity/tokens.css">
  <link rel="stylesheet" href="singularity/singularity.css">
  <style>h1 { margin: 0 0 var(--space-12); font-size: var(--text-heading-1-size); line-height: var(--text-heading-1-line); font-weight: var(--text-heading-1-weight); } .lead { margin: 0; color: var(--text-muted); }</style>
</head>
<body>
  <main class="sg-container sg-page" id="main"><div class="sg-grid"><div class="sg-col-full">...</div></div></main>
  <script src="singularity/singularity.js"></script>
</body>
</html>
```
Theme and mode go on `<html>` as data-theme and data-mode. Without both, the page has no colours.

## Rules (full list in rules.md)
- Use only classes, markup and tokens from the files above. Never invent an sg- class or a token.
- Colours, spaces, radii, shadows: var(--token) only. Never a hex, rgb or px (0, 1, 2px excepted). Never a primitive like --ember-500 or --blue-500: it breaks theming.
- Page layout only with sg-container, sg-grid and sg-col-*. No page media queries, no px widths. (A small flex row in a header is allowed: see rules.md.)
- One h1 per page. One primary button per view. Cards are never nested.
- Every field has a label. Fields use placeholder=" " (floating label). Icon-only buttons need aria-label.
- No inline handlers (onclick). Use data-sg-open, data-sg-close, or addEventListener in a script at the end of body.
- Confirmation after an action: Singularity.toast(). A yes or no question: sg-dialog. A form or task: sg-modal.
- Danger button: class sg-btn--danger. It is an outline by design. Never fill it.

## Verify before you say done
Run: `python3 singularity/check.py your-page.html`. Fix every line it prints, then run it again until it says `OK: 0 issues`.
No python? List every class you used, confirm each appears in components.md, and re-read rules.md against your page. Say you could not run the checker.

## When something is missing (a gap)
Not built yet: __GAPS__.
1. Tell the user in one sentence what is missing.
2. Build it simply from semantic tokens only, with plain HTML and your own class names (not sg-).
3. Put `__GAPMARK__` on the line before it.
4. Never invent sg- classes or tokens.

## Finish with a short report
Built (what, with which components) / Gaps / Checked (what ran).
