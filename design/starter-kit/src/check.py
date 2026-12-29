#!/usr/bin/env python3
"""Singularity page checker. Standard library only.

Usage:  python3 singularity/check.py page.html [more.html] [--json]

Reads an HTML file and reports mistakes that break Singularity pages:
wrong includes, bad theme attributes, unknown classes and tokens, raw colours
and pixel sizes, missing labels, broken modals and more.
Exit code 0 = no issues, 1 = issues found, 2 = could not run.
"""
import difflib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

THEMES = ("accretion", "blue", "aurora")
MODES = ("dark", "light")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
PRIMITIVE = re.compile(
    r"^--(?:(?:ember|red|orange|amber|yellow|lime|green|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-\d+"
    r"|gray-[a-z]+-\d+|white-\d+|black-a\d+|white-a\d+|umber-a\d+|ink-a\d+)$"
)
NAMED = set(
    "white black red green blue yellow orange purple pink gray grey silver gold navy teal cyan magenta lime maroon olive "
    "aqua fuchsia brown beige ivory tan coral salmon crimson indigo violet turquoise lavender khaki orchid plum snow".split()
)
COLOR_PROPS = ("color", "background", "background-color", "border", "border-color", "outline", "outline-color", "fill", "stroke",
               "box-shadow", "text-shadow", "caret-color", "accent-color", "border-top", "border-bottom", "border-left", "border-right")
OVERLAYS = ("sg-modal", "sg-dialog", "sg-popover")
ALIASES = {c: "sg-sr-only" for c in ("sg-visually-hidden", "sg-visuallyhidden", "sg-screenreader", "sg-screen-reader", "sg-sronly", "sg-a11y-hidden", "sg-hidden-visually")}
SVG_COLOR_ATTRS = ("fill", "stroke", "stop-color", "flood-color", "lighting-color")
KEEP = {"none", "currentcolor", "inherit", "transparent", "context-fill", "context-stroke"}
EXTERNAL_SRC = ("img", "source", "video", "audio", "iframe", "track", "embed", "object")
BUTTON_VARIANTS = ("sg-btn--primary", "sg-btn--secondary", "sg-btn--ghost", "sg-btn--danger")


