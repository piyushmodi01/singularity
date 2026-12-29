# Maintaining Singularity

For people who change the system. If you only want to use it, read `README.md`.

## Layout
- `tokens/`: `tokens.json` is the one source. `build.py` writes the CSS and JS; `check.py` runs the token checks.
- `components/<name>/`: `<name>.css`, optional `<name>.js`, `spec.json` (examples, usage, keyboard, required selectors).
- `components/check_components.py`, `seeded_test.py` (plants faults to test the checks), `check_page.py` (lints a built page, `--responsive` for touch and layout), `check_pills.py` (browser measurement of the sliding pill groups; skips when headless Chrome is missing). `check_responsive.py` (browser audit of every component for width, touch, text size, right to left, reduced motion, forced colours and overlays on short screens; `--quick` for a short run; skips without Chrome). `check_tests.py` runs `design/tests.html` headless.
- `design/`: the site. `design/_pages/` holds generated pages; `design/dist/` holds build output; `design/_src/` holds the generators; `design/tests.html` runs the behaviour tests in a browser.
- `skills/`: agent skills (`singularity` for build and review, `singularity-to-sketch`, an internal-tool dependent extra).
- `design/_src/make_starter.py` builds the starter zip, including its `README.txt`. Shared docs copy (the prompt, glossary, version) lives in `design/_src/docs_copy.py`.
- `case-study/`: drafts.

## Rebuild and check everything
Needs python3 and node. The browser checks (`check_tests.py`, `check_pills.py`, `check_responsive.py`) need headless Chrome and skip or fail without it.

`python3 design/_src/make_all.py` (add `--keep-going` to see every failing check; the last steps are the browser behaviour tests, the pill check and the responsive check; the last two are non-fatal) then `python3 components/seeded_test.py`. `components/check_leaks.py` fails if a published file names an internal system or brings back the removed fill concepts. Open `design/tests.html` for the behaviour tests. `CHANGELOG.md` lists what changed; `CONTRIBUTING.md` says how to add a token or component.

## Skipped checks
`components/check_runtime.py` needs node and jsdom (`npm install` in the project root or in `components/`; `NODE_PATH` also works). Without them it prints `SKIPPED: run npm install in components/ (jsdom missing); runtime tests did not run` and exits 1, so make_all fails. Set `SG_ALLOW_SKIP=1` to allow the skip on a machine that cannot install it.

## Version
One number, in `VERSION`. `components/sync_version.py` (first step of make_all) writes it into the package files, `Singularity.version`, `API.md` and `README.md`; the banners, zip and `README.txt` read it when built. `components/check_version.py` checks that all agree.

## Publishing a clean copy
`python3 scripts/export_public.py <target-folder>` copies an allow-list of files (no notes, no Sketch skill, no design studies), scans the copy for internal names and fails if it finds one. The hero video and still come from NASA media; see the attribution in `README.md`.

## Component viewer
Every component page opens with a viewer: a stage that shows the live component, a row of controls under it, light and dark swatches on the stage, and a code toggle that shows and copies the exact HTML for the current choice. It is driven by the `viewer` block in the component's `spec.json`.

```json
"viewer": {
  "template": "<button type=\"button\" class=\"sg-btn sg-btn--{variant}\" data-state=\"{state}\" {attrs}>{label}</button>",
  "controls": [
    {"id": "variant", "label": "Variant", "options": [
      {"label": "Primary", "set": {"variant": "primary"}},
      {"label": "Secondary", "set": {"variant": "secondary"}}]},
    {"id": "state", "label": "State", "options": [
      {"label": "Default", "set": {"state": "", "attrs": ""}},
      {"label": "Hover", "set": {"state": "hover", "attrs": ""}},
      {"label": "Disabled", "set": {"state": "", "attrs": "disabled"}}]},
    {"id": "label", "label": "Label", "type": "text", "default": "Save changes"}
  ],
  "stageHeight": 200,
  "hint": "Short line shown under the controls, for example how to see a pointer effect."
}
```
- `template` is the markup. `{name}` is replaced by the value the chosen option sets under that name. A `type: "text"` control fills `{id}` with the typed text, escaped.
- The first option of each control is the default. Each option sets every name its control owns, so nothing is left over when you switch.
- `when` hides an option, or a whole control, unless the current values match, for example `"when": {"kind": ["button"]}`. If the chosen option is hidden, the first visible one is chosen. A control with fewer than two visible options is hidden.
- A value may contain `{other}` names; they are filled in once. Empty `data-*=""` attributes and extra spaces are removed from the output.
- Force a state with `data-state="hover|pressed|focus"` in the template, so the state shows without a pointer. Components implement both the real selector and the `data-state` one.
- `default` on an option control is the index of the option chosen first (default 0). An option may also set a text control's id (for example `"label": "Delete"`) to change that text until the person types their own.
- Text controls are shown together in one Content row under the option groups.
- `caption` is an optional line on the stage, filled with the chosen values (for example the breakpoint and its width). `center: true` centres the template and, for popovers, keeps the open menu in view; `pad: true` keeps the template clear of the light and dark swatches.
- `hint` is an optional one-line caption under the controls. The stage is a normal page area, so a real pointer can hover, press and focus what it shows.
- `"stage": "overlay"` is for modals, dialogs and popovers: the template must render open and in place, and the stage contains it. Set `stageHeight` (px, 80 to 900) large enough for it.
- Interactive pieces work live on the stage. Script behaviour is initialised again after each change.
- Controls are segmented groups with `radiogroup` semantics: Tab enters the group, arrow keys, Home and End move, the stage updates at once.

`python3 components/check_components.py` checks every `spec.json`: the block exists, the controls and `when` keys are valid, and the template renders for every combination (or a large sample) with all names filled, balanced tags and the component class present. A page-level part that cannot be shown as one component can set `"viewerExempt": "reason"` instead.
