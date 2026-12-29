# Singularity Vue catalogue

Generated from the Vue sources and each spec.json. Do not edit by hand. Import from `@singularity-ds/vue`. If a component, prop or slot is not listed here, it does not exist.

Setup, once, in the app entry: `import "@singularity-ds/vue/styles.css"`, and set `data-theme="accretion"` and `data-mode="dark"` (or `light`) on `<html>`.
Nothing imports the vanilla singularity.js. Behaviour (keyboard, focus, aria) lives in the components.

## Avatar (atom)
A round picture, initials or icon for a person or thing. A group stacks avatars and ends with a +N count.

Import: `import {  } from "@singularity-ds/vue"`

Do: Show the full name nearby, or give the avatar an aria-label with it. | Keep one colour per person everywhere. | End a group with +N after about five avatars. | Keep initials as the fallback behind an image.
Do not: A status dot or badge on the avatar. | Colour to carry meaning. | Making an avatar clickable without a button or link around it. | Stretching it. It stays a circle at its size.
Keyboard (built in, do not re-implement): None: Not interactive. Wrap in a button or link to act.

## Button (atom)
The action control. Four variants, three sizes, and icon-only, toggle, link, full-width and group forms.

Import: `import { SgButton } from "@singularity-ds/vue"`

### SgButton
Props:
```ts
{
  variant?: "primary" | "secondary" | "ghost" | "danger";
  size?: "sm" | "md" | "lg";
  /** Square button for one icon. Needs an aria-label. */
  icon?: boolean;
  loading?: boolean;
  /** Renders an anchor instead of a button. */
  href?: string;
  type?: "button" | "submit" | "reset";
}
```
Slots: `default`

Do: One primary per view. | Start labels with a verb, sentence case, one to three words. | Secondary is the normal action. Ghost is for toolbars and dense rows. | Danger is for destructive actions, with a confirm step.
Do not: Two primaries side by side. | A button for navigation. Use a link. | Changing the label while loading. | Danger as the only cancel.
Keyboard (built in, do not re-implement): Tab: Moves to the button. Skips disabled buttons | Enter: Presses a button or follows a link | Space: Presses a button or flips a toggle

## Choice (atom)
Checkbox, radio and switch share one anatomy. Checkbox for several on, radio for exactly one, switch for an immediate change. Groups add a legend, helper and error text, a required mark and a parent checkbox with a mixed state.

Import: `import { SgChoice, SgChoiceGroup } from "@singularity-ds/vue"`

### SgChoice
Props:
```ts
{
  type?: "check" | "radio" | "switch";
  /** One line under the label. */
  hint?: string;
  /** Value of a radio, or the member a checkbox adds to an array model. */
  value?: string | number;
  invalid?: boolean;
  /** Forces the focus or hover look, for documentation. */
  state?: "hover" | "focus";
}
```
v-model: `unknown`
v-model:indeterminate: `boolean`
Slots: `default`, `hint`

### SgChoiceGroup
Props:
```ts
{
  /** Renders a fieldset with this legend. Use it for radios and related checkboxes. */
  legend?: string;
  layout?: "column" | "row";
  /** Shared name of the radios inside. Generated when left out. */
  name?: string;
}
```
v-model: `unknown`
Slots: `default`

Do: Checkbox when several can be on. | Radio group when exactly one must be chosen, with a safe default. | Switch only when the change applies at once.
Do not: A checkbox for a single immediate action. | A radio group for more than seven options (use select). | A switch inside a form that needs Save.
Keyboard (built in, do not re-implement): Space: Toggles a checkbox or switch; selects the focused radio | Arrow keys: Move and select in a radio group (wraps) | Tab: One stop per checkbox or switch, one per radio group

## Field (atom)
Text field, search field, text area and native select. The label sits inside and floats up on focus or value. Helper, error and warning text sit below.

Import: `import { SgField } from "@singularity-ds/vue"`

### SgField
Props:
```ts
{
  /** Always visible, never replaced by a placeholder. */
  label: string;
  /** "search" adds the magnifier and the clear button; "textarea" and "select" switch the control. Anything else is a native input type. */
  type?: string;
  helper?: string;
  /** Says what is wrong and how to fix it. Marks the field invalid. */
  error?: string;
  /** Adds the counter. */
  maxlength?: number | string;
  /** Forces the hover or focus look, for documentation. */
  state?: "hover" | "focus";
  clearLabel?: string;
}
```
v-model: `string`
Events:
```ts
{ clear: [] }
```
Slots: `default`, `helper`

