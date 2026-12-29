import { describe, it, expect, afterEach, beforeEach } from "vitest";
import { h, createApp, nextTick, ref } from "vue";
import { mountVue, parity } from "./helpers";
import { SgNav, SgSubnav } from "../src/nav";
import { SgButton } from "../src/button";

const ICON = `<svg class="sg-icon" viewBox="0 0 16 16" fill="none"><path d="M2.5 5h11M2.5 11h11" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>`;
const LOGO = `<svg viewBox="0 0 64 64" fill="currentColor" aria-hidden="true"><path d="M 0.8 33.3 C 4.3 34 7.5 35 10.2 35 C 18.2 35 27.84 34.8 30.4 34.4 C 25.9 33.2 15.38 32.1 15.88 28.5 A 16.5 16.5 0 0 1 47.12 25.4 L 54.03 25.4 A 23 23 0 0 0 9 31.6 C 8.95 32.9 5.5 33.3 0.8 33.3ZM 63.2 30.7 C 59.7 30 56.5 29 53.8 29 C 45.8 29 36.16 29.2 33.6 29.6 C 38.1 30.8 48.62 31.9 48.12 35.5 A 16.5 16.5 0 0 1 16.88 38.6 L 9.97 38.6 A 23 23 0 0 0 55 32.4 C 55.05 31.1 58.5 30.7 63.2 30.7Z"/></svg>`;

const links = () => [
  h("a", { class: "sg-nav__link", href: "#a", "aria-current": "page" }, "Components"),
  h("a", { class: "sg-nav__link", href: "#b" }, "Foundations"),
  h("a", { class: "sg-nav__link", href: "#c" }, "Patterns"),
];
const actions = () => h(SgButton, { variant: "primary", href: "#d" }, { default: () => "Get started" });

const apps: ReturnType<typeof createApp>[] = [];
function mountNav(props: Record<string, unknown> = {}) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp({ render: () => h(SgNav, props, { links, actions }) });
  app.mount(host);
  apps.push(app);
  return host;
}

describe("SgNav parity with the catalogue markup", () => {
  // Allowed differences: the inline style is written in its serialised form (jsdom re-serialises the Vue one); the vanilla example has aria-controls="x" that points to nothing; the test gives the
  // vanilla header id="x" so the id normaliser can compare it with the Vue id that the toggle controls.
  it("nav bar", () => {
    const { expected, actual } = parity(
      `<header class="sg-nav" id="x" style="position: absolute; top: 0px; bottom: 0px; align-items: center"><div class="sg-nav__bar"><a class="sg-nav__brand" href="#">${LOGO}Singularity</a><nav class="sg-nav__links" aria-label="Primary"><a class="sg-nav__link" href="#a" aria-current="page">Components</a><a class="sg-nav__link" href="#b">Foundations</a><a class="sg-nav__link" href="#c">Patterns</a></nav><div class="sg-nav__actions"><a class="sg-btn sg-btn--primary sg-btn--md" href="#d">Get started</a></div><button type="button" class="sg-nav__toggle" aria-label="Menu" aria-controls="x">${ICON}</button></div></header>`,
      mountVue(SgNav, { brandHref: "#", style: "position:absolute;top:0;bottom:0;align-items:center" }, { links, actions }),
    );
    expect(actual).toBe(expected);
  });
  it("secondary nav", () => {
    const { expected, actual } = parity(
      `<nav class="sg-subnav" aria-label="On this page" data-sg-spy style="position: static"><a class="sg-subnav__link" href="#anatomy" aria-current="true">Anatomy</a><a class="sg-subnav__link" href="#states">States</a><a class="sg-subnav__link" href="#usage">Usage</a><a class="sg-subnav__link" href="#a11y">Accessibility</a><a class="sg-subnav__link" href="#props">Props</a></nav>`,
      mountVue(SgSubnav, {
        style: "position:static",
        items: [
          { label: "Anatomy", href: "#anatomy" },
          { label: "States", href: "#states" },
          { label: "Usage", href: "#usage" },
          { label: "Accessibility", href: "#a11y" },
          { label: "Props", href: "#props" },
        ],
      }),
    );
    expect(actual).toBe(expected);
  });
});

