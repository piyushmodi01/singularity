# Singularity JavaScript API

Version 0.1.0 (a draft: the API may change before 1.0). Code MIT, docs CC BY 4.0.

**Browser support:** the last two years of evergreen Chrome, Edge, Safari and Firefox. Two features need newer versions. `@property` (the primary button glow) needs Chrome 85, Safari 16.4 or Firefox 128; without it the glow still shows but its position does not animate smoothly. `dvh` (height caps on overlays, menus and the side nav) needs Chrome 108, Safari 15.4 or Firefox 101; without it the cap is dropped, so a tall overlay on a short screen scrolls with the page instead of inside itself (the side nav falls back to `vh`). `color-mix()`, `:has()` and `@container` have `@supports` fallbacks: a plainer page, not lost features. Print styles hide navigation and reset colours. `prefers-contrast: more`, `prefers-reduced-motion` and forced colours are handled.

Load `tokens.css` and `singularity.css` in `<head>`, then `singularity.js` at the end of `<body>`. It sets `window.Singularity` (`S` below), and under CommonJS `require("singularity.js")` returns the same object (a small stub, `{ version, ssr: true }`, when there is no DOM, so SSR does not throw).

## Lifecycle

| Call | What it does |
|---|---|
| `S.initAll(root)` | Wires every component under `root` (default `document`). Runs by itself on page load. Safe to call again: wired elements are skipped. One failing component or element is logged with `console.error` (name and element) and the rest still start. |
| `S.destroy(root)` | Removes listeners, observers and nodes the library added under `root`, and closes modals and popovers open inside it. With no argument it also removes every document and window listener and clears toasts and the tooltip. `initAll()` brings it all back. |
| `S.register(fn, name)` | Adds your own init, `fn(root)`, to `initAll`. `name` shows in error messages. |

```js
container.innerHTML = html;      // new markup
Singularity.initAll(container);  // wire it
Singularity.destroy(container);  // before you remove it (SPA route change)
```

`destroy` removes behaviour, not ARIA attributes. Only call it on a subtree you are removing or re-rendering.

## Data attributes (you write these)

| Attribute | On | Meaning |
|---|---|---|
| `data-sg-open="id"` | any button | Opens the modal or dialog with that id. |
| `data-sg-close` | button in a modal | Closes the modal around it. |
| `data-sg-initial` | element in a modal | Gets focus when the modal opens (or use `autofocus`). |
| `data-closable="false"`, `data-persistent` | `.sg-modal` | Scrim click and Escape no longer close it. |
| `data-sg-popover="id"` | trigger | Toggles the popover or menu with that id. |
| `data-sg-placement`, `data-sg-align` | trigger or popover | `top`, `bottom`, `start`, `end`; align `start`, `center`, `end`. |
| `data-sg-gap`, `data-sg-flip="false"`, `data-sg-same-width` | popover | Gap in px, stop flipping, match the trigger width. |
| `data-sg-open` | popover | Starts open (no focus move). |
| `data-sg-contained` | ancestor | Popovers inside stay in it instead of becoming a phone sheet. |
| `data-sg-tooltip="text"` | any element | Hover and keyboard tooltip. `data-sg-delay` in ms (default 300). |
| `data-sg-toast="title"` | button | Shows a toast on click. `data-kind`, `data-message`, `data-undo`. |
| `data-sg-spy` | `.sg-subnav` | Highlights the link of the section in view. |
| `data-sg-parent`, `data-indeterminate` | `.sg-choice__input` | Parent checkbox of a group; start indeterminate. |
| `data-sg-live` | tokenfield element | Live region for add and remove messages. |
| `data-multiple` | `.sg-accordion` | More than one item open. |
| `data-autohide` | `.sg-nav` | Hides the bar while scrolling down. |
| `data-total`, `data-page` | `.sg-pager` | Page count and current page. |
| `data-max`, `data-color` | `.sg-tokenfield` | Token limit, tag colour. |
| `data-min`, `data-max`, `data-value`, `data-locale`, `data-week-start` | `.sg-datepicker` | ISO dates (`2026-11-03`), locale, first weekday (0 to 6). |
| `data-value`, `data-keep-open` | `.sg-menu__item` | Value sent with `sg:select`; keep the popover open. |
| `data-manual` | `button.sg-tag[aria-pressed]` | You toggle it, the library does not. |

## Events

All bubble from the component element. `e.detail.component` names the source, so a `sg:change` from a select inside a tab panel is not mistaken for the tabs.

