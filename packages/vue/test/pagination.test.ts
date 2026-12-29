import { describe, it, expect, afterEach } from "vitest";
import { createApp, h, nextTick, ref } from "vue";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { normalise, vanilla } from "./helpers";
import { SgPagination } from "../src/pagination";

const here = dirname(fileURLToPath(import.meta.url));
const spec = JSON.parse(readFileSync(join(here, "../../../components/pagination/spec.json"), "utf8"));

const unmounts: Array<() => void> = [];
afterEach(() => {
  unmounts.splice(0).forEach((u) => u());
  document.body.innerHTML = "";
});

function mount(props: Record<string, unknown>, start = 1) {
  const page = ref(start);
  const seen: number[] = [];
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp({
    render: () =>
      h(SgPagination, {
        ...(props as { total: number }),
        page: page.value,
        "onUpdate:page": (v: number) => {
          seen.push(v);
          page.value = v;
        },
      }),
  });
  app.mount(host);
  unmounts.push(() => app.unmount());
  return { host, page, seen };
}

// Allowed differences: the vanilla nav gets role="navigation" (redundant on <nav>) and keeps its
// data-total / data-page configuration attributes; the Vue component renders neither.
function vanillaPager(html: string) {
  const host = vanilla(html);
  const nav = host.firstElementChild!;
  nav.removeAttribute("role");
  nav.removeAttribute("data-total");
  nav.removeAttribute("data-page");
  return host;
}

const sizeOf = (html: string) => (html.includes("sg-pager--sm") ? "sm" : "md");
const numOf = (html: string, a: string) => Number(new RegExp(`${a}="(\\d+)"`).exec(html)![1]);

describe("SgPagination parity with the catalogue markup", () => {
  for (const ex of spec.examples as Array<{ title: string; html: string }>) {
    it(ex.title, () => {
      const { host } = mount({ total: numOf(ex.html, "data-total"), size: sizeOf(ex.html) }, numOf(ex.html, "data-page"));
      expect(normalise(host)).toBe(normalise(vanillaPager(ex.html)));
    });
  }

  it("collapsing logic matches the vanilla script for every current page of several totals", () => {
    for (const total of [1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 20]) {
      for (let cur = 1; cur <= total; cur++) {
        const { host } = mount({ total }, cur);
        const expected = normalise(vanillaPager(`<nav class="sg-pager" data-total="${total}" data-page="${cur}"></nav>`));
        expect(normalise(host), `total ${total}, page ${cur}`).toBe(expected);
        unmounts.splice(0).forEach((u) => u());
        document.body.innerHTML = "";
      }
    }
  });
});

describe("SgPagination behaviour", () => {
  const pageButtons = () => Array.from(document.querySelectorAll<HTMLButtonElement>(".sg-pager__page"));

  it("is a navigation landmark named Pagination, overridable", () => {
    mount({ total: 5 });
    const nav = document.querySelector("nav")!;
    expect(nav.getAttribute("aria-label")).toBe("Pagination");
    document.body.innerHTML = "";
    mount({ total: 5, "aria-label": "Results pages" });
    expect(document.querySelector("nav")!.getAttribute("aria-label")).toBe("Results pages");
  });
  it("marks only the current page with aria-current and names pages 'Page N'", () => {
    mount({ total: 20 }, 4);
    const cur = document.querySelectorAll("[aria-current]");
    expect(cur).toHaveLength(1);
    expect(cur[0].getAttribute("aria-label")).toBe("Page 4");
    expect(cur[0].getAttribute("aria-current")).toBe("page");
  });
  it("previous and next are disabled at the ends, not hidden", () => {
    mount({ total: 8 }, 1);
    const nav = () => Array.from(document.querySelectorAll<HTMLButtonElement>(".sg-pager__nav"));
    expect(nav().map((b) => b.disabled)).toEqual([true, false]);
    document.body.innerHTML = "";
    mount({ total: 8 }, 8);
    expect(nav().map((b) => b.disabled)).toEqual([false, true]);
  });
  it("v-model:page round trip and focus stays on the chosen page", async () => {
    const m = mount({ total: 20 }, 4);
    pageButtons().find((b) => b.textContent!.trim() === "5")!.click();
    await nextTick();
    await nextTick();
    expect(m.seen).toEqual([5]);
    expect(m.page.value).toBe(5);
    expect(document.activeElement!.getAttribute("aria-label")).toBe("Page 5");
    expect(document.activeElement!.getAttribute("aria-current")).toBe("page");
  });
  it("next and previous move one page; focus lands on that page when the nav button disables", async () => {
    const m = mount({ total: 12 }, 11);
    document.querySelector<HTMLButtonElement>('[aria-label="Next page"]')!.click();
    await nextTick();
    await nextTick();
    expect(m.page.value).toBe(12);
    expect(document.activeElement!.getAttribute("aria-label")).toBe("Page 12");
    document.querySelector<HTMLButtonElement>('[aria-label="Previous page"]')!.click();
    await nextTick();
    await nextTick();
    expect(m.page.value).toBe(11);
  });
  it("the status variant text is 'N of total' and gaps are hidden from assistive tech", () => {
    mount({ total: 20 }, 10);
    expect(document.querySelector(".sg-pager__status")!.textContent).toBe("10 of 20");
    document.querySelectorAll(".sg-pager__gap").forEach((g) => expect(g.getAttribute("aria-hidden")).toBe("true"));
  });
  it("every control is a tab stop except gaps and the status text", () => {
    mount({ total: 20 }, 10);
    document.querySelectorAll("button").forEach((b) => expect(b.hasAttribute("tabindex")).toBe(false));
    expect(document.querySelector(".sg-pager__gap")!.tagName).toBe("SPAN");
  });
  it("size sm adds the modifier", () => {
    mount({ total: 3, size: "sm" });
    expect(document.querySelector("nav")!.className).toBe("sg-pager sg-pager--sm");
  });
  it("a page outside the range is clamped for display", () => {
    mount({ total: 5 }, 99);
    expect(document.querySelector("[aria-current]")!.getAttribute("aria-label")).toBe("Page 5");
  });
});
