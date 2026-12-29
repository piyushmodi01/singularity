"""Builds the AI-agent kit into design/starter-kit/build/.

Reads components/*/spec.json, the component CSS and JS, tokens/tokens.json and
design/dist. Writes AGENTS.md (+ CLAUDE.md, .cursorrules), singularity/components.md,
components-compact.md, components.json, tokens.md, rules.md, check.py, examples/,
VERSION, and copies the CSS, JS and fonts so build/ is a runnable kit.
make_starter.py then adds build/ to the starter zip.
Standard library only. Idempotent: build/ is rebuilt from scratch."""
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from docs_copy import NOT_YET, GAP_MARK  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "design" / "starter-kit"
SRC, OUT = KIT / "src", KIT / "build"
DIST = ROOT / "design" / "dist"
COMP = ROOT / "components"

spec_ = importlib.util.spec_from_file_location("sg_check", SRC / "check.py")
check = importlib.util.module_from_spec(spec_)
spec_.loader.exec_module(check)

VOID = set("area base br col embed hr img input link meta source track wbr".split())

# Order is by how often an agent needs it. The top of components.md holds the cheat sheet and a contents list with line numbers.
PRIORITY = ["layout", "button", "field", "card", "modal", "dialog", "toast", "choice", "select", "tabs", "nav", "banner", "tag",
            "segmented", "menu", "popover", "tooltip", "accordion", "datepicker", "tokenfield", "pagination", "breadcrumbs",
            "avatar", "sidenav", "footer"]

BTN_ICON_CLOSE = '<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>'

# use: when to use. no: NOT for. md: markup items. js: init and API notes. Items in md are
# ("spec", example_index, [child indexes] or None, wrapper class or None) or a literal string.
APP_SHELL = ('<div class="sg-sidenav-layout"><nav class="sg-sidenav" aria-label="App"><a class="sg-sidenav__brand" href="#overview"><span>Northwind</span></a>'
             '<button type="button" class="sg-sidenav__toggle" aria-expanded="false" aria-controls="app-tree">Browse <span class="sg-sidenav__current">Overview</span></button>'
             '<div class="sg-sidenav__tree" id="app-tree"><a class="sg-sidenav__top" href="#overview" aria-current="page">Overview</a>'
             '<details class="sg-sidenav__group" open><summary class="sg-sidenav__summary">Work</summary><ul class="sg-sidenav__list"><li><a class="sg-sidenav__link" href="#projects">Projects</a></li></ul></details></div></nav>'
             '<main class="sg-container" id="main"><header style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: var(--space-16); padding-block: var(--space-24);"><h1>Overview</h1>'
             '<span class="sg-avatar sg-avatar--md" role="img" aria-label="Maya Chen"><span class="sg-avatar__initials" aria-hidden="true">MC</span></span></header>'
             '<div class="sg-grid"><section class="sg-card sg-col-4 sg-col-tablet-4 sg-col-desktop-6" aria-labelledby="h-a"><h2 class="sg-card__title" id="h-a">Open</h2><p class="sg-card__body">12 projects.</p></section></div></main></div>')