Do: Label as a noun: Work email. | Helper text for format hints. No placeholders. | Validate on leaving, then on every change once an error shows. | Say how to fix the error.
Do not: A placeholder as the label. | An error before the person leaves the field. | Disabling without saying why nearby. | Fields wider than needed (max 40ch for text).
Keyboard (built in, do not re-implement): Tab: Moves in and out. In a search field the next stop is the clear button | Typing: Label floats up on the first character | Esc: Clears a search field. Elsewhere nothing. Fields never trap focus | Enter: On the clear button: empties the field and returns focus to it

## Layout (atom)
A container and column grid: 4 columns on phone, 8 on tablet, 12 on desktop and wide. Margins and gutters use the space scale. Helpers: nav clearance, readable column, stacks, field pairs, action bar.

Import: `import {  } from "@singularity-ds/vue"`

Do: Wrap every page in one sg-container with sg-grid inside. | Give every child a phone span. Add tablet, desktop or wide only where the layout changes. | Test at 393, 834, 1194, 1470 and 1728 wide. | Use space tokens between items inside a cell.
Do not: Hard-code a column width, margin or gutter in px. | Write a new @media query for layout. Use span classes. | Nest sg-container. | Reorder content visually away from reading order.
Keyboard (built in, do not re-implement): n/a: No interaction. DOM order is reading order.

## Tag (atom)
A small label with a rounded outline and a coloured leading glyph: a hash for text, an icon or avatar for others. Colour only marks the category. Tags can be removable or filter toggles.

Import: `import { SgTag } from "@singularity-ds/vue"`

### SgTag
Props:
```ts
{
  color?: "neutral" | "ember" | "blue" | "violet" | "cyan" | "fuchsia" | "slate";
  size?: "sm" | "md";
  /** Adds a remove button. Emits `remove`. */
  removable?: boolean;
  /** Accessible name of the remove button; defaults to "Remove" plus the tag text. */
  removeLabel?: string;
  /** Renders a toggle button. Use v-model:pressed. */
  selectable?: boolean;
  pressed?: boolean;
  disabled?: boolean;
}
```
Events:
```ts
{ remove: []; "update:pressed": [value: boolean] }
```
Slots: `default`, `icon`

Do: One colour per category, product-wide. | One or two words per tag. | Profile tag for a person, avatar inside.
Do not: Show status (success, error). Use a banner or status message. | Use red or green. They are reserved. | Put long text or two actions in one tag.
Keyboard (built in, do not re-implement): Tab: Moves to a remove button or a filter tag | Space, Enter: Toggles a filter tag; removes on a remove button | Delete, Backspace: On a remove button, removes the tag

## Tooltip (atom)
A short label that names or explains one control. It opens on hover (after a delay) or keyboard focus, closes on Escape, and never holds anything required.

Import: `import { SgTooltip, vSgTooltip } from "@singularity-ds/vue"`

### SgTooltip
Slots: `default`

Do: Name an icon-only control or add one short phrase, in one or two lines. | Put essentials in visible text.
Do not: Put required information, links or buttons in it. | Rely on hover. Touch has none. | Explain a disabled control. Write the reason beside it.
Keyboard (built in, do not re-implement): Tab / focus: Shows at once (keyboard focus only) | Escape: Dismisses, focus stays

## Accordion (molecule)
A stack of headings that each show or hide a section. Single mode keeps one open; multiple lets several stay open. Numbered adds 01, 02, 03.

Import: `import {  } from "@singularity-ds/vue"`

Do: Write titles that say what is inside. | Use single mode when sections compete for attention, multiple when people compare. | Open the first section by default when most people need it. | Keep each panel short. Link out for long content.
Do not: Hiding the content people need to finish a task. | Nesting an accordion, or a long form, inside a section. | Titles like 'More' or 'Details'. | An accordion for two or three short items. Show them.
Keyboard (built in, do not re-implement): Tab: Moves between headers and open content | Enter, Space: Opens or closes the focused section | Down arrow, Up arrow: Next or previous header; wraps | Home, End: First or last header

