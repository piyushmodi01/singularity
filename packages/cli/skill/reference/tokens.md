# Singularity semantic tokens

Use these through `var(--name)`. Never a raw hex, rgb or px (0, 1 and 2 excepted). Themes (data-theme: accretion, blue, aurora) and modes (data-mode: dark, light) swap the values; names never change.

## Background fills
`--bg-card`, `--bg-page`

## Borders
`--border-control`, `--border-strong`, `--border-subtle`

## Text
`--text-disabled`, `--text-link`, `--text-muted`, `--text-on-primary`, `--text-primary`

## Control
`--control-field`, `--control-lg`, `--control-md`, `--control-selected-bg`, `--control-selected-text`, `--control-sm`

## Fill and focus
`--fill-primary`, `--fill-primary-glow`, `--focus-ring`

## Status
`--status-danger`, `--status-info`, `--status-success`, `--status-warning`

## State overlays
`--state-fill-hover`, `--state-fill-pressed`, `--state-hover`, `--state-pressed`, `--state-scrim`

## Tag colours
`--tag-blue`, `--tag-cyan`, `--tag-ember`, `--tag-fuchsia`, `--tag-slate`, `--tag-violet`

## Shadows
`--shadow-0`, `--shadow-1`, `--shadow-2`, `--shadow-3`

## Radius
`--radius-10`, `--radius-14`, `--radius-20`, `--radius-28`, `--radius-4`, `--radius-6`, `--radius-full`

## Space
`--space-12`, `--space-16`, `--space-2`, `--space-20`, `--space-24`, `--space-32`, `--space-4`, `--space-40`, `--space-56`, `--space-72`, `--space-8`

## Layers
`--layer-dropdown`, `--layer-modal`, `--layer-nav`, `--layer-overlay`, `--layer-sticky`, `--layer-toast`

## Layout tokens (read-only; sg-container and sg-grid set them)
`--layout-columns`, `--layout-gutter`, `--layout-margin`, `--layout-max`

## Motion
`--duration-base`, `--duration-fast`, `--duration-glide`, `--duration-slow`, `--easing`

## Type families
`--font-mono`, `--font-sans`

## Type styles
Each style has `-size`, `-line`, `-weight`: body, body-lg, body-sm, caption, display, heading-1, heading-2, heading-3, label-lg, label-md, label-sm

## Layout
Breakpoints (rem, open upward): phone 0 (default), tablet 48, desktop 64, wide 90. Columns 4, 8, 12, 12. Margin space-16, 24, 32, 40. Gutter space-16, 16, 24, 24. Container max 90rem. `--layout-columns`, `--layout-margin` and `--layout-gutter` change by breakpoint; `--breakpoint-*` are documentation only because CSS media queries cannot read custom properties. Test sizes (CSS px): 393 x 852 phone, 834 x 1194 tablet portrait, 1194 x 834 tablet landscape, 1470 x 956 laptop, 1728 x 1117 laptop large.

## Primitive colours (reference only: components and agents use the semantic tokens above)
Hues, 11 steps each (50 lightest to 950 darkest): ember, red, orange, amber, yellow, lime, green, teal, cyan, sky, blue, indigo, violet, purple, fuchsia, pink, rose. ember is the brand. Names are the colour you see.
Grays, 13 steps each (0 white, 50 to 950, 1000 black): gray.warm, gray.cool, gray.plum. Same lightness at each step; only the tint differs.
Text hierarchy: `--text-primary` for content, `--text-muted` for secondary text, `--text-disabled` only for disabled controls (about half the contrast of muted).

## Fill rules
`--bg-page` is the base: components sit on it in light and dark. `--bg-card` is the raised fill for a card, popover, dialog and toast. Never put a card inside a card.
Shadows: 0 page, field, tab track. 1 card. 2 popover, dropdown, tooltip, toast, selected pill. 3 modal, nav bar.