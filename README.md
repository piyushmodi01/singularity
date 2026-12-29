# Singularity

A small design system in plain HTML, CSS and JavaScript: design tokens, 25 components and clear rules for using them. No framework, no build step, no dependencies. Made to be used by people and by AI coding agents.

Version 0.1.0 (draft). The API may change before 1.0. Free to use: code under MIT, documentation under CC BY 4.0.

![Singularity, accretion theme, dark](docs/img/accretion-dark.png)

| Blue, light | Aurora, dark |
|---|---|
| ![Blue theme, light](docs/img/blue-light.png) | ![Aurora theme, dark](docs/img/aurora-dark.png) |

- **Docs and live examples:** https://piyushmodi.com/singularity/
- **Download:** [singularity-starter.zip](https://piyushmodi.com/singularity/dist/singularity-starter.zip) (the CSS, JS, fonts, an AI kit and examples in one folder)

## What you get
- **25 components:** layout, button, field, card, modal, dialog, toast, choice, select, tabs, nav, banner, tag, segmented, menu, popover, tooltip, accordion, datepicker, tokenfield, pagination, breadcrumbs, avatar, sidenav, footer.
- **3 themes, each in dark and light:** accretion (warm, ember glow), blue (cool, crisp blue), aurora (plum, violet glow).
- **Tokens first:** every colour, space, radius, shadow, type size and motion value is a named token. Components contain no raw colours.
- **Accessible by design:** keyboard operation, visible focus, focus trap and return in dialogs, screen-reader announcements, reduced motion, forced colours, 48 px touch targets on touch screens, and a contrast check for every theme and mode.
- **AI-ready:** the starter ships instructions, a component catalogue, rules and a linter, so an AI agent can build with it correctly.
- **Small:** about 24 KB of JavaScript and 17 KB of CSS, gzipped. Instrument Sans is bundled, so it works offline.
- **Tested:** token, component, behaviour, runtime and responsive checks run from one command (see Develop).

## Quick start
1. Download and unzip `singularity-starter.zip`. Double-click `index.html`. No install, no server.
2. Copy the `singularity` folder next to your page.
3. In `<head>`:
```html
<link rel="stylesheet" href="singularity/tokens.css">
<link rel="stylesheet" href="singularity/singularity.css">
```
4. Set the look on the `<html>` tag: `<html data-theme="accretion" data-mode="dark">` (`data-theme`: accretion, blue, aurora. `data-mode`: dark, light).
5. End of `<body>`: `<script src="singularity/singularity.js"></script>`.
6. Copy a component's markup from `singularity/components.md` or the docs site.

Without the two attributes the page uses accretion dark.

## Use it with an AI agent
Open your agent (Claude Code, Cursor, Copilot, Codex) in the `singularity-starter` folder (the one with `AGENTS.md`) and paste:

<!-- gen:prompt -->
> I'm using the Singularity design system in this folder. Read AGENTS.md first, then singularity/rules.md, singularity/components.md and singularity/tokens.md. Build [describe the page, e.g. a login form] using the [accretion | blue | aurora] theme, in [dark | light] mode. Use only Singularity components and tokens from those files: do not invent classes and do not use hard-coded colours or sizes. If something I ask for is not in the catalogue, tell me in one sentence, then build it simply from tokens and mark it as a gap. When done, run python3 singularity/check.py <your file>.html and fix everything it reports.
<!-- /gen -->

ChatGPT: upload `AGENTS.md` and `singularity/components-compact.md` first. From a terminal:
<!-- gen:command -->
```sh
curl -LO https://piyushmodi.com/singularity/dist/singularity-starter.zip
unzip singularity-starter.zip && cd singularity-starter
# open your AI agent here and paste the prompt
```
<!-- /gen -->

`singularity/check.py` is a page linter that needs only `python3`. It flags unknown classes, raw colours and sizes, primitive tokens, missing labels, wrong dialog or modal markup and more, and tells you how to fix each one. Run it as `python3 singularity/check.py yourpage.html`.

## Words used here
<!-- gen:glossary -->
- **AI agent**: A coding assistant such as Claude Code, Cursor, Copilot, Codex or ChatGPT.
- **Token**: A named value, like --space-16, that you use instead of a raw colour or number.
- **Gap**: Something Singularity does not have yet. The agent builds it simply from tokens and marks it.
- **Theme**: A set of colours: accretion (warm, ember glow), blue (cool, crisp blue) or aurora (plum, violet glow).
- **Mode**: Dark or light, inside a theme.
- **Component**: A ready-made part of a screen, such as a button (class sg-btn).
- **Primitive and semantic tokens**: Primitives are raw colour scales (ember-600). Semantic tokens name a job (--text-primary) and point to a primitive. Build with semantic ones.
<!-- /gen -->

## Tokens
Use semantic tokens only (`--bg-page`, `--text-primary`, `--fill-primary`, `--space-16`, `--radius-10`, `--shadow-1`, `--duration-base`). Never use primitives such as `--ember-500`: they do not change with the theme. The full list is in `singularity/tokens.md` (generated from `tokens/tokens.json`, the single source of truth).

## JavaScript
Most components start on their own when the page loads. For content you add later, call `Singularity.initAll(root)`. You can show a toast, open a modal or tear a component down with `Singularity.toast()`, `Singularity.modal.open()` and `Singularity.destroy(root)`. Components fire `sg:*` events and all text can be translated through `Singularity.strings`. The full reference is [API.md](API.md).

## Browser support
The last two years of Chrome, Edge, Safari and Firefox. Older browsers get a plainer but working page. Details in [API.md](API.md).

## Not in Singularity yet
<!-- gen:gaps -->
table, chart, progress, combobox, stepper, link style, file upload, tree, carousel, date range, time picker, drag and drop, pricing or featured card. An AI agent should say so in one sentence, build it simply from tokens and mark it as a gap.
<!-- /gen -->

## What is in this repository
| Folder | What it holds |
|---|---|
| `tokens/` | `tokens.json` (the one source), the build, and the token checks |
| `components/` | One folder per component (CSS, JS, `spec.json`), the build and all the checks |
| `design/` | The docs site: generators in `design/_src/`, built files in `design/dist/` |
| `design/starter-kit/` | Templates for the starter zip (AGENTS.md, rules, examples, `check.py`) |
| `skills/` | Agent skills for working on Singularity itself |
| `packages/` | Packaging experiments (optional, not required to use Singularity) |
| `docs/img/` | Screenshots used in this README |

## Develop
Needs `python3` and, for the full test run, `node` (run `npm install` in `components/` for jsdom) and headless Chrome for the browser checks.
```sh
python3 design/_src/make_all.py --keep-going   # build everything and run every check
python3 components/seeded_test.py             # plants faults and proves the checks catch them
python3 scripts/export_public.py ../singularity-public   # clean publishable copy
```
See [MAINTAINING.md](MAINTAINING.md) for the layout, the component viewer spec and how the starter zip is built, and [CONTRIBUTING.md](CONTRIBUTING.md) for how to add a token or a component. The version lives in one file, `VERSION`.

## Contributing and security
Contributions are welcome: read [CONTRIBUTING.md](CONTRIBUTING.md) and follow the [Code of Conduct](CODE_OF_CONDUCT.md). Report security issues as described in [SECURITY.md](SECURITY.md).

## Need help adopting Singularity?
I design and build design systems and can help you set it up in your product or team, theme it, extend it with new components or connect it to your AI workflow. Get in touch: [piyushmodi.com](https://piyushmodi.com) or [piyushmodi01@gmail.com](mailto:piyushmodi01@gmail.com).

## Licence and credits
- **Code, tokens, CSS and JavaScript:** MIT, see [LICENSE](LICENSE).
- **Documentation** (this README, the other Markdown files, the docs site text and screenshots): CC BY 4.0, see [LICENSE-DOCS](LICENSE-DOCS). Please credit "Singularity by Piyush Modi".
- **Font:** Instrument Sans, SIL Open Font License (`design/dist/fonts/OFL.txt`).
- **Hero render:** black hole by NASA Goddard Space Flight Center, Jeremy Schnittman (SVS 13326).

Made by Piyush Modi.