| Event | Source | `detail` |
|---|---|---|
| `sg:change` | `.sg-segmented`, `.sg-tabs`, `.sg-select`, `.sg-datepicker`, `.sg-tokenfield`, pressed `.sg-btn` | `component` plus `value`, or `index` and `id` (tabs), `values` (tokenfield), `pressed` (button) |
| `sg:open`, `sg:close` | `.sg-modal`, `.sg-dialog`, `.sg-popover` | `{}` |
| `sg:select` | `.sg-menu__item` | `component`, `item`, `menu`, `value`, `checked`, `keepOpen` |
| `sg:section` | `.sg-subnav` | `{ id, index }` |
| `sg:tag-toggle` | `button.sg-tag` | `{ pressed }` |
| `sg:tag-remove` | `.sg-tag` (cancelable) | `{ tag }` |
| `sg:pagechange`, `sg:accordion-toggle`, `sg:banner-dismiss` | pager, accordion, banner | `{ page }`, `{ trigger, open }`, `{}` |

```js
document.addEventListener("sg:change", function (e) {
  if (e.detail.component === "tabs") console.log(e.detail.index);
});
```

Escape is layered: a popover, menu, tooltip or date picker open inside a modal closes first, and the modal closes on the next press.

## Functions

**`S.toast({ title, message, kind, duration, action })`** returns `{ dismiss(), el }`. `kind` is `info`, `success`, `warning`, `danger` (`error` also works; anything else logs a warning and becomes `info`). `duration` in ms, `0` keeps it. `S.toast.clear()` removes all.
```js
var t = Singularity.toast({ title: "Saved", kind: "success" });
Singularity.toast({ title: "Deleted", action: { label: "Undo", onClick: restore } });
t.dismiss();
```

**`S.modal.open(idOrEl, opener)` / `S.modal.close(idOrEl)`**. Focus moves in, the page goes inert, focus returns to `opener`. `S.dialog` is the same for `.sg-dialog`.
```js
Singularity.modal.open("m-edit", document.activeElement);
document.getElementById("m-edit").addEventListener("sg:close", save);
Singularity.modal.close("m-edit");
```

**`S.buttonLoading(button, on, message, opts)`**. Busy state with a spinner and a polite announcement. `opts.done` plays the finish ring.
```js
Singularity.buttonLoading(btn, true, "Saving");
await save();
Singularity.buttonLoading(btn, false, "Saved", { done: true });
```

**`S.position(anchor, el, opts)`** places a fixed `el` next to `anchor`, flips and keeps it in the viewport. Returns the placement used. `opts`: `placement`, `align`, `gap`, `margin`, `sameWidth`, `flip`.
```js
el.style.position = "fixed";
var side = Singularity.position(button, el, { placement: "bottom", align: "start", gap: 8 });
el.setAttribute("data-placement", side);
```

**`S.pillGroup(group, itemSelector, selectedAttr, onSelect)`** gives a group arrow-key roving focus and a sliding thumb. Returns `{ sync }`. Used by tabs and segmented.
```js
var pg = Singularity.pillGroup(el, ".my-item", "aria-checked", function (item) { use(item); });
pg.sync();
```

**`S.popover`** `open(pop, how)`, `close(pop, refocus)`, `toggle`, `isOpen`, `reposition`. **`S.tooltip`** `show(el)`, `hide()`, `isOpen()`. **`S.menu`** `items(menu)`, `focusFirst(menu, "first" | "last" | "none")`.
```js
Singularity.popover.open(document.getElementById("pop-a"), "first");
Singularity.tooltip.show(button);
Singularity.popover.isOpen(pop);
```

**`S.emit(el, name, detail)`** dispatches a bubbling `sg:<name>` event.
```js
el.addEventListener("sg:change", function (e) { console.log(e.detail.value); });
Singularity.emit(el, "change", { component: "mine", value: 3 });
document.addEventListener("sg:change", log);  // it bubbles
```

**`S.uid(prefix)`** returns a page-unique id such as `sg-tab-3`.
```js
var id = Singularity.uid("field");
input.id = id;
label.setAttribute("for", id);
```

**`S.version`** is the library version string, the same number as in the file header.
```js
console.log(Singularity.version);              // "0.1.0"
var ok = Singularity.version === "0.1.0";      // pin it in your app
// the same number is in the header of singularity.css and singularity.js
```

## Text and languages: `S.strings`

Every built-in word lives in `Singularity.strings`. Replace keys at any time; new text uses them. `{n}`, `{total}`, `{x}`, `{min}`, `{max}` are filled in. `S.t(key, vars)` reads one.
```js
Singularity.strings.today = "Heute";
Singularity.strings.pageOf = "Seite {n} von {total}";
Singularity.strings.showHidden = "{n} ausgeblendete Ebenen anzeigen";
```
Keys: `prevMonth nextMonth today chooseDate calendar dateInvalid dateRange dateMin dateMax prevPage nextPage page pageOf pagination dismiss notifications undo restored info success warning danger showHidden remove added removed duplicate limit`. Month and weekday names come from `Intl` using `data-locale`, or `<html lang>`.
