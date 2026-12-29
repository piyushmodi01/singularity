import { describe, it, expect, afterEach } from "vitest";
import { createApp, h, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { normalise, vanilla } from "./helpers";
import { SgBreadcrumbs } from "../src/breadcrumbs";

const here = dirname(fileURLToPath(import.meta.url));
const spec = JSON.parse(readFileSync(join(here, "../../../components/breadcrumbs/spec.json"), "utf8"));

const unmounts: Array<() => void> = [];
afterEach(() => {
  unmounts.splice(0).forEach((u) => u());
  document.body.innerHTML = "";
});

function mount(props: Record<string, unknown>, slots: Record<string, (p: any) => unknown> = {}) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp({ render: () => h(SgBreadcrumbs, props as any, slots as any) });
  app.mount(host);
  unmounts.push(() => app.unmount());
  return host;
}

function itemsFrom(html: string) {
  const t = document.createElement("template");
  t.innerHTML = html;
  return Array.from(t.content.querySelectorAll("li")).map((li) => {
    const a = li.querySelector("a");
    return a ? { label: a.textContent!, href: a.getAttribute("href")! } : { label: li.textContent! };
  });
}

const make = (n: number) => Array.from({ length: n }, (_, i) => (i === n - 1 ? { label: "Current" } : { label: `L${i}`, href: `#${i}` }));

describe("SgBreadcrumbs parity with the catalogue markup", () => {
  for (const ex of spec.examples as Array<{ title: string; html: string }>) {
    it(ex.title, () => {
      const host = mount({ items: itemsFrom(ex.html) });
      expect(normalise(host)).toBe(normalise(vanilla(ex.html)));
    });
  }
  it("trails of every length 1 to 9 collapse exactly as the vanilla script does", () => {
    for (let n = 1; n <= 9; n++) {
      const items = make(n);
      const html = `<nav class="sg-crumbs" aria-label="Breadcrumb"><ol class="sg-crumbs__list">${items
        .map((it, i) => (i === n - 1 ? `<li class="sg-crumbs__item" aria-current="page">${it.label}</li>` : `<li class="sg-crumbs__item"><a class="sg-crumbs__link" href="${it.href}">${it.label}</a></li>`))
        .join("")}</ol></nav>`;
      const host = mount({ items });
      expect(normalise(host), `length ${n}`).toBe(normalise(vanilla(html)));
      unmounts.splice(0).forEach((u) => u());
      document.body.innerHTML = "";
    }
  });
});

describe("SgBreadcrumbs behaviour", () => {
  it("is a nav landmark named Breadcrumb with an ordered list; label overridable", () => {
    mount({ items: make(3) });
    expect(document.querySelector("nav")!.getAttribute("aria-label")).toBe("Breadcrumb");
    expect(document.querySelector("ol.sg-crumbs__list")).not.toBeNull();
    document.body.innerHTML = "";
    mount({ items: make(3), "aria-label": "You are here" });
    expect(document.querySelector("nav")!.getAttribute("aria-label")).toBe("You are here");
  });
  it("the current page is text with aria-current, not a link", () => {
    mount({ items: make(3) });
    const cur = document.querySelector('[aria-current="page"]')!;
    expect(cur.tagName).toBe("LI");
    expect(cur.querySelector("a")).toBeNull();
    expect(document.querySelectorAll("a")).toHaveLength(2);
  });
  it("fewer than five items do not collapse and have no expander", () => {
    mount({ items: make(4) });
    expect(document.querySelector(".sg-crumbs__more")).toBeNull();
    expect(document.querySelector("nav")!.hasAttribute("data-collapsed")).toBe(false);
  });
  it("five items hide the middle three behind an expander named with the hidden count", () => {
    mount({ items: make(5) });
    const nav = document.querySelector("nav")!;
    expect(nav.getAttribute("data-collapsed")).toBe("true");
    expect(document.querySelectorAll('[data-collapsible="true"]')).toHaveLength(2);
    expect(document.querySelector(".sg-crumbs__more")!.getAttribute("aria-label")).toBe("Show 2 hidden levels");
    const items = Array.from(document.querySelectorAll(".sg-crumbs__item"));
    expect(items[1].classList.contains("sg-crumbs__ellipsis")).toBe(true);
  });
  it("activating the expander reveals the levels and focuses the first one", async () => {
    mount({ items: make(7) });
    document.querySelector<HTMLElement>(".sg-crumbs__more")!.click();
    await nextTick();
    await nextTick();
    expect(document.querySelector("nav")!.getAttribute("data-collapsed")).toBe("false");
    expect(document.activeElement).toBe(document.querySelector('[data-collapsible="true"] a'));
    expect(document.activeElement!.textContent).toBe("L1");
  });
  it("the expander is a real button and a tab stop", () => {
    mount({ items: make(5) });
    const b = document.querySelector(".sg-crumbs__more")!;
    expect(b.tagName).toBe("BUTTON");
    expect(b.hasAttribute("tabindex")).toBe(false);
  });
  it("the item slot replaces the link, e.g. for a router link", () => {
    mount(
      { items: make(3) },
      { item: ({ item, current }: any) => (current ? item.label : h("a", { class: "sg-crumbs__link custom", href: item.href }, item.label)) },
    );
    expect(document.querySelectorAll("a.custom")).toHaveLength(2);
  });
});