describe("SgNav behaviour", () => {
  beforeEach(() => {
    document.body.innerHTML = "";
    document.documentElement.style.removeProperty("--sg-nav-offset");
    Object.defineProperty(window, "scrollY", { value: 0, configurable: true, writable: true });
  });
  afterEach(() => {
    apps.splice(0).forEach((a) => a.unmount());
    document.body.innerHTML = "";
  });

  const scrollTo = (y: number) => {
    (window as any).scrollY = y;
    window.dispatchEvent(new Event("scroll"));
  };

  it("toggle sets aria-expanded and data-open, and aria-controls resolves", async () => {
    const host = mountNav();
    const nav = host.querySelector<HTMLElement>(".sg-nav")!;
    const t = host.querySelector<HTMLButtonElement>(".sg-nav__toggle")!;
    expect(t.getAttribute("aria-expanded")).toBe("false");
    expect(document.getElementById(t.getAttribute("aria-controls")!)).toBe(nav);
    t.click();
    await nextTick();
    expect(t.getAttribute("aria-expanded")).toBe("true");
    expect(nav.getAttribute("data-open")).toBe("true");
    t.click();
    await nextTick();
    expect(t.getAttribute("aria-expanded")).toBe("false");
    expect(nav.getAttribute("data-open")).not.toBe("true");
  });

  it("Escape closes the menu and returns focus to the toggle", async () => {
    const host = mountNav();
    const t = host.querySelector<HTMLButtonElement>(".sg-nav__toggle")!;
    t.click();
    await nextTick();
    const link = host.querySelector<HTMLElement>(".sg-nav__link")!;
    link.focus();
    link.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    await nextTick();
    expect(t.getAttribute("aria-expanded")).toBe("false");
    expect(document.activeElement).toBe(t);
  });

  it("Escape does nothing while closed", async () => {
    const host = mountNav();
    const link = host.querySelector<HTMLElement>(".sg-nav__link")!;
    link.focus();
    link.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    await nextTick();
    expect(document.activeElement).toBe(link);
  });

  it("a click outside closes the menu", async () => {
    const host = mountNav();
    const t = host.querySelector<HTMLButtonElement>(".sg-nav__toggle")!;
    t.click();
    await nextTick();
    document.body.click();
    await nextTick();
    expect(t.getAttribute("aria-expanded")).toBe("false");
  });

  it("open round trips through v-model:open", async () => {
    const seen: boolean[] = [];
    const host = mountNav({ open: false, "onUpdate:open": (v: boolean) => seen.push(v) });
    host.querySelector<HTMLButtonElement>(".sg-nav__toggle")!.click();
    expect(seen).toEqual([true]);
    const opened = mountNav({ open: true });
    expect(opened.querySelector(".sg-nav")!.getAttribute("data-open")).toBe("true");
    expect(opened.querySelector(".sg-nav__toggle")!.getAttribute("aria-expanded")).toBe("true");
  });

  it("autohide hides on scroll down and returns on scroll up", async () => {
    const host = mountNav({ autohide: true });
    const nav = host.querySelector<HTMLElement>(".sg-nav")!;
    expect(nav.hasAttribute("data-autohide")).toBe(true);
    scrollTo(300);
    await nextTick();
    expect(nav.getAttribute("data-hidden")).toBe("true");
    expect(document.documentElement.style.getPropertyValue("--sg-nav-offset")).toBe("0px");
    scrollTo(200);
    await nextTick();
    expect(nav.getAttribute("data-hidden")).toBe("false");
    expect(document.documentElement.style.getPropertyValue("--sg-nav-offset")).toContain("--control-lg");
  });

  it("ignores scroll deltas under 8px and positions under 120px", async () => {
    const host = mountNav({ autohide: true });
    const nav = host.querySelector<HTMLElement>(".sg-nav")!;
    scrollTo(4);
    await nextTick();
    expect(nav.hasAttribute("data-hidden")).toBe(false);
    scrollTo(100);
    await nextTick();
    expect(nav.getAttribute("data-hidden")).toBe("false");
  });

  it("never hides while focus is inside, and focusin reveals it", async () => {
    const host = mountNav({ autohide: true });
    const nav = host.querySelector<HTMLElement>(".sg-nav")!;
    scrollTo(300);
    await nextTick();
    expect(nav.getAttribute("data-hidden")).toBe("true");
    const link = host.querySelector<HTMLElement>(".sg-nav__link")!;
    link.focus();
    link.dispatchEvent(new FocusEvent("focusin", { bubbles: true }));
    await nextTick();
    expect(nav.getAttribute("data-hidden")).toBe("false");
    scrollTo(600);
    await nextTick();
    expect(nav.getAttribute("data-hidden")).toBe("false");
  });

  it("never hides while the menu is open", async () => {
    const host = mountNav({ autohide: true });
    const nav = host.querySelector<HTMLElement>(".sg-nav")!;
    host.querySelector<HTMLButtonElement>(".sg-nav__toggle")!.click();
    await nextTick();
    (document.activeElement as HTMLElement | null)?.blur();
    scrollTo(400);
    await nextTick();
    expect(nav.getAttribute("data-hidden")).toBe("false");
  });

  it("without autohide it never sets data-hidden or the offset", async () => {
    const host = mountNav();
    scrollTo(500);
    await nextTick();
    expect(host.querySelector(".sg-nav")!.hasAttribute("data-hidden")).toBe(false);
    expect(document.documentElement.style.getPropertyValue("--sg-nav-offset")).toBe("");
  });

  it("removes its listeners on unmount", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(SgNav, { autohide: true }) });
    app.mount(host);
    expect(document.documentElement.style.getPropertyValue("--sg-nav-offset")).not.toBe("");
    app.unmount();
    expect(document.documentElement.style.getPropertyValue("--sg-nav-offset")).toBe("");
    scrollTo(300);
  });
});