class Node:
    def __init__(self, tag, attrs, line, parent):
        self.tag, self.attrs, self.line, self.parent = tag, attrs, line, parent
        self.children, self.text = [], []

    @property
    def classes(self):
        return (self.attrs.get("class") or "").split()

    def has(self, c):
        return c in self.classes

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()

    def ancestors(self):
        n = self.parent
        while n is not None:
            yield n
            n = n.parent


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {}, 0, None)
        self.cur = self.root
        self.styles, self.scripts, self.comments = [], [], []
        self.doctype = False

    def handle_decl(self, decl):
        if decl.lower().startswith("doctype"):
            self.doctype = True

    def handle_comment(self, data):
        self.comments.append((self.getpos()[0], data.strip()))

    def handle_starttag(self, tag, attrs):
        n = Node(tag, {k: (v if v is not None else "") for k, v in attrs}, self.getpos()[0], self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        n = Node(tag, {k: (v if v is not None else "") for k, v in attrs}, self.getpos()[0], self.cur)
        self.cur.children.append(n)

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.text.append(data)
        if self.cur.tag == "style":
            self.styles.append((self.getpos()[0], data))
        elif self.cur.tag == "script":
            self.scripts.append((self.getpos()[0], data, self.cur))


def find_assets(here):
    for d in (here, *[p / "design" / "dist" for p in (here, *here.parents)]):
        if (d / "singularity.css").is_file() and (d / "tokens.css").is_file():
            return d
    return None


class Assets:
    def __init__(self, folder):
        css = (folder / "singularity.css").read_text(encoding="utf-8", errors="ignore")
        tok = (folder / "tokens.css").read_text(encoding="utf-8", errors="ignore")
        js_path = folder / "singularity.js"
        js = js_path.read_text(encoding="utf-8", errors="ignore") if js_path.is_file() else ""
        self.classes = set(re.findall(r"\.(sg-[A-Za-z0-9_-]+)", css))
        self.tokens = set(re.findall(r"(--[A-Za-z0-9-]+)\s*:", tok))
        self.props = self.tokens | set(re.findall(r"(--[A-Za-z0-9-]+)\s*:", css))
        self.data_attrs = set(re.findall(r"data-sg-[a-z-]+", js)) if js else None
        self.api = set(re.findall(r"\bS\.([A-Za-z]+)\s*=", js)) | set(re.findall(r"Singularity\.([A-Za-z]+)\s*=", js)) if js else None


def text_of(n):
    out = ["".join(n.text).strip()]
    for c in n.children:
        if c.tag in ("svg", "script", "style") or "hidden" in c.attrs or c.attrs.get("aria-hidden") == "true":
            continue
        if c.tag == "img" and c.attrs.get("alt"):
            out.append(c.attrs["alt"])
        out.append(text_of(c))
    return " ".join(x for x in out if x).strip()


def lint(src, assets, base=None, fragment=False):
    issues = []

    def add(rule, line, msg, fix):
        issues.append({"line": line, "rule": rule, "message": msg, "fix": fix})

    t = Tree()
    t.feed(src)
    t.close()
    nodes = list(t.root.walk())[1:]
    by_tag = lambda tag: [n for n in nodes if n.tag == tag]
    ids = {}
    for n in nodes:
        i = n.attrs.get("id")
        if i:
            if i in ids:
                add("duplicate-id", n.line, 'The id "%s" is used twice.' % i, "Give every element a different id.")
            ids.setdefault(i, n)
    label_for = {n.attrs["for"] for n in nodes if n.tag == "label" and n.attrs.get("for")}
    for n in nodes:
        if n.tag == "label" and n.attrs.get("for") and n.attrs["for"] not in ids:
            add("label-target", n.line, 'This label points to id "%s", which does not exist.' % n.attrs["for"], "Make the for value match the id of its input.")

    gaps = [c[len("singularity-gap:"):].strip() for _, c in t.comments if c.lower().startswith("singularity-gap:")]

    # ---------- page level ----------
    if not fragment:
        html = next((n for n in nodes if n.tag == "html"), None)
        if html is None:
            add("no-html", 1, "There is no <html> tag.", 'Start with <!doctype html><html lang="en" data-theme="accretion" data-mode="dark">.')
        else:
            th, mo = html.attrs.get("data-theme"), html.attrs.get("data-mode")
            if th not in THEMES:
                add("theme", html.line, "The <html> tag has %s." % ('data-theme="%s", which is not a theme' % th if th else "no data-theme"),
                    'Add data-theme="accretion", "blue" or "aurora" to <html>.')
            if mo not in MODES:
                add("mode", html.line, "The <html> tag has %s." % ('data-mode="%s", which is not a mode' % mo if mo else "no data-mode"),
                    'Add data-mode="dark" or "light" to <html>. Without both attributes the page has no colours.')
            if not html.attrs.get("lang"):
                add("lang", html.line, "The <html> tag has no lang.", 'Add lang="en" (or your language).')
        if not any(n.tag == "meta" and n.attrs.get("name") == "viewport" for n in nodes):
            add("viewport", 1, "There is no viewport meta tag, so phones show a tiny page.", 'Add <meta name="viewport" content="width=device-width, initial-scale=1"> in <head>.')
        if not any(n.tag == "title" and "".join(n.text).strip() for n in nodes):
            add("title", 1, "The page has no <title>.", "Add <title>Your page name</title> in <head>.")
        links = [n for n in nodes if n.tag == "link" and "stylesheet" in (n.attrs.get("rel") or "")]
        hrefs = [(n.attrs.get("href", ""), n) for n in links]
        tok = [h for h in hrefs if h[0].split("?")[0].endswith("tokens.css")]
        sg = [h for h in hrefs if h[0].split("?")[0].endswith("singularity.css")]
        if not tok:
            add("include-tokens", 1, "tokens.css is not linked.", 'Add <link rel="stylesheet" href="singularity/tokens.css"> in <head>, before singularity.css.')
        if not sg:
            add("include-css", 1, "singularity.css is not linked.", 'Add <link rel="stylesheet" href="singularity/singularity.css"> in <head>, after tokens.css.')
        if tok and sg and hrefs.index(tok[0]) > hrefs.index(sg[0]):
            add("include-order", tok[0][1].line, "tokens.css is linked after singularity.css.", "Put the tokens.css link first.")
        for h, n in hrefs + [(s.attrs.get("src", ""), s) for s in by_tag("script") if s.attrs.get("src")]:
            if re.match(r"^(https?:)?//", h):
                add("external", n.line, "This page loads %s from the internet." % h, "Remove it. Singularity works offline and does not need other libraries.")
            elif base is not None and h and not h.startswith(("data:", "#")) and not (base / h.split("?")[0]).is_file():
                add("include-missing", n.line, "The file %s does not exist next to this page." % h,
                    "Fix the path. It is relative to this HTML file (from a subfolder use ../singularity/...).")
        scripts = [s for s in by_tag("script") if s.attrs.get("src", "").split("?")[0].endswith("singularity.js")]
        if not scripts:
            add("include-js", 1, "singularity.js is not included, so tabs, modals and toasts will not work.", 'Add <script src="singularity/singularity.js"></script> just before </body>.')
        elif any(any(a.tag == "head" for a in s.ancestors()) and "defer" not in s.attrs for s in scripts):
            add("script-position", scripts[0].line, "singularity.js is in <head> without defer.", "Move it to the end of <body>, or add defer.")
        if len(by_tag("h1")) != 1:
            add("one-h1", (by_tag("h1")[1].line if len(by_tag("h1")) > 1 else 1), "The page has %d <h1> headings (it needs exactly 1)." % len(by_tag("h1")),
                "Keep one <h1> for the page title. Use <h2> for sections.")
        body = next((n for n in nodes if n.tag == "body"), None)
        if body is not None:
            if not any(n.tag == "main" for n in nodes):
                add("main", body.line, "There is no <main> element.", 'Wrap the page content in <main class="sg-container sg-page" id="main">.')
            conts = [n for n in nodes if n.has("sg-container")]
            if not conts:
                add("layout-container", body.line, "There is no sg-container, so the page has no layout.", 'Use <main class="sg-container sg-page"><div class="sg-grid">...</div></main>.')
            for c in conts:
                if any(a.has("sg-container") for a in c.ancestors()):
                    add("layout-nested-container", c.line, "An sg-container is inside another sg-container.", "Use one sg-container per page.")
            for g in [n for n in nodes if n.has("sg-grid")]:
                if not any(a.has("sg-container") for a in g.ancestors()):
                    add("layout-grid-outside", g.line, "sg-grid is not inside an sg-container.", "Put the sg-grid inside the sg-container.")
                for c in g.children:
                    if not any(k.startswith("sg-col-") for k in c.classes):
                        add("layout-span", c.line, "A direct child of sg-grid has no column span.", 'Add a span such as class="sg-col-full" or "sg-col-4 sg-col-tablet-4 sg-col-desktop-6".')
            if conts and not any(n.has("sg-grid") for n in nodes):
                add("layout-grid", conts[0].line, "The page has an sg-container but no sg-grid.", "Add <div class=\"sg-grid\"> inside it and give each child a sg-col-* span.")
            if any(n.has("sg-nav") for n in nodes):
                m = next((n for n in nodes if n.tag == "main"), None)
                if m is not None and not m.has("sg-page"):
                    add("layout-page", m.line, "The page has a nav bar but <main> has no sg-page, so the title will sit under the nav.", 'Use <main class="sg-container sg-page">.')

    # ---------- classes, attributes ----------
    for n in nodes:
        for c in n.classes:
            if c.startswith("sg-") and c not in assets.classes:
                m = [ALIASES[c]] if c in ALIASES and ALIASES[c] in assets.classes else difflib.get_close_matches(c, sorted(assets.classes), 1, 0.6)
                add("unknown-class", n.line, 'The class "%s" does not exist.' % c,
                    ('Did you mean "%s"? ' % m[0] if m else "") + "Only use classes listed in components.md. If nothing fits, mark a gap (see AGENTS.md).")
        for a, v in n.attrs.items():
            if re.match(r"^on[a-z]+$", a):
                add("inline-handler", n.line, "Inline event handler %s on <%s>." % (a, n.tag), "Remove it. Use data-sg-open, data-sg-close, or addEventListener in a <script>.")
            if a.startswith("data-sg-") and assets.data_attrs is not None and a not in assets.data_attrs:
                m = difflib.get_close_matches(a, sorted(assets.data_attrs), 1, 0.7)
                add("unknown-data-attr", n.line, "%s is not a Singularity attribute." % a, ('Did you mean "%s"? ' % m[0] if m else "") + "Check components.md.")
            if a == "href" and v.strip().lower().startswith("javascript:"):
                add("inline-handler", n.line, "A javascript: link.", "Use a <button type=\"button\"> and addEventListener.")
        mv = [v for v in BUTTON_VARIANTS if v in n.classes]
        if len(mv) > 1:
            add("button-variant", n.line, "A button has two variants: %s." % ", ".join(mv), "Pick one.")
        if "hidden" in n.attrs and n.attrs["hidden"].lower() == "false":
            add("hidden-false", n.line, 'hidden="false" still hides the element.', "Remove the hidden attribute to show it.")
        if n.tag in EXTERNAL_SRC and re.match(r"^\s*(https?:)?//", n.attrs.get("src", "")):
            add("external", n.line, "This <%s> loads %s from the internet." % (n.tag, n.attrs["src"].strip()), "Use a file inside the project (an img needs alt), or an inline SVG. Singularity works offline.")
        for a in SVG_COLOR_ATTRS:
            v = n.attrs.get(a, "").strip()
            if v and v.lower() not in KEEP and not v.lower().startswith(("var(", "url(")) and (re.match(r"^(#[0-9a-fA-F]{3,8}|(rgb|hsl|hwb|oklch|oklab|lab|lch)a?\()", v, re.I) or v.lower() in NAMED):
                add("raw-colour", n.line, "Raw colour %s in the %s attribute of <%s>." % (v, a, n.tag), 'Use %s="currentColor" and set the colour with a token, for example color: var(--text-primary).' % a)
        if n.tag == "img" and "alt" not in n.attrs:
            add("img-alt", n.line, "This image has no alt text.", 'Add alt="what it shows", or alt="" if it is decoration.')

    # ---------- css: <style> blocks and style="" ----------
    local_props = set()
    chunks = [(ln, css, "style") for ln, css in t.styles] + [(n.line, "x{%s}" % n.attrs["style"], "inline") for n in nodes if n.attrs.get("style")]
    for _, css, _k in chunks:
        local_props |= set(re.findall(r"(--[A-Za-z0-9-]+)\s*:", css))
    for ln, css, kind in chunks:
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        for m in re.finditer(r"@media([^{]*)\{", css):
            if re.search(r"width|height", m.group(1)):
                add("page-media-query", ln, "A media query on size (%s)." % m.group(1).strip(), "Do not write layout media queries. Use sg-grid and sg-col-* spans; the grid responds on its own.")
        plain = re.sub(r"url\([^)]*\)", "url()", css)
        plain = re.sub(r"@media[^{]*\{", "{", plain)
        for m in re.finditer(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|hwb|oklch|oklab|lab|lch)\([^)]*\)?", plain, re.I):
            add("raw-colour", ln, "Raw colour %s." % re.sub(r"\s+", " ", m.group(0)).strip(), "Use a colour token, for example var(--text-primary), var(--bg-card) or var(--border-subtle).")
        for m in re.finditer(r"(?<![\w.#-])(\d*\.?\d+)px", re.sub(r"var\([^)]*\)", "var()", plain), re.I):
            if m.group(1) not in ("0", "1", "2"):
                add("raw-px", ln, "Raw size %spx." % m.group(1), "Use a space, radius or control token, for example var(--space-16). Only 0, 1 and 2px may be written directly.")
        for m in re.finditer(r"z-index\s*:\s*(\d+)", plain):
            if int(m.group(1)) > 2:
                add("raw-z-index", ln, "Raw z-index %s." % m.group(1), "Use a layer token, for example var(--layer-dropdown).")
        for m in re.finditer(r"([a-z-]+)\s*:\s*([^;{}]+)", plain):
            prop, val = m.group(1).lower(), re.sub(r"var\([^)]*\)", " ", m.group(2))
            if prop in COLOR_PROPS:
                for w in re.findall(r"[a-zA-Z]+", val):
                    if w.lower() in NAMED:
                        add("raw-colour", ln, 'Colour name "%s" in %s.' % (w, prop), "Use a colour token such as var(--text-primary).")
            if kind == "inline" and prop == "display" and val.strip().lower().startswith("none"):
                add("hidden-attr", ln, "display:none in a style attribute.", "Use the hidden attribute instead: <div hidden>.")
            if kind == "inline" and prop == "visibility" and val.strip().lower().startswith("hidden"):
                add("hidden-attr", ln, "visibility:hidden in a style attribute.", "Use the hidden attribute instead.")
        for v in set(re.findall(r"var\(\s*(--[A-Za-z0-9-]+)", css)):
            if PRIMITIVE.match(v):
                add("primitive-token", ln, "%s is a primitive colour token. It does not change with the theme." % v,
                    "Use a semantic token such as --text-primary, --bg-card, --fill-primary or --status-danger (see tokens.md).")
            elif v not in assets.props and v not in local_props and not v.startswith("--sg-"):
                m = difflib.get_close_matches(v, sorted(assets.tokens), 1, 0.7)
                add("unknown-token", ln, "%s is not a Singularity token." % v, ('Did you mean "%s"? ' % m[0] if m else "") + "Only use tokens listed in tokens.md.")

    # ---------- scripts ----------
    for ln, code, node in t.scripts:
        if node.attrs.get("src"):
            continue
        for m in re.finditer(r"Singularity\.([A-Za-z_]+)", code):
            if assets.api is not None and m.group(1) not in assets.api:
                near = difflib.get_close_matches(m.group(1), sorted(assets.api), 1, 0.6)
                add("unknown-api", ln, "Singularity.%s does not exist." % m.group(1), ('Did you mean "%s"? ' % near[0] if near else "") + "Check components.md for the JS API.")

    # ---------- fields and names ----------
    def named(n):
        a = n.attrs
        if a.get("aria-label", "").strip() or a.get("aria-labelledby", "").strip():
            return True
        if a.get("id") and a["id"] in label_for:
            return True
        if any(x.tag == "label" for x in n.ancestors()):
            return True
        return False

    for n in nodes:
        if n.tag in ("input", "textarea", "select"):
            typ = n.attrs.get("type", "text").lower()
            if n.tag == "input" and typ in ("hidden", "submit", "button", "reset", "image"):
                continue
            if not named(n):
                add("unlabelled-field", n.line, "This <%s> has no label." % n.tag, 'Add <label for="its-id"> (inside .sg-field__control) or aria-label. Never use a placeholder as the label.')
            if n.has("sg-field__input") and n.tag in ("input", "textarea") and n.attrs.get("placeholder") != " ":
                add("field-placeholder", n.line, "sg-field__input needs placeholder=\" \" (one space).", 'Set placeholder=" ". The label floats; real placeholder text would overlap it.')
        if n.tag in ("button", "a") and (n.tag == "button" or n.attrs.get("href") is not None):
            if not (named(n) or text_of(n)):
                add("unnamed-control", n.line, "This %s has no accessible name (icon only?)." % ("button" if n.tag == "button" else "link"),
                    'Add aria-label="What it does", for example aria-label="Close".')

    # ---------- cards ----------
    for n in nodes:
        if n.has("sg-card") and any(a.has("sg-card") for a in n.ancestors()):
            add("nested-card", n.line, "A card is inside another card.", "Never nest cards. Inside one card, use a divider or sg-stack.")

    # ---------- buttons ----------
    groups = {}
    for n in nodes:
        if n.has("sg-btn--primary"):
            if any(a.has("sg-nav") for a in n.ancestors()):
                continue
            ov = next((a for a in n.ancestors() if any(a.has(o) for o in OVERLAYS)), None)
            groups.setdefault(id(ov) if ov else 0, []).append(n)
    for k, g in groups.items():
        if len(g) > 1:
            add("one-primary", g[1].line, "There are %d primary buttons in one view." % len(g), "Keep one sg-btn--primary per view (the page, or each modal/dialog). Make the others sg-btn--secondary or sg-btn--ghost.")

    # ---------- overlays ----------
    opens = {}
    for n in nodes:
        v = n.attrs.get("data-sg-open")
        if v and not any(n.has(o) for o in OVERLAYS):
            opens.setdefault(v, []).append(n)
            tgt = ids.get(v)
            if tgt is None or not any(tgt.has(o) for o in ("sg-modal", "sg-dialog")):
                add("open-target", n.line, 'data-sg-open="%s" points to nothing.' % v, "Give a modal or dialog this id: <div class=\"sg-modal\" id=\"%s\" hidden>." % v)
        pv = n.attrs.get("data-sg-popover")
        if pv:
            tgt = ids.get(pv)
            if tgt is None or not tgt.has("sg-popover"):
                add("popover-target", n.line, 'data-sg-popover="%s" points to nothing.' % pv, 'Add <div class="sg-popover" id="%s" hidden>.' % pv)
    page_js = " ".join(code for _, code, s in t.scripts if not s.attrs.get("src"))
    for n in nodes:
        is_modal, is_dialog = n.has("sg-modal"), n.has("sg-dialog")
        if not (is_modal or is_dialog or n.has("sg-popover")):
            continue
        d = n.walk()
        cls = lambda c: [x for x in n.walk() if x.has(c)]
        kind = "modal" if is_modal else "dialog" if is_dialog else "popover"
        inline = n.has("sg-modal--inline") or n.has("sg-dialog--inline")
        if not inline and "hidden" not in n.attrs and "data-sg-open" not in n.attrs:
            add("overlay-not-hidden", n.line, "This %s has no hidden attribute, so it is open when the page loads." % kind, "Add hidden: <div class=\"sg-%s\" id=\"...\" hidden>." % kind)
        if kind == "popover":
            continue
        if not n.attrs.get("id"):
            add("overlay-id", n.line, "This %s has no id." % kind, "Add id=\"...\" and open it with data-sg-open=\"that-id\".")
        elif not inline and n.attrs["id"] not in opens and n.attrs["id"] not in page_js and not fragment:
            add("overlay-no-trigger", n.line, "Nothing opens this %s." % kind, 'Add a button with data-sg-open="%s".' % n.attrs["id"])
        need = ["__scrim", "__panel", "__title"] + (["__body", "__footer"] if is_modal else ["__desc", "__actions"])
        for part in need:
            if not cls("sg-%s%s" % (kind, part)):
                add("%s-anatomy" % kind, n.line, "The %s is missing sg-%s%s." % (kind, kind, part), "Copy the %s markup from components.md." % kind)
        if is_modal:
            closable = n.attrs.get("data-closable") != "false"
            closers = [c for c in n.walk() if "data-sg-close" in c.attrs]
            if closable and not [c for c in closers if c.has("sg-modal__close") or c.attrs.get("aria-label")]:
                add("modal-close", n.line, "The modal has no close button.", 'Add <button type="button" class="sg-btn sg-btn--ghost sg-btn--icon sg-modal__close" data-sg-close aria-label="Close">...</button> in the header.')
            if not closers and closable is False and not page_js:
                add("modal-close", n.line, "A modal that cannot be closed has no button that closes it.", "Add a footer button with data-sg-close.")
            foot = cls("sg-modal__footer")
            if foot:
                btns = [b for b in foot[0].walk() if b.tag in ("button", "a")]
                if not btns:
                    add("modal-footer", foot[0].line, "The modal footer has no buttons.", "Add a secondary and a primary button.")
                if len(btns) > 3:
                    add("modal-footer", foot[0].line, "The modal footer has %d buttons." % len(btns), "Use one to three.")
                if len(btns) > 1 and btns[0].has("sg-btn--primary"):
                    add("button-order", btns[0].line, "The primary button comes first in the footer.", "Put the secondary (Cancel) button first and the primary button last.")
        if is_dialog:
            acts = cls("sg-dialog__actions")
            if acts:
                btns = [b for b in acts[0].walk() if b.tag in ("button", "a")]
                if not 1 <= len(btns) <= 2:
                    add("dialog-actions", acts[0].line, "The dialog has %d buttons." % len(btns), "A dialog has one or two buttons. For more, use a modal.")
                if len(btns) > 1 and btns[0].has("sg-btn--primary"):
                    add("button-order", btns[0].line, "The primary button comes first in the dialog.", "Put the cancel button first and the confirm button last.")
            if any(x.tag in ("input", "textarea", "select", "form") for x in n.walk()):
                add("dialog-form", n.line, "A form field is inside a dialog.", "A dialog only asks a yes or no question. Use sg-modal for forms.")
            if any(x.tag == "h1" for x in n.walk()):
                add("overlay-heading", n.line, "An <h1> is inside the dialog.", "Use the sg-dialog__title element (an h2).")

    # ---------- tabs ----------
    for tabs in [n for n in nodes if n.has("sg-tabs")]:
        tb = [x for x in tabs.walk() if x.has("sg-tabs__tab")]
        pn = [x for x in tabs.walk() if x.has("sg-tabs__panel")]
        if len(tb) != len(pn):
            add("tabs-panels", tabs.line, "There are %d tabs but %d panels." % (len(tb), len(pn)), "Give every tab one sg-tabs__panel, in the same order.")
        if sum(1 for x in tb if x.attrs.get("aria-selected") == "true") != 1:
            add("tabs-selected", tabs.line, "Exactly one tab needs aria-selected=\"true\".", "Mark the first tab selected and the others aria-selected=\"false\".")

    if not fragment and not nodes:
        add("empty", 1, "The file is empty.", "Start from examples/page-skeleton.html.")
    issues.sort(key=lambda i: (i["line"], i["rule"]))
    return issues, gaps