META = {
    "accordion": dict(use="Show or hide sections of related content, such as an FAQ.", no="Navigation, or content people must see at once (use a card or tabs).", md=[("spec", 0, None, None)],
                      js="Auto. One section open at a time; add data-multiple on the root to allow several."),
    "avatar": dict(use="Show a person or thing as initials, an image or an icon.", no="Status dots, or a clickable control by itself (put the avatar inside a button).", md=[("spec", 0, [2], None), ("spec", 3, [0], None)],
                   js="None needed for initials. A broken image falls back to the initials by itself."),
    "banner": dict(use="A message that stays in the page until it is handled or dismissed (neutral, success, warning, error).", no="Confirming an action that just happened (use a toast) or a question (use a dialog).", md=[("spec", 0, None, None)],
                   js="Auto. The close button hides the banner and fires sg:banner-dismiss."),
    "breadcrumbs": dict(use="Show where a page sits in a hierarchy of three or more levels.", no="Browser-history style back links, or pages less than three levels deep.", md=[("spec", 0, None, None)],
                        js="Auto. Five or more levels collapse the middle; phones show a back link."),
    "button": dict(use="Any action: save, delete, open something. Use a link (a.sg-btn) to go to another page.", no="Navigation (use a link), or as a clickable div.", md=[("spec", 0, None, None), ("spec", 3, [1], None), ("spec", 4, None, None)],
                   js="Auto. Singularity.buttonLoading(button, true) shows a spinner and sets aria-busy; buttonLoading(button, false, 'Saved', {done: true}) stops it and announces the message."),
    "card": dict(use="Group one idea: a summary, a form section, a project. One large target when interactive (a.sg-card--interactive).", no="Nesting inside another card, or a page section with no boundary needed.",
                 md=[("spec", 0, None, None), ("spec", 1, None, None)], js="None (CSS only)."),
    "choice": dict(use="Checkbox (several on), radio (exactly one), switch (applies at once).", no="Picking from more than seven options (use a select) or free text (use a token field).",
                   md=[("spec", 0, [0, 1], "sg-choice-group"), ("spec", 3, None, None), ("spec", 5, [0], "sg-choice-group")], js="Auto. A parent checkbox with data-sg-parent shows a mixed state by itself."),
    "datepicker": dict(use="Pick or type one date.", no="Date ranges or times (not built yet: a gap), or a birth year only (use a field).", md=[("spec", 0, None, None)],
                       js="Auto. Set the value with data-value (YYYY-MM-DD). Listen for sg:change on the wrapper; detail.value is the date."),
    "dialog": dict(use="A short yes or no question that must be answered now: confirm, discard, delete.", no="Forms, long text or anything that scrolls (use a modal). News (use a toast).",
                   md=['<button type="button" class="sg-btn sg-btn--secondary" data-sg-open="dlg-leave">Leave page</button>', ("spec", 0, [1], "top")],
                   js="Auto. Open with data-sg-open=\"id\" on any button; close with data-sg-close on a button inside. In code: Singularity.dialog.open(id, openerElement), Singularity.dialog.close(id). Events sg:open, sg:close."),
    "field": dict(use="Text input, search, text area or native select with a floating label.", no="Choosing one of a few options (use radios or a select component), or several tags (use a token field).",
                  md=[("spec", 0, None, None), ("spec", 8, None, None), ("spec", 7, None, None), ("spec", 4, None, None)],
                  js="Auto. Counter, search clear button and floating label are handled for you. Mark an error with data-invalid=\"true\" on .sg-field, aria-invalid on the input, and text in .sg-field__error."),
    "footer": dict(use="Close every page: brand, link groups and a quiet legal row.", no="Page actions or navigation that belongs in the nav bar.",
                   md=['<footer class="sg-footer sg-footer--slim"><div class="sg-footer__legal"><span>Company name, 2026</span></div></footer>'], js="None (CSS only)."),
    "layout": dict(use="Every page: container, grid, spans, and helpers for readable columns, stacks, field pairs and the action bar.", no="Component internals. Never write your own page layout or media queries.",
                   md=['<main class="sg-container sg-page" id="main"><div class="sg-grid"><div class="sg-col-full"><div class="sg-readable sg-stack sg-stack--section"><header><h1>Title</h1><p class="lead">One sentence.</p></header><section class="sg-card" aria-labelledby="h-a"><h2 class="sg-card__title" id="h-a">Section</h2><p class="sg-card__body">Content.</p></section></div></div></div></main>',
                       '<div class="sg-container"><div class="sg-grid"><section class="sg-card sg-col-4 sg-col-tablet-8 sg-col-desktop-8"><h2 class="sg-card__title">Main</h2></section><aside class="sg-card sg-col-4 sg-col-tablet-8 sg-col-desktop-4"><h2 class="sg-card__title">Side</h2></aside></div></div>'],
                   js="None (CSS only).", root="sg-container + sg-grid"),
    "menu": dict(use="A list of actions or choices in rows (inside a popover, or alone).", no="Site navigation (use the nav bar) or choosing a form value (use select).", md=[("spec", 4, None, None)],
                 js="Auto. Click a row and the row fires sg:select (detail.value). Add data-keep-open to a checkbox row to keep the popover open."),
    "modal": dict(use="A task that must finish before going back: a form, settings, long content.", no="A yes or no question (use a dialog), or a message (use a toast or banner).",
                  md=['<button type="button" class="sg-btn sg-btn--primary" data-sg-open="m-edit">Edit profile</button>', ("spec", 0, [1], "top")],
                  js="Auto. Open with data-sg-open=\"id\" on any button; close with data-sg-close on a button inside. In code: Singularity.modal.open(id, openerElement), Singularity.modal.close(id). Events sg:open, sg:close. data-closable=\"false\" turns off Escape and scrim dismissal (use only to protect unsaved work)."),
    "nav": dict(use="The site navigation pill at the top: brand, up to five links, one action. Also sg-subnav, a scroll-spy strip for sections of one page.", no="Breadcrumbs, a long site tree (use sidenav), or page actions.",
                md=['<header class="sg-nav" data-autohide><div class="sg-nav__bar"><a class="sg-nav__brand" href="#home">Brand</a><nav class="sg-nav__links" id="nav-links" aria-label="Primary"><a class="sg-nav__link" href="#home" aria-current="page">Home</a><a class="sg-nav__link" href="#about">About</a></nav><button type="button" class="sg-nav__toggle" aria-label="Menu" aria-controls="nav-links"><svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M2.5 5h11M2.5 11h11" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></button></div></header>'],
                js="Auto. data-autohide hides it on scroll down. Below 48rem it becomes a menu. Add sg-page to main so the title clears the bar."),
    "pagination": dict(use="Move through a numbered set of pages.", no="Infinite scroll, or fewer than three pages.", md=[("spec", 0, None, None)],
                       js="Auto. Set data-total and data-page; the component draws itself. Listen for sg:pagechange (detail.page)."),
    "popover": dict(use="A panel that opens next to a button and holds a menu or small content.", no="Essential information, or anything that must interrupt (use a dialog).",
                    md=[("spec", 1, None, None)], js="Auto. data-sg-popover=\"id\" on the button. In code: Singularity.popover.open(el) / close(el) / toggle(el). Events sg:open, sg:close."),
    "segmented": dict(use="Switch between two to six views of the same content.", no="Switching to different content (use tabs) or many options (use a select).", md=[("spec", 0, None, None)],
                      js="Auto. Listen for sg:change (detail.value)."),
    "select": dict(use="Pick one option from a list in a field.", no="Picking several (use a token field) or two to seven options on a form (radios).", md=[("spec", 0, None, None)],
                   js="Auto. A hidden input holds the value. Listen for sg:change on the .sg-select (detail.value). For a simple form on a phone, the native select in field.md may be better."),
    "sidenav": dict(use="A fixed left column for a site tree with collapsible groups. With sg-sidenav-layout it makes an app shell: side column, then a header with an avatar, then the page grid.", no="Top-level site navigation for a small site (use the nav bar).", md=[("spec", 0, None, None), APP_SHELL],
                    js="Auto. On small screens it sits behind a Browse button."),
    "tabs": dict(use="Switch between panels of one page.", no="Navigating to other pages (use links), or filters (use segmented).", md=[("spec", 0, None, None)],
                 js="Auto. One tab has aria-selected=\"true\"; panels match tabs in order. Listen for sg:change (detail.index)."),
    "tag": dict(use="A small category label. Can be removable or a filter toggle.", no="Status (red, green are reserved), or a button.", md=[("spec", 0, [0, 2, 3], None)],
                js="Auto. A filter tag is a button with aria-pressed; clicking flips it (sg:tag-toggle). A remove button fires sg:tag-remove."),
    "toast": dict(use="Confirm something that just happened (saved, copied, deleted with Undo). It never blocks.", no="Errors that need a decision (use a dialog) or messages that must stay (use a banner).",
                  md=[("spec", 0, [0, 3], None)],
                  js="Auto. data-sg-toast=\"Title\" on a button, with data-message, data-kind (info, success, warning, danger) and data-undo. In code: Singularity.toast({kind: 'success', title: 'Saved', message: 'Optional', action: {label: 'Undo', onClick: fn}, duration: 5000}); returns {dismiss()}. Singularity.toast.clear() removes all.",
                  example_js="Singularity.toast({ kind: \"success\", title: \"Saved\", message: \"Your changes are live.\" });"),
    "tokenfield": dict(use="Free-form lists that turn typed or pasted text into removable tags.", no="Picking from fixed options (use select or checkboxes).", md=[("spec", 0, None, None)],
                       js="Auto. Add data-max for a limit. Listen for sg:change (detail.values)."),
    "tooltip": dict(use="A short label that names one control. Never required information.", no="Essential content, links or anything touch users must read.",
                    md=[("spec", 0, [1], None)], js="Auto. data-sg-tooltip=\"text\" on the control; data-sg-placement (top, bottom, start, end); data-sg-delay in ms. Singularity.tooltip.show(el) / hide()."),
}

