# Changelog

All notable changes to Singularity. The version is in the `VERSION` file.

## 0.1.0 (draft, 2026-12-29)

First complete draft, built in one month.

- Docs for beginners: README rewritten for users (maintainer notes moved to `MAINTAINING.md`), a short glossary, one AI prompt, and `data-theme` and `data-mode` documented on Themes.
- Starter zip: `README.txt` rewritten (three steps, the head and body snippet, the AI prompt, licence, version, contact).
- Build with AI: starter download and one prompt first; the Claude skill and the Sketch skill are marked advanced.
- Starter zip: a model `index.html` that passes `check.py`, an app-shell example (`examples/dashboard.html`), a components table of contents, one prompt and one list of what is not built yet.
- Tokens: one source (`tokens/tokens.json`), generated CSS and JS, and a script that checks contrast, structure, light and dark parity, and that no colour sits outside the primitives.
- Three themes (Accretion, Blue, Aurora), each in dark and light, with ember as the brand colour.
- Instrument Sans as the typeface; a pill-shaped control language with a radius scale and four control heights.
- A mark and wordmark, with a loader and an interactive hero on the home page.
- 25 components in plain HTML, CSS and vanilla JavaScript, each with a `spec.json` that feeds the docs, the live viewer, the skill catalogue and the checks: avatar, button, choice, field, layout, tag, tooltip, accordion, banner, breadcrumbs, card, date picker, menu, pagination, popover, segmented control, select, tabs, toast, token field, dialog, footer, modal, nav, side nav.
- A documentation site (`design/index.html`, one file you can open from disk) with foundations, standards pages, a viewer for every component and a copy-the-code toggle.
- Checks: token checks, component checks, a page linter, a seeded-fault test that proves the checks catch real mistakes, and a leak check that stops internal names reaching published files.
- Agent skills (build and review, new component, export to Sketch) and an installable CLI package; parked Vue package.
- Not built yet: table, chart, progress, combobox, stepper, link style, file upload, tree, carousel, date range, time picker, drag and drop, pricing or featured card. No published packages; tests that need a browser are run by hand.
- Responsive and adaptable pass over all 25 components. New `components/check_responsive.py` renders every viewer state and example at 320 to 1920 wide, in three themes and both modes, and checks sideways scroll, overflow, clipped text, hit targets (24 fine, 44 coarse), overlapping siblings, overlays inside the viewport and safe area, long and empty text, one and fifty items, right to left, 200% zoom and text, reduced motion and forced colours. `check_tests.py` runs `design/tests.html` (58 of 58 pass; tests updated to the new select, modal and dialog markup).
- Footer, banner, pagination and breadcrumbs adapt to their own width (`@container`); the footer's `data-compact` hook is gone. One list of widths: the four breakpoints, one overlay threshold (40rem) and container thresholds (30 and 40rem), all in `tokens.json` and checked. The home page and the hero use the same breakpoints.
- Text wraps by default (buttons, tags, nav and sidenav links grow taller instead of cutting text). Nav falls back to its menu button when its links do not fit. Select, popover, date picker, tooltip, toast, modal, dialog and the open nav menu stay inside the viewport and the safe area, and scroll inside on a short screen. The date picker opens beside its field or as a sheet.
- Touch: hit areas grow to 48 for buttons, tabs, segmented, tags, nav, sub nav, pagination, menu rows, footer links, crumbs, sidenav and date picker cells.
- Every spec has a `responsive` line shown under Usage, and Standards > Responsive has the adaptability rules and a behaviour table for each component.
- Foundations is nine pages (type, space, radius, elevation, colour, themes, controls and motion, logo, rules), each with a short intro and a reason. New Components overview with search, and this What changed page.
- Aurora is a single-hue violet theme on the plum neutrals. Every colour a theme uses is a standard scale step.
- The palette is checked as a set: every hue has 11 steps, the grays have 13, steps are evenly spaced (except four documented ladders), and chroma and hue change smoothly.
- Blue and violet now sit on the even lightness ladder. Small shifts: blue 500 #3b8ef0 to #307be6, blue 700 #0a5dc2 to #004ead (info in light mode and links are a little darker), violet 400 #a58cff to #997aff, violet 500 #8667ec to #845bf2, violet 600 #6a3fd8 to #7040da. Ember 700 is refilled evenly (#8f2a08 to #a23700, so the end of the Accretion fill is a little lighter). Pinned steps that remain: ember 400, 500, 600; rose 400, 700; green 400, 700; cyan 400, 600; fuchsia 400, 600.
- Tag glyphs are decoration, so they are checked at 3:1, not 4.5:1. Light mode uses ember 600 and cyan 600 again. Tag slate follows the theme neutral. Label text stays at 4.5:1.
- The primary button glow is easy to see: a ring of the glow colour follows the pointer along the edge, with a soft halo outside. Neither sits under the label, so white text keeps 4.5:1. Pressing shrinks the button. `Singularity.buttonLoading(button, false, message, {done: true})` adds a ring when work finishes. Reduced motion turns it all off.
- Instrument Sans is bundled as a local woff2 (SIL Open Font License) in `design/dist/fonts` and the css package, so the site and packages work offline.
- Viewer: select, popover and tooltip are centred with the menu open and live. Text controls share a Content row. Controls can set a default option, a caption names the stage, and Nav keeps a fixed width.
- Docs: shorter prose, a true intro (a draft, MIT licence, checks run on demand), the skill text with a Copy button on Build with AI, and a Start here snippet.
- Fixed: mobile header, sub-nav highlight and URL, toasts left over after navigation, the grey smear in light mode, the datepicker example date format.
- Sliding pill groups keep the same gap on all four sides. `components/check_pills.py` measures this in a browser.
- `tokens.css` sets a default theme (accretion, dark) on `:root` and `color-scheme` for each mode.
- The switch thumb and the sidenav edge follow text direction. Forced-colors rules cover base, choice, button, tabs, segmented, tag and accordion.
- Generated ids use a counter (`Singularity.uid`), so markup is repeatable.
- Removed unused tokens: `--radius-0`, `--radius-2`, `--breakpoint-*` and the `display-xl` text style.
- Colour history: hue names changed (teal is now cyan, cyan is now sky, rose is now fuchsia, crimson is now rose, and teal is a new scale; every hex kept its value). Muted text in light mode moved from gray 600 to 700 (6.2:1 to 8.8:1) so muted and disabled read as different; disabled stays at 4.4:1. Ladder numbers for orange, amber, lime and yellow are in `tokens/tokens.json` under `primitive.rules`.
- Added this changelog and `CONTRIBUTING.md`.