## Banner (molecule)
A message that sits in the page until it is dealt with or dismissed. Four kinds: neutral, success, warning, error. An icon and a hidden word carry the kind.

Import: `import {  } from "@singularity-ds/vue"`

Do: Use it for page or account news people should not miss. | Give one title, one short sentence and one clear action. | Pick the kind by what happened: success, warning, error or neutral. | Place it at the top of the content it is about.
Do not: Using it for a result that fades away. Use a toast. | Stacking more than two banners. | Making an error dismissible while it remains. | Colour or the icon alone to carry the kind. Keep the hidden word.
Keyboard (built in, do not re-implement): Tab: Action, then dismiss | Enter, Space: Activates the focused button

## Breadcrumbs (molecule)
Shows where a page sits in the hierarchy and a way back up. Five or more levels hide the middle behind a button. On phones only a back link shows.

Import: `import { SgBreadcrumbs } from "@singularity-ds/vue"`

### SgBreadcrumbs
Props:
```ts
{
/** Ancestors first. The last item is the current page: plain text with aria-current, never a link. */
items: BreadcrumbItem[];
}
```
Slots: `item`

Do: Show the real hierarchy, not click history. | Match page titles.
Do not: Use it as the only navigation. | Show it on top-level pages. | Make the current page a link.
Keyboard (built in, do not re-implement): Tab: Each link and the overflow button is a stop | Enter / Space on the overflow button: Shows hidden levels, focuses the first

## Card (molecule)
A bounded container for one idea. One large target when interactive.

Import: `import { SgCard } from "@singularity-ds/vue"`

### SgCard
Props:
```ts
{
  size?: "sm" | "md" | "lg";
  variant?: "default" | "flat";
  /** Makes the whole card one target: a link with `href`, otherwise a button. Never put buttons inside. */
  interactive?: boolean;
  href?: string;
  /** Interactive and unavailable. Renders a plain element with aria-disabled, no tab stop. */
  disabled?: boolean;
  loading?: boolean;
}
```
v-model:pressed: `boolean | undefined`
Slots: `default`, `body`, `eyebrow`, `footer`, `header`, `media`, `title`

Do: One idea and one primary action per card. | Place it on the page background.
Do not: A card inside a card. Use flat sections or a divider. | A clickable card with several buttons.
Keyboard (built in, do not re-implement): Tab: Interactive card is one stop. Its own buttons are separate | Enter / Space: Activates an interactive card

## Date picker (molecule)
A date field with a calendar. People type or pick a date, with the same value. Built on the field, so the label floats the same way.

Import: `import { SgDatepicker } from "@singularity-ds/vue"`

### SgDatepicker
Props:
```ts
{
  /** Floating label text. Not used when inline. */
  label?: string;
  help?: string;
  /** ISO dates, yyyy-mm-dd. Days outside the range are disabled and the field says why. */
  min?: string;
  max?: string;
  /** 0 is Sunday, 1 is Monday. */
  weekStart?: number;
  /** BCP 47 tag for month and day names and the shown format. Defaults to the page language, else en-US. */
  locale?: string;
  /** Shows the calendar without a field. */
  inline?: boolean;
  id?: string;
  disabled?: boolean;
  readonly?: boolean;
}
```
v-model: `string | null`

Do: Let people type the date. | Show the format in the helper text. | When only some days are valid, set min and max and say so. | Name the date in the label: Due date, not Date.
Do not: Use it for far-past dates like a birth date. | Disable days without saying why. | Use it on phones when the native input is enough. | Use two pickers for a range without checking the order.
Keyboard (built in, do not re-implement): Arrow Down in the field: Open on the selected day | Enter in the field: Read and format the typed date | Arrow keys: Move one day or week | Home, End: First or last day of the week | Page Up, Page Down: Month; with Shift, year | Enter, Space: Choose the focused day | Esc: Close, focus to the field | Tab: Month buttons, day grid, Today, then on

## Menu (molecule)
A list of actions or choices in rows. It works alone or inside a popover.

Import: `import {  } from "@singularity-ds/vue"`