PURPOSE = {
    "bg-page": "Page background. Everything sits on it.", "bg-card": "Raised fill for a card, popover, dialog or toast.",
    "border-subtle": "Quiet divider or card outline.", "border-strong": "Stronger outline for panels and hover edges.", "border-control": "Outline of an interactive control (input, checkbox).",
    "text-primary": "Main text.", "text-muted": "Secondary text: helper text, captions, leads.", "text-disabled": "Text of a disabled control only.", "text-link": "Link text.", "text-on-primary": "Text on a --fill-primary background.",
    "control-field": "Height of a text field (56).", "control-sm": "Small control height (32).", "control-md": "Default control height (40).", "control-lg": "Large control height (48).",
    "control-selected-bg": "Fill of a selected pill (tab, segmented item).", "control-selected-text": "Text on a selected pill.",
    "fill-primary": "Fill of the primary button. Use as a background.", "fill-primary-glow": "Glow colour of the primary button. Components only.", "focus-ring": "Colour of the keyboard focus ring, and the border of a selected or highlighted card.",
    "status-danger": "Error and destructive text or outline. Status only.", "status-success": "Success. Status only.", "status-warning": "Warning. Status only.", "status-info": "Information. Status only.",
    "state-hover": "Overlay on a control while hovered.", "state-pressed": "Overlay on a control while pressed.", "state-fill-hover": "Darkening overlay on a filled control while hovered.", "state-fill-pressed": "Darkening overlay on a filled control while pressed.", "state-scrim": "Dim layer behind a modal or dialog.",
    "tag-blue": "Category colour.", "tag-cyan": "Category colour.", "tag-ember": "Category colour.", "tag-fuchsia": "Category colour.", "tag-slate": "Category colour (neutral).", "tag-violet": "Category colour.",
    "shadow-0": "No shadow: page, field, tab track.", "shadow-1": "Card.", "shadow-2": "Popover, dropdown, tooltip, toast, selected pill.", "shadow-3": "Modal, nav bar.",
    "radius-4": "Checkbox.", "radius-6": "Tooltip.", "radius-10": "Field, menu option.", "radius-14": "Card, popover, toast.", "radius-20": "Large container.", "radius-28": "Modal, dialog.", "radius-full": "Button, tag, tab, pill, switch.",
    "space-2": "Hairline gap.", "space-4": "Tight gap.", "space-8": "Gap between small controls.", "space-12": "Title to lead; small gaps.", "space-16": "Standard gap; page margin on phones.", "space-20": "Between fields; card padding.",
    "space-24": "Large gap.", "space-32": "Between sections or cards.", "space-40": "Page margin on wide screens.", "space-56": "Large section gap.", "space-72": "Largest gap.",
    "layer-sticky": "z-index of sticky bars.", "layer-nav": "z-index of the nav bar.", "layer-dropdown": "z-index of menus and popovers.", "layer-overlay": "z-index of overlays.", "layer-modal": "z-index of modals and dialogs.", "layer-toast": "z-index of toasts.",
    "layout-columns": "Read only. Number of grid columns now (4, 8 or 12).", "layout-gutter": "Read only. Gap between grid columns.", "layout-margin": "Read only. Page side margin.", "layout-max": "Read only. Container maximum width.",
    "duration-fast": "Hover and press feedback (100 ms).", "duration-base": "Default transition (180 ms).", "duration-slow": "Large transitions (280 ms).", "duration-glide": "Long, slow glide (600 ms).", "easing": "The one easing curve for every transition.",
    "font-sans": "The body and heading font.", "font-mono": "Code.",
    "glow-strength": "Internal: strength of the primary button glow. Do not use.",
}
GROUPS = [("Background", ["bg-"]), ("Border", ["border-"]), ("Text", ["text-primary", "text-muted", "text-disabled", "text-link", "text-on-primary"]),
          ("Controls", ["control-"]), ("Fill and focus", ["fill-", "focus-ring"]), ("Status (status only, never decoration)", ["status-"]),
          ("Interaction states", ["state-"]), ("Tag colours (categories, never status)", ["tag-"]), ("Shadow", ["shadow-"]), ("Radius", ["radius-"]),
          ("Space", ["space-"]), ("Layers", ["layer-"]), ("Layout (read only)", ["layout-"]), ("Motion", ["duration-", "easing"]), ("Font family", ["font-"])]


