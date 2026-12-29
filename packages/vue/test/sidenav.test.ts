import { describe, it, expect, beforeEach } from "vitest";
import { h, nextTick } from "vue";
import { mountVue, parity } from "./helpers";
import { SgSidenav, SgSidenavGroup, SgSidenavLink, SgSidenavLabel, SgSidenavTop } from "../src/sidenav";

const LOGO = `<svg viewBox="0 0 64 64" fill="currentColor" aria-hidden="true"><path d="M 0.8 33.3 C 4.3 34 7.5 35 10.2 35 C 18.2 35 27.84 34.8 30.4 34.4 C 25.9 33.2 15.38 32.1 15.88 28.5 A 16.5 16.5 0 0 1 47.12 25.4 L 54.03 25.4 A 23 23 0 0 0 9 31.6 C 8.95 32.9 5.5 33.3 0.8 33.3ZM 63.2 30.7 C 59.7 30 56.5 29 53.8 29 C 45.8 29 36.16 29.2 33.6 29.6 C 38.1 30.8 48.62 31.9 48.12 35.5 A 16.5 16.5 0 0 1 16.88 38.6 L 9.97 38.6 A 23 23 0 0 0 55 32.4 C 55.05 31.1 58.5 30.7 63.2 30.7Z"/></svg>`;

const tree = () => [
  h(SgSidenavGroup, { title: "Components", open: true }, {
    default: () => [
      h(SgSidenavLabel, null, { default: () => "Atoms" }),
      h(SgSidenavLink, { href: "#", current: true }, { default: () => "Button" }),
      h(SgSidenavLink, { href: "#" }, { default: () => "Field" }),
      h(SgSidenavLabel, null, { default: () => "Molecules" }),
      h(SgSidenavLink, { href: "#" }, { default: () => "Tabs" }),
    ],
  }),
  h(SgSidenavGroup, { title: "Standards" }, {
    default: () => [
      h(SgSidenavLink, { href: "#" }, { default: () => "Forms" }),
      h(SgSidenavLink, { disabled: true }, { default: () => "More coming soon..." }),
    ],
  }),
  h(SgSidenavTop, { href: "#" }, { default: () => "Build with AI" }),
];

const mountTree = (props: Record<string, unknown> = {}) =>
  mountVue(SgSidenav, { brandHref: "#", currentLabel: "Button", "aria-label": "Example", ...props }, { default: tree });

describe("SgSidenav parity with the catalogue markup", () => {
  it("brand, two groups, a top-level link", () => {
    const { expected, actual } = parity(
      `<nav class="sg-sidenav" aria-label="Example"><a class="sg-sidenav__brand" href="#">${LOGO}<span>Singularity</span></a><button type="button" class="sg-sidenav__toggle" aria-expanded="false" aria-controls="sg-ex-tree">Browse <span class="sg-sidenav__current">Button</span></button><div class="sg-sidenav__tree" id="sg-ex-tree"><details class="sg-sidenav__group" open><summary class="sg-sidenav__summary">Components</summary><ul class="sg-sidenav__list"><li class="sg-sidenav__label">Atoms</li><li><a class="sg-sidenav__link" href="#" aria-current="page">Button</a></li><li><a class="sg-sidenav__link" href="#">Field</a></li><li class="sg-sidenav__label">Molecules</li><li><a class="sg-sidenav__link" href="#">Tabs</a></li></ul></details><details class="sg-sidenav__group"><summary class="sg-sidenav__summary">Standards</summary><ul class="sg-sidenav__list"><li><a class="sg-sidenav__link" href="#">Forms</a></li><li><span class="sg-sidenav__link" aria-disabled="true">More coming soon...</span></li></ul></details><a class="sg-sidenav__top" href="#">Build with AI</a></div></nav>`,
      mountTree(),
    );
    expect(actual).toBe(expected);
  });
});

describe("SgSidenav behaviour", () => {
  beforeEach(() => {
    document.body.innerHTML = "";
  });

  it("toggle flips aria-expanded and data-open, and controls the tree", async () => {
    const host = mountTree();
    const nav = host.querySelector<HTMLElement>(".sg-sidenav")!;
    const t = host.querySelector<HTMLButtonElement>(".sg-sidenav__toggle")!;
    expect(t.getAttribute("aria-expanded")).toBe("false");
    expect(t.getAttribute("aria-controls")).toBe(host.querySelector(".sg-sidenav__tree")!.id);
    t.click();
    await nextTick();
    expect(t.getAttribute("aria-expanded")).toBe("true");
    expect(nav.getAttribute("data-open")).toBe("true");
    t.click();
    await nextTick();
    expect(t.getAttribute("aria-expanded")).toBe("false");
  });

  it("open round trips through v-model:open", () => {
    const seen: boolean[] = [];
    mountTree({ open: false, "onUpdate:open": (v: boolean) => seen.push(v) })
      .querySelector<HTMLButtonElement>(".sg-sidenav__toggle")!
      .click();
    expect(seen).toEqual([true]);
    const open = mountTree({ open: true });
    expect(open.querySelector(".sg-sidenav")!.getAttribute("data-open")).toBe("true");
  });

  it("groups are details elements; open reflects the prop", () => {
    const g = mountTree().querySelectorAll<HTMLDetailsElement>("details.sg-sidenav__group");
    expect(g[0].open).toBe(true);
    expect(g[1].open).toBe(false);
  });

  it("a native group toggle updates v-model:open", () => {
    const seen: boolean[] = [];
    const host = mountVue(SgSidenavGroup, { title: "G", "onUpdate:open": (v: boolean) => seen.push(v) });
    const d = host.querySelector<HTMLDetailsElement>("details")!;
    d.open = true;
    d.dispatchEvent(new Event("toggle"));
    expect(seen).toEqual([true]);
  });

  it("current page is aria-current=page; a disabled entry is plain text and not a link", () => {
    const host = mountTree();
    expect(host.querySelectorAll('[aria-current="page"]').length).toBe(1);
    const dis = host.querySelector('[aria-disabled="true"]')!;
    expect(dis.tagName).toBe("SPAN");
    expect(dis.hasAttribute("href")).toBe(false);
    expect(dis.getAttribute("tabindex")).toBeNull();
  });

  it("top-level link can be current", () => {
    const host = mountVue(SgSidenavTop, { href: "#", current: true }, { default: () => "x" });
    expect(host.querySelector(".sg-sidenav__top")!.getAttribute("aria-current")).toBe("page");
  });

  it("omits the current label span when none is given", () => {
    const host = mountTree({ currentLabel: undefined });
    expect(host.querySelector(".sg-sidenav__current")).toBeNull();
  });
});