Do: Use it for actions on one thing: edit, share, delete. | Put the riskiest action last, after a divider. | Keep row text to a few words. | Add group labels past seven rows.
Do not: Forms, long text or buttons in a row. Use a popover. | Submenus more than one level deep. | Picking a form value. Use Select. | Hiding an unavailable row. Disable it and explain nearby.
Keyboard (built in, do not re-implement): Arrow Down / Up: Next or previous row. Wraps | Home / End: First or last row | Type letters: Jump to a row starting with them | Enter / Space: Choose the row. Toggles a checkbox. Opens a submenu | Arrow Right (Left in right-to-left): Open a submenu and enter it | Arrow Left or Escape: Close a submenu, back to its row | Escape: In a popover: close, focus returns to the button | Tab: Leave the menu. Closes a popover

## Pagination (molecule)
Moves through a numbered set. First, last and neighbours of the current page always show. On phones it shrinks to previous, 'Page 4 of 20' and next.

Import: `import { SgPagination } from "@singularity-ds/vue"`

### SgPagination
Props:
```ts
{
  /** Number of pages. */
  total: number;
  size?: "sm" | "md";
}
```
v-model:page: `number`

Do: Show the total nearby ('241 results'). | Keep the page in the URL.
Do not: Use it for a handful of items. | Combine it with infinite scroll.
Keyboard (built in, do not re-implement): Tab: Each control is a stop | Enter / Space: Goes to the page; focus stays on it

## Popover (molecule)
A panel that opens next to a button and holds a menu or content. It flips sides when short on room and is a bottom sheet on phones.

Import: `import {  } from "@singularity-ds/vue"`

Do: Use it for a few options or a little content. | Give content popovers a short title. | Keep it under about 24rem wide.
Do not: Use it for something that must be answered. Use a dialog. | Put a long form in it. Use a modal. | Stack popovers.
Keyboard (built in, do not re-implement): Enter / Space on the button: Open, focus moves in | Arrow Down / Up on the button: With a menu: open on first or last row | Escape: Close, focus returns to the button | Tab out: Close; focus moves on

## Segmented control (molecule)
A single-choice switch between views of the same content. Two to six segments, labelled or icon only. A pill slides to the choice.

Import: `import { SgSegmented } from "@singularity-ds/vue"`

### SgSegmented
Props:
```ts
{
  /** Two to five items with short labels. */
  items: SgSegmentedItem[];
  size?: "sm" | "md" | "lg";
  /** Fills the row; items share width. */
  block?: boolean;
}
```
v-model: `string`
Events:
```ts
{ change: [value: string] }
```

Do: Two to six options, one or two word labels. | Use it when options swap a view or setting in place.
Do not: Page navigation. Use the nav or Tabs. | Actions. Each segment is a choice, not a button.
Keyboard (built in, do not re-implement): Tab: One stop, on the selected item | Arrow Left/Right: Moves and selects; wraps | Home, End: First or last item

## Select (molecule)
A form field that picks one option from a list. It opens menu rows in a popover. To pick several, use the token field.

Import: `import { SgSelect } from "@singularity-ds/vue"`

### SgSelect
Props:
```ts
{
  options: SgSelectOption[];
  /** Floating label text. */
  label: string;
  /** Multi-select: the list stays open and the model is a string[]. */
  multiple?: boolean;
  /** Renders the hidden input that carries the value in a form (multi is comma separated). */
  name?: string;
  /** Id of the trigger, so the label and outside labels resolve. */
  id?: string;
  disabled?: boolean;
}
```
v-model: `string | string[]`

Do: Use it for five or more options, or when some are unavailable. | Keep option text to one line. | Show an error line saying what to do.
Do not: Use it for two or three options. Use radios. | Put interactive content inside options. | Use it for multiple choice or actions. Use the token field or a menu.
Keyboard (built in, do not re-implement): Enter, Space, Arrow Down: Open on the chosen option (first if empty) | Arrow Up: Open on the last option | Arrow Up / Down: Move between options | Home, End: First or last option | Type letters: Closed: open on match. Open: next match | Enter / Space: Choose; focus returns to the field | Escape: Close, no change | Tab: Close, move on

## Tabs (molecule)
Switches between panels of one page. Same selected pill as the segmented control, with real panels. Tabs can show a count or be disabled.