def read(p):
    return Path(p).read_text(encoding="utf-8")


def tops(html):
    """Split an HTML string into its top-level elements (start, end offsets)."""
    out, depth, start = [], 0, None
    for m in re.finditer(r"<(/?)([a-zA-Z][\w-]*)((?:[^>\"']|\"[^\"]*\"|'[^']*')*?)(/?)>", html):
        close, tag, selfc = m.group(1), m.group(2).lower(), m.group(4)
        if close:
            depth -= 1
            if depth == 0:
                out.append((start, m.end()))
        elif tag in VOID or selfc:
            if depth == 0:
                out.append((m.start(), m.end()))
        else:
            if depth == 0:
                start = m.start()
            depth += 1
    return out


def pick(spec, ex, idxs, wrap):
    html = re.sub(r'\sstyle="[^"]*"', "", spec["examples"][ex]["html"])
    html = html.replace('class="sg-card "', 'class="sg-card"').replace(" >", ">")
    html = re.sub(r'<h3 class="sg-card__title">(.*?)</h3>', r'<h2 class="sg-card__title">\1</h2>', html)
    for a, b in (("piyush@", "sam@"), ("Piyush", "Sam"), ("like name@company.com", "with a name, an @ sign and a domain")):
        html = html.replace(a, b)
    known = check.Assets(DIST).data_attrs
    html = re.sub(r'\s(data-sg-[a-z-]+)(="[^"]*")?', lambda m: m.group(0) if m.group(1) in known else "", html)
    if idxs is None:
        parts = [html[a:b] for a, b in tops(html)]
        return "".join(parts)
    top = tops(html)
    if wrap == "top":
        return "".join(html[top[i][0]:top[i][1]] for i in idxs)
    a, b = top[0]
    inner = html[a:b]
    open_end = inner.index(">") + 1
    body = inner[open_end:inner.rindex("</")]
    kids = [body[x:y] for x, y in tops(body)]
    chosen = "".join(kids[i] for i in idxs)
    return '<div class="%s">%s</div>' % (wrap, chosen) if wrap else chosen


