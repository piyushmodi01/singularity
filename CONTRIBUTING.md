# Contributing

Singularity is plain HTML, CSS and vanilla JavaScript. No frameworks, no build tools beyond the Python scripts in this repository. Layout and rebuild notes are in `MAINTAINING.md`.

## Before you start
1. Check `components/` and `design/index.html` for something that already does the job. Compose existing components before adding a new one.
2. For a new component or token, email piyushmodi01@gmail.com first. Say what it is for, which states it has and how it is used with a keyboard.
3. Colour, spacing, radius, type and motion come from tokens. Never write a raw colour or pixel value in component CSS (borders and outlines of 0, 1 or 2 px are the only exception).

## Changing tokens
1. Edit `tokens/tokens.json`. Semantic tokens must point to a standard step (`family.step`, steps 50 to 950) of a primitive scale.
2. Run `python3 tokens/build.py` then `python3 tokens/check.py`. Every contrast, structure and balance check must pass.
3. Do not add half steps or extra steps to a hue scale. The generator for scales is `tokens/gen_primitives.py`.

## Adding or changing a component
1. Create `components/<name>/` with `<name>.css`, an optional `<name>.js`, and `spec.json` (summary, viewer block, examples, usage, keyboard, accessibility, required selectors).
2. Every interactive state needs a real selector and a `data-state` twin so the viewer can show it. Include focus, disabled, reduced motion, forced colors and right-to-left behaviour.
3. Use logical properties (`inline-start`, `margin-inline`) instead of left and right.
4. Generate ids with `Singularity.uid(prefix)`, never random numbers.
5. Make it responsive and write one plain sentence for `responsive` in `spec.json` (how it adapts). The rules:
   - Size by the container. Use `@container` where the layout changes, with a threshold from `shape.layout.container.queries` or a breakpoint token. Only page shells and overlays use `@media`, and only with a breakpoint token or the overlay threshold in `shape.layout.component.queries`.
   - Wrap long text. Give flex and grid children `min-width: 0`. Truncate only where the spec says so (menu rows, select value, current crumb); let tabs and segmented scroll with equal padding at both ends.
   - On a coarse pointer every control needs a hit area of at least 44 (use 48): expand with `::after` or raise `min-height` inside `@media (pointer: coarse)`.
   - Overlays stay inside the viewport and the safe area (`--sg-safe-top`, `-right`, `-bottom`, `-left`) and scroll inside when the screen is short.

## Checking your work
Needs python3 and node; the browser checks (3 to 5 below) also need headless Chrome.

1. `python3 design/_src/make_all.py --keep-going` rebuilds everything and runs every check.
2. `python3 components/seeded_test.py` plants faults and confirms the checks catch them.
3. `python3 components/check_pills.py` (needs headless Chrome) measures the sliding pill groups. Run with `--rtl` for right-to-left.
4. `python3 components/check_tests.py` runs `design/tests.html` headless (open the page to watch). `python3 components/check_responsive.py` (add `--quick` for a short run) checks every component at 320 to 1920 wide, on touch, right to left, at 200% zoom, with reduced motion and forced colours.
5. Test light and dark, all three themes, at 1440 and 393 px wide, with mouse, touch and keyboard.

## Content rules
- Plain, short copy. No claims without evidence.
- No internal or employer-specific names in any published file. `python3 components/check_leaks.py` enforces this.
- No emojis.

## Releases
Edit `CHANGELOG.md` and `VERSION` (one line, for example `0.2.0`), then run `python3 design/_src/make_all.py --keep-going`. It copies the number into `packages/*/package.json`, `Singularity.version`, the banners, `API.md`, `README.md` and the starter zip, and `components/check_version.py` fails if any place disagrees.

## Licence of contributions
By contributing you agree that code is released under the MIT licence (LICENSE) and documentation under CC BY 4.0 (LICENSE-DOCS).