Import: `import { SgTabs } from "@singularity-ds/vue"`

### SgTabs
Props:
```ts
{
/** One tab per panel, in the same order. Panel content goes in the slot named by `key` (or the index). */
tabs: SgTabItem[];
/** Accessible name of the tab list. */
label?: string;
}
```
v-model: `number`
Events:
```ts
{ change: [detail: { index: number; id: string }] }
```
Slots: `default`

Do: Keep labels to one or two words and the set to seven or fewer. | Keep panels peers.
Do not: Tabs for steps in a flow. | Hiding required fields in an unselected tab. | Nesting tabs.
Keyboard (built in, do not re-implement): Tab: Into the tab list (selected tab), then the panel | Arrow Left/Right: Move to and show the next tab; wraps; skips disabled | Home, End: First or last tab

## Toast (molecule)
A short message about something that just happened. It never blocks. Success and info go after 5 seconds, errors stay, and up to three stack.

Import: `import { SgToast, SgToaster, useToast } from "@singularity-ds/vue"`

### SgToast
Props:
```ts
{
  kind?: ToastKind;
  title: string;
  message?: string;
  action?: { label: string };
}
```
Events:
```ts
{ dismiss: []; action: [] }
```

### SgToaster

Do: Confirm in one line. Offer Undo for reversible deletes. | Keep titles under five words.
Do not: Use a toast for something that needs action. Use Dialog, Modal or inline. | Stack more than three. | Put a form or long text inside. | Rely on the timer for important actions. Not everyone can pause it.
Keyboard (built in, do not re-implement): Tab: Reaches the action and dismiss button | Escape: Dismisses the focused toast; focus returns | Hover or focus: Pauses the timer; leaving resumes it (1.5 s minimum)

## Token field (molecule)
A field that turns typed or pasted text into removable tags, for free-form lists.

Import: `import { SgTokenfield } from "@singularity-ds/vue"`

### SgTokenfield
Props:
```ts
{
  label: string;
  /** Helper text under the field. */
  help?: string;
  /** Maximum number of tokens; 0 means no limit. The input hides at the limit. */
  max?: number;
  /** Tag colour for tokens. */
  color?: "neutral" | "ember" | "blue" | "violet" | "cyan" | "fuchsia" | "slate";
  id?: string;
}
```
v-model: `string[]`

Do: Use it for open lists. For a fixed list, use select with multiple. | Add on Enter or comma, and accept pasted lists. | Say the limit in the helper text when you set data-max. | Name the field in its label, such as Email addresses.
Do not: More than about twenty tokens, without an overflow plan. | Validating on every keystroke. Validate on add.
Keyboard (built in, do not re-implement): Enter, comma: Adds the typed text | Backspace on empty input: Removes the last token | Tab to a remove button, Enter: Removes that token | Paste: Splits on commas and new lines

## Dialog (organism)
A short question that stops the page until answered. It has a title, one or two sentences and one or two buttons, and never scrolls. For forms, use Modal.

Import: `import {  } from "@singularity-ds/vue"`

Do: Ask one question in the title; state the result in the text. | Name buttons after the result: Delete project, Keep project. | Use the destructive variant when data is lost.
Do not: Put a form, list or long text inside. Use Modal. | Open it for news. Use a toast or banner. | Use OK or Yes when a clearer verb fits. | Stack dialogs.
Keyboard (built in, do not re-implement): Tab / Shift+Tab: Between the buttons only | Escape: Same as cancel | Open: Focus on the safest action; close returns to the opener | Click on the dimmed page: Nothing. Answer with a button

## Footer (organism)
Closes every page. A brand block and three link groups that fold to two columns, then one, plus a quiet legal row.

Import: `import { SgFooter, SgLogo } from "@singularity-ds/vue"`

### SgFooter
Props:
```ts
{
  /** Logo and legal row only, for sites that already have a side nav. */
  slim?: boolean;
  /** Where the logo links to. */
  href?: string;
  /** Link groups. Use the `groups` slot for custom markup. */
  groups?: SgFooterGroup[];
  /** Legal line. Use the `legal` slot for custom content. */
  legal?: string;
  version?: string;
}
```
Slots: `description`, `groups`, `legal`, `name`

### SgLogo