def markup_for(name, spec):
    parts = []
    for it in META[name]["md"]:
        parts.append(it if isinstance(it, str) else pick(spec, it[1], it[2], it[3]))
    return parts


def pretty(html, width=120):
    """Indent markup. An element that fits on one line stays on one line."""
    toks = re.findall(r"<[^>]+>|[^<]+", html)
    root = ["#root", "", [], ""]
    stack = [root]
    for t in toks:
        if t.startswith("</"):
            if len(stack) > 1:
                stack[-1][3] = t
                stack.pop()
        elif t.startswith("<") and not t.startswith("<!"):
            tag = re.match(r"<([\w-]+)", t).group(1).lower()
            node = [tag, t, [], ""]
            stack[-1][2].append(node)
            if not (tag in VOID or t.endswith("/>")):
                stack.append(node)
        elif t.strip():
            stack[-1][2].append(t.strip())

    def flat(n):
        return n if isinstance(n, str) else n[1] + "".join(flat(c) for c in n[2]) + n[3]

    out = []

    def emit(n, d):
        f = flat(n)
        if isinstance(n, str) or len(f) + 2 * d <= width or n[0] == "svg":
            out.append("  " * d + f)
            return
        out.append("  " * d + n[1])
        for c in n[2]:
            emit(c, d + 1)
        out.append("  " * d + n[3])

    for c in root[2]:
        emit(c, 0)
    return "\n".join(out)


def component_data():
    specs = {}
    for p in sorted(COMP.glob("*/spec.json")):
        specs[p.parent.name] = json.loads(read(p))
    missing = [n for n in specs if n not in META] + [n for n in META if n not in specs]
    if missing:
        sys.exit("make_agent_kit: META and specs disagree: %s" % ", ".join(missing))
    assets = check.Assets(DIST)
    comps = []
    for name in PRIORITY + sorted(set(specs) - set(PRIORITY)):
        sp, meta = specs[name], META[name]
        css = read(COMP / name / (name + ".css"))
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        classes = sorted(set(re.findall(r"\.(sg-[A-Za-z0-9_-]+)", css)))
        jsf = COMP / name / (name + ".js")
        js = read(jsf) if jsf.exists() else ""
        events = sorted(set("sg:" + e for e in re.findall(r"emit\(\s*[A-Za-z_.]+\s*,\s*\"([a-z-]+)\"", js)))
        if name == "dialog":
            events = ["sg:close", "sg:open"]
        props_text = json.dumps(sp.get("props", []))
        data_attrs = sorted(set(re.findall(r"data-[a-z-]+", props_text + " ".join(meta["md"] if False else []))))
        root = meta.get("root", "." + sp["class"])
        modifiers = sorted(c for c in classes if c.startswith(sp["class"] + "--") and not c.endswith(("--static", "--inline", "--confirm")))
        snippets = markup_for(name, sp)
        TARGET = ("open-target", "popover-target")
        iss = [i for sn in snippets for i in check.lint(sn, assets, fragment=True)[0] if i["rule"] not in TARGET]
        iss += [i for i in check.lint("".join(snippets), assets, fragment=True)[0] if i["rule"] in TARGET]
        issues = ["%s: %s %s" % (name, i["message"], i["fix"]) for i in iss]
        if issues:
            sys.exit("make_agent_kit: example markup fails check.py:\n  " + "\n  ".join(issues))
        comps.append(dict(
            name=name, title=sp["title"], level=sp.get("level"), summary=sp["summary"], use=meta["use"], not_for=meta["no"],
            root_class=root.lstrip("."), classes=classes, modifiers=modifiers,
            markup=snippets, example_js=meta.get("example_js"), states=sp.get("states") or [],
            js=dict(init=("none (CSS only)" if not js else "auto on page load; after adding this markup with JavaScript call Singularity.initAll(parentElement)"),
                    notes=meta["js"], data_attributes=data_attrs, events=events),
            options=sp.get("props", []), keyboard=sp.get("keyboard", []), accessibility=sp.get("a11y", []),
            do=sp.get("do", []), dont=sp.get("dont", []), responsive=sp.get("responsive", "")))
    return comps