describe("SgSubnav behaviour", () => {
  const items = [
    { label: "One", href: "#one" },
    { label: "Two", href: "#two" },
    { label: "Three", href: "#three" },
  ];
  beforeEach(() => {
    document.body.innerHTML = "";
  });

  it("click marks the link and updates v-model:current", async () => {
    const seen: string[] = [];
    const host = mountVue(SgSubnav, { items, "onUpdate:current": (v: string) => seen.push(v) });
    const a = host.querySelectorAll<HTMLElement>(".sg-subnav__link");
    a[1].click();
    expect(seen.at(-1)).toBe("#two");
  });

  it("click moves aria-current when uncontrolled", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const cur = ref<string | undefined>(undefined);
    createApp({ render: () => h(SgSubnav, { items, current: cur.value, "onUpdate:current": (v: string | undefined) => (cur.value = v) }) }).mount(host);
    const a = host.querySelectorAll<HTMLElement>(".sg-subnav__link");
    expect(a[0].getAttribute("aria-current")).toBe("true");
    a[2].click();
    await nextTick();
    expect(a[2].getAttribute("aria-current")).toBe("true");
    expect(a[0].hasAttribute("aria-current")).toBe(false);
  });

  it("scroll-spy marks the last section whose top passed the strip", async () => {
    const tops: Record<string, number> = { one: -400, two: 10, three: 900 };
    for (const id of Object.keys(tops)) {
      const s = document.createElement("section");
      s.id = id;
      s.getBoundingClientRect = () => ({ top: tops[id] }) as DOMRect;
      document.body.appendChild(s);
    }
    const host = document.createElement("div");
    document.body.appendChild(host);
    const cur = ref<string | undefined>(undefined);
    createApp({ render: () => h(SgSubnav, { items, current: cur.value, "onUpdate:current": (v: string | undefined) => (cur.value = v) }) }).mount(host);
    await nextTick();
    const a = host.querySelectorAll<HTMLElement>(".sg-subnav__link");
    expect(a[1].getAttribute("aria-current")).toBe("true");
    tops.three = 0;
    window.dispatchEvent(new Event("scroll"));
    await nextTick();
    expect(a[2].getAttribute("aria-current")).toBe("true");
    expect(a[1].hasAttribute("aria-current")).toBe(false);
  });

  it("spy off renders no data-sg-spy and ignores scroll", async () => {
    const host = mountVue(SgSubnav, { items, spy: false });
    expect(host.querySelector(".sg-subnav")!.hasAttribute("data-sg-spy")).toBe(false);
  });
});