Do: Repeat the same footer on every page. | Keep the legal line honest and short.
Do not: Put the only copy of a primary action here. | Add a newsletter form without a purpose.
Keyboard (built in, do not re-implement): Tab: Each link is a stop, in reading order

## Modal (organism)
A window that holds a task: a form, settings or long content. It blocks the page until closed. Only the body scrolls. For a short yes or no, use Dialog.

Import: `import { SgModal } from "@singularity-ds/vue"`

### SgModal
Props:
```ts
{
  size?: "sm" | "md" | "lg";
  /** `confirm` drops the close button and footer rule, and starts focus on the safe action. */
  variant?: "default" | "confirm";
  /** Blocks Escape and scrim dismissal. Use only for work in progress. */
  persistent?: boolean;
  /** Rendered as the labelled heading. Use the `header` slot for custom markup. */
  title?: string;
  description?: string;
}
```
v-model: `boolean`
Events:
```ts
{ open: []; close: [] }
```
Slots: `default`, `footer`, `header`

Do: Use it for a task that must finish first: edit, create, confirm. | Name footer buttons after the result: Save changes. | Keep the title short.
Do not: Open a modal from a modal. | Show information. Use a page, panel or toast. | Ask a quick yes or no. Use Dialog. | Run a multi-step flow. Use a page.
Keyboard (built in, do not re-implement): Tab / Shift+Tab: Cycles inside the modal only | Escape: Closes it (not when closable is false) | Open: Focus goes to first field or action; closing returns it | Scrollable body: Tab stop so arrows and Page Down scroll

## Nav (organism)
A floating pill for site navigation. It hides on scroll down and returns on scroll up. Below 48rem it becomes a menu. The secondary nav is a sticky section strip with scroll-spy.

Import: `import { SgNav, SgSubnav } from "@singularity-ds/vue"`

### SgNav
Props:
```ts
{
  /** Hide on scroll down, show on scroll up. Never hides while focus is inside or the menu is open. */
  autohide?: boolean;
  brandHref?: string;
  /** Accessible name of the links landmark. */
  linksLabel?: string;
  /** Accessible name of the mobile menu toggle. */
  menuLabel?: string;
}
```
v-model:open: `boolean`
Slots: `actions`, `brand`, `links`

### SgSubnav
Props:
```ts
{
  items: SgSubnavItem[];
  /** Marks the link whose section is in view while scrolling. */
  spy?: boolean;
  label?: string;
}
```
v-model:current: `string`

Do: Five links or fewer, one primary action. | Use the secondary nav for sections of one long page.
Do not: Put forms or search results in the bar. | Use the secondary nav for site sections. | Hide the nav while the menu is open.
Keyboard (built in, do not re-implement): Tab: Brand, links, actions, toggle | Escape: Closes the mobile menu, focus returns to the toggle | Focus inside: Never auto-hides

## Side nav (organism)
A fixed left column that holds the site tree: brand, collapsible groups, small caps labels and top-level links. On small screens it moves behind a Browse button.

Import: `import { SgSidenav, SgSidenavGroup, SgSidenavLabel, SgSidenavLink, SgSidenavTop } from "@singularity-ds/vue"`

### SgSidenav
Props:
```ts
{
  brandHref?: string;
  /** Name of the open page, shown on the mobile Browse button. */
  currentLabel?: string;
  toggleLabel?: string;
}
```
v-model:open: `boolean`
Slots: `default`, `brand`

### SgSidenavGroup
Props:
```ts
{ title: string }
```
v-model:open: `boolean`
Slots: `default`

### SgSidenavLabel
Slots: `default`

### SgSidenavLink
Props:
```ts
{
href?: string;
/** Marks the open page with aria-current="page". */
current?: boolean;
/** Placeholder entry: plain text, not a tab stop. */
disabled?: boolean;
}
```
Slots: `default`

### SgSidenavTop
Props:
```ts
{ href: string; current?: boolean }
```
Slots: `default`

Do: Open the group with the current page. | Keep labels to the real hierarchy.
Do not: Nest groups more than one level. | Make a disabled entry look like a link.
Keyboard (built in, do not re-implement): Tab: Each group heading and link is a stop | Enter or Space: Opens or closes a group | Enter: Follows a link