def modline(c):
    mods = [m[len(c["root_class"]) + 2:] if c["root_class"].startswith("sg-") and m.startswith(c["root_class"] + "--") else m for m in c["modifiers"]]
    return ", ".join("--" + m for m in mods[:9]) + (", ..." if len(mods) > 9 else "")


def md_component(c):
    L = ["### %s" % c["title"], "- Use for: %s" % c["use"], "- NOT for: %s" % c["not_for"],
         "- Root: `%s`. Modifiers: %s" % (("." + c["root_class"]) if " " not in c["root_class"] else c["root_class"], modline(c) or "none"),
         "- JS: %s" % c["js"]["notes"]]
    if c["js"]["events"]:
        L.append("- Events: %s" % ", ".join("`%s`" % e for e in c["js"]["events"]))
    for m in c["markup"]:
        L += ["```html", pretty(m), "```"]
    if c["example_js"]:
        L += ["```js", c["example_js"], "```"]
    return "\n".join(L)


def md_details(c):
    L = ["### %s" % c["title"]]
    if c["states"]:
        L.append("- States: %s" % ", ".join(c["states"]))
    if c["options"]:
        L.append("- Options:")
        for o in c["options"]:
            L.append("  - %s: %s%s" % (o[0], o[1], "" if len(o) < 3 or o[2] in ("none", "", None) else " (default: %s)" % o[2]))
    if c["keyboard"]:
        L.append("- Keyboard: " + "; ".join("%s: %s" % (k[0], k[1]) for k in c["keyboard"]))
    if c["accessibility"]:
        L.append("- Accessibility: " + " ".join(a if a.endswith(".") else a + "." for a in c["accessibility"]))
    if c["do"]:
        L.append("- Do: " + " ".join(d if d.endswith(".") else d + "." for d in c["do"]))
    if c["dont"]:
        L.append("- Avoid: " + " ".join(d if d.endswith(".") else d + "." for d in c["dont"]))
    L.append("- JS init: %s" % c["js"]["init"])
    L.append("- All classes: " + ", ".join(c["classes"]))
    return "\n".join(L)


def cheat(c):
    root = c["root_class"] if " " in c["root_class"] else "." + c["root_class"]
    s = "- **%s** `%s`" % (c["name"], root)
    if c["modifiers"]:
        s += " [%s]" % modline(c)
    return s + " : " + c["use"] + " JS: " + ("none." if c["js"]["init"].startswith("none") else "auto.")


def build_components_md(comps, version):
    L = ["# Singularity components (v%s, %d components)" % (version, len(comps)), "",
         "Copy the markup below exactly, then change the text. Use only these classes. All markup in this file passes `check.py`.",
         "Include: tokens.css, then singularity.css in `<head>`; singularity.js at the end of `<body>`. Theme goes on `<html>`: `data-theme` (accretion | blue | aurora), `data-mode` (dark | light).",
         "JS: every component starts by itself on page load. Markup you add later with JavaScript needs `Singularity.initAll(parentElement)`.",
         "Theme and mode can change at any time: `document.documentElement.setAttribute('data-mode','light')`.", "",
         "## Cheat sheet (one line per component, most used first)"]
    L += [cheat(c) for c in comps]
    L += ["", "Not built yet (mark with `%s`): %s." % (GAP_MARK, NOT_YET), "",
          "## Contents (line numbers in this file; search for the heading, for example `### Tabs`)", "- Cheat sheet: line __CHEAT__", "- App shell (side column, header with avatar): under `### Side nav`, second snippet"]
    L += ["- __TOC__" + c["name"] for c in comps]
    L += ["", "## Quick reference (markup to copy, same order)", ""]
    for c in comps:
        L += [md_component(c), ""]
    L += ["## Details (options, keyboard, accessibility, every class)", ""]
    for c in comps:
        L += [md_details(c), ""]
    lines = ("\n".join(L).rstrip() + "\n").split("\n")
    quick, details = lines.index("## Quick reference (markup to copy, same order)"), lines.index("## Details (options, keyboard, accessibility, every class)")
    where = lambda title, start: lines.index("### " + title, start) + 1
    for i, ln in enumerate(lines):
        if ln.startswith("- Cheat sheet: line "):
            lines[i] = "- Cheat sheet: line %d" % (lines.index("## Cheat sheet (one line per component, most used first)") + 1)
        if ln.startswith("- __TOC__"):
            c = next(x for x in comps if x["name"] == ln[len("- __TOC__"):])
            lines[i] = "- %s: markup line %d, details line %d" % (c["name"], where(c["title"], quick), where(c["title"], details))
    return "\n".join(lines)