def main(argv):
    as_json = "--json" in argv
    files = [a for a in argv if not a.startswith("--")]
    if not files or "--help" in argv or "-h" in argv:
        print("Usage: python3 singularity/check.py page.html [more.html] [--json]")
        return 2
    folder = find_assets(Path(__file__).resolve().parent)
    if folder is None:
        print("Cannot find singularity.css and tokens.css next to check.py. Keep check.py inside the singularity folder.")
        return 2
    assets = Assets(folder)
    total, report = 0, []
    for f in files:
        p = Path(f)
        if not p.is_file():
            print("Cannot read %s. Check the file name." % f)
            return 2
        issues, gaps = lint(p.read_text(encoding="utf-8", errors="replace"), assets, base=p.resolve().parent)
        total += len(issues)
        report.append({"file": f, "issues": issues, "gaps": gaps})
    if as_json:
        print(json.dumps({"ok": total == 0, "count": total, "files": report}, indent=2))
    else:
        for r in report:
            if len(files) > 1:
                print("== %s" % r["file"])
            for i in r["issues"]:
                print("LINE %d: %s Fix: %s" % (i["line"], i["message"], i["fix"]))
            for g in r["gaps"]:
                print("NOTE: gap marked: %s (built from tokens, not part of the system)." % g)
        print("OK: 0 issues" if total == 0 else "%d issue%s" % (total, "" if total == 1 else "s"))
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