def build_compact(comps, version, limit=12000):
    head = ["# Singularity compact guide (v%s)" % version,
            "Plain HTML/CSS/JS design system. Include tokens.css then singularity.css in head, singularity.js at end of body. On <html> set data-theme (accretion|blue|aurora) and data-mode (dark|light); ask the user for both.",
            "Rules: only sg- classes listed here; colours/space via var(--token) (semantic tokens: --bg-page --bg-card --text-primary --text-muted --border-subtle --fill-primary --status-danger --space-8/12/16/20/24/32 --radius-*), never hex, rgb, px (0,1,2 ok) or --ember-500 style primitives.",
            "Layout: main.sg-container.sg-page > .sg-grid > children .sg-col-4 .sg-col-tablet-N .sg-col-desktop-N (or .sg-col-full); helpers sg-readable sg-stack sg-pair sg-actionbar. No media queries.",
            "One h1, one primary button per view, no nested cards, every field labelled (input placeholder=\" \"), icon-only buttons need aria-label, no inline onclick. Danger = sg-btn--danger (outline). Confirm = Singularity.toast({kind:'success',title:'Saved'}). Yes/no = sg-dialog, form = sg-modal.",
            "Missing component (%s): tell the user in one sentence, build it simply from tokens, add %s. Never invent sg- classes." % (NOT_YET, GAP_MARK), "",
            "## Components"]
    lines = [cheat(c) for c in comps]
    text = "\n".join(head + lines) + "\n\n## Markup\n"
    blocks = []
    for c in comps:
        m = "\n".join(c["markup"])
        if len(m) <= 700 and c["name"] != "footer":
            blocks.append("### %s\n```html\n%s\n```\n" % (c["title"], m))
    for b in blocks:
        if len(text) + len(b) <= limit - 200:
            text += b
    omitted = [c["title"] for c in comps if "### %s\n" % c["title"] not in text]
    if omitted:
        text += "\nMarkup not shown here (see components.md): %s.\n" % ", ".join(omitted)
    return text


def build_tokens_md(tokens_css, tj):
    nat = lambda n: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", n)]
    names = sorted(set(re.findall(r"(--[a-z0-9-]+)\s*:", tokens_css)), key=nat)
    sem = [n for n in names if not check.PRIMITIVE.match(n)]
    L = ["# Singularity tokens", "",
         "Use tokens with `var(--name)`. Themes (`data-theme`: accretion, blue, aurora) and modes (`data-mode`: dark, light) change the values; the names never change.", "",
         "## Hard rule",
         "- Use semantic tokens only. NEVER use primitive tokens such as `--ember-500`, `--gray-warm-700`, `--blue-500`, `--red-400`, `--white-100` or `--black-a60`. They are fixed colours: the page breaks when the theme or mode changes.",
         "- Never write a hex, rgb, hsl or colour name. Never write px, except 0, 1 and 2. `check.py` flags both.",
         "- Use only the tokens listed here. If a token is not listed, it does not exist.", ""]
    used, unlisted = set(), []
    for title, prefixes in GROUPS:
        group = [n for n in sem if any((n[2:] == p) if not p.endswith("-") else n[2:].startswith(p) for p in prefixes) and n not in used]
        if not group:
            continue
        used |= set(group)
        L.append("## " + title)
        for n in group:
            note = PURPOSE.get(n[2:])
            if note is None:
                unlisted.append(n)
                note = "(no description yet)"
            L.append("- `%s`: %s" % (n, note))
        L.append("")
    L.append("## Type styles")
    L.append("Each style has three tokens: `--text-NAME-size`, `--text-NAME-line`, `--text-NAME-weight`. Use all three together.")
    for k, (size, line, weight) in tj["shape"]["type"]["scale"].items():
        L.append("- `%s`: %s px / %s px, weight %s. %s" % (k, size, line, weight, {
            "display": "Hero title.", "heading-1": "Page title (h1).", "heading-2": "Section title.", "heading-3": "Card title.", "body-lg": "Lead paragraph.",
            "body": "Default text.", "body-sm": "Small text.", "caption": "Eyebrows and captions.", "label-lg": "Large button.", "label-md": "Default button, field label.", "label-sm": "Small button."}.get(k, "")))
    typ = {n for n in sem if n.startswith("--text-") and n.rsplit("-", 1)[-1] in ("size", "line", "weight")}
    used |= typ
    L += ["", "## Page layout", "Only these classes build a layout. Do not write your own page flex, grid or media queries.",
          "- `sg-container`: centres the page, sets the side margin (16, 24, 32, 40), max width 90rem. One per page. Never nest.",
          "- `sg-grid`: 4 columns on phone, 8 from 48rem (tablet), 12 from 64rem (desktop), 12 from 90rem (wide). Goes inside `sg-container`.",
          "- `sg-col-N` (1 to 4) spans N columns from phone up. Add `sg-col-tablet-N` (1 to 8), `sg-col-desktop-N` (1 to 12), `sg-col-wide-N` (1 to 12) only where it changes. `sg-col-full` spans every column. Every direct child of `sg-grid` needs a span.",
          "- Helpers: `sg-page` (on main: clears the nav bar), `sg-readable` (centred 40rem column), `sg-stack` (20 between children), `sg-stack--section` (32), `sg-pair` (two short fields side by side from 48rem), `sg-actionbar` (sticky bottom row: Cancel left, primary right).",
          "- No page-layout media queries and no px widths. Source order is reading order: the grid never reorders it.",
          "- Test widths: 393 (phone), 834 (tablet), 1194 (desktop), 1470 and 1728 (wide).", "",
          "## Spacing guide",
          "Header to content: `--space-32`. Card to card: `--space-32`. Field to field: `--space-20`. Pair gap: `--space-16`. Inside a card: `--space-20`. Components sit on `--bg-page`; a card (`--bg-card`) never sits inside a card."]
    L += ["", "## Theme and mode", "Set both on `<html>`: `data-theme` is accretion (warm, ember), blue (cool) or aurora (violet); `data-mode` is dark or light. Switch with JavaScript by changing the attribute.", ""]
    return "\n".join(L), sem, unlisted


def main():
    version = re.search(r'S\.version\s*=\s*"([^"]+)"', read(DIST / "singularity.js")).group(1)
    tokens_css = read(DIST / "tokens.css")
    tj = json.loads(read(ROOT / "tokens" / "tokens.json"))
    comps = component_data()

    fill = lambda t: t.replace("__GAPS__", NOT_YET).replace("__GAPMARK__", GAP_MARK)
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "singularity" / "fonts").mkdir(parents=True)
    (OUT / "examples").mkdir()

    for n in ("tokens.css", "singularity.css", "singularity.js"):
        shutil.copy(DIST / n, OUT / "singularity" / n)
    for f in (DIST / "fonts").iterdir():
        shutil.copy(f, OUT / "singularity" / "fonts" / f.name)
    for f in sorted((SRC / "examples").glob("*.html")):
        shutil.copy(f, OUT / "examples" / f.name)
    shutil.copy(SRC / "check.py", OUT / "singularity" / "check.py")
    (OUT / "singularity" / "rules.md").write_text(fill(read(SRC / "rules.md")), encoding="utf-8")
    shutil.copy(ROOT / "API.md", OUT / "singularity" / "API.md")
    agents = fill(read(SRC / "AGENTS.md"))
    if len(agents.splitlines()) > 60:
        sys.exit("make_agent_kit: AGENTS.md is %d lines (max 60)" % len(agents.splitlines()))
    for n in ("AGENTS.md", "CLAUDE.md", ".cursorrules"):
        (OUT / n).write_text(agents, encoding="utf-8")
    (OUT / "VERSION").write_text(version + "\n", encoding="utf-8")

    md = build_components_md(comps, version)
    (OUT / "singularity" / "components.md").write_text(md, encoding="utf-8")
    compact = build_compact(comps, version)
    if len(compact.encode()) > 12288:
        sys.exit("make_agent_kit: components-compact.md is %d bytes (max 12288)" % len(compact.encode()))
    (OUT / "singularity" / "components-compact.md").write_text(compact, encoding="utf-8")
    (OUT / "singularity" / "components.json").write_text(json.dumps(dict(
        version=version, themes=list(check.THEMES), modes=list(check.MODES), count=len(comps),
        include=dict(head=['<link rel="stylesheet" href="singularity/tokens.css">', '<link rel="stylesheet" href="singularity/singularity.css">'], body_end='<script src="singularity/singularity.js"></script>',
                     html_attributes='data-theme="accretion|blue|aurora" data-mode="dark|light"'),
        components=comps), indent=1, ensure_ascii=False), encoding="utf-8")
    tmd, sem, unlisted = build_tokens_md(tokens_css, tj)
    (OUT / "singularity" / "tokens.md").write_text(tmd, encoding="utf-8")
    if unlisted:
        print("warn make_agent_kit: tokens without a description: " + ", ".join(unlisted))

    # examples must pass the checker from the built layout
    sys.path.insert(0, str(OUT / "singularity"))
    assets = check.Assets(OUT / "singularity")
    bad = []
    for f in sorted((OUT / "examples").glob("*.html")):
        iss, _ = check.lint(read(f), assets, base=f.parent)
        bad += ["%s line %d: %s" % (f.name, i["line"], i["message"]) for i in iss]
    if bad:
        sys.exit("make_agent_kit: examples fail check.py:\n  " + "\n  ".join(bad))
    n_files = sum(1 for p in OUT.rglob("*") if p.is_file())
    print("ok   agent kit v%s: %d components, %d semantic tokens, %d files in design/starter-kit/build, compact %d bytes"
          % (version, len(comps), len(sem), n_files, len(compact.encode())))


if __name__ == "__main__":
    main()
