import { describe, it, expect, afterEach } from "vitest";
import { createApp, h, nextTick, ref } from "vue";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { mountVue, parity } from "./helpers";
import { SgCard } from "../src/card";

const here = dirname(fileURLToPath(import.meta.url));
const spec = JSON.parse(readFileSync(join(here, "../../../components/card/spec.json"), "utf8"));
const html = (i: number): string => spec.examples[i].html;

afterEach(() => {
  document.body.innerHTML = "";
});

// Allowed differences, applied to the catalogue markup before comparing:
// - the static example writes class="sg-card " (an empty variant slot left a trailing space);
// - the selected example's inline style is serialised by Vue as "text-align: start".
const tidy = (s: string) => s.replace('class="sg-card "', 'class="sg-card"').replace("text-align:start", "text-align: start");

const tag = () => h("span", { class: "sg-tag sg-tag--sm sg-tag--blue" }, "New");

describe("SgCard parity with the catalogue markup", () => {
  it("static", () => {
    const { expected, actual } = parity(
      tidy(html(0)),
      mountVue(SgCard, {}, {
        eyebrow: () => "Foundations",
        title: () => "Tokens",
        header: () => tag(),
        body: () => "Colour, type, space and the rules for using them.",
        footer: () => h("button", { class: "sg-btn sg-btn--secondary sg-btn--sm" }, "Read more"),
      }),
    );
    expect(actual).toBe(expected);
  });
  it("interactive link", () => {
    const { expected, actual } = parity(
      html(1),
      mountVue(SgCard, { interactive: true, href: "#card" }, {
        eyebrow: () => "Component",
        title: () => "Button",
        body: () => "Four variants, three sizes, five states.",
      }),
    );
    expect(actual).toBe(expected);
  });
  it("interactive selected", () => {
    const { expected, actual } = parity(
      tidy(html(2)),
      mountVue(SgCard, { interactive: true, pressed: true }, {
        title: () => "Team plan",
        body: () => "Selected cards take the focus colour on their border.",
      }),
    );
    expect(actual).toBe(expected);
  });
  it("disabled", () => {
    const { expected, actual } = parity(
      html(3),
      mountVue(SgCard, { interactive: true, disabled: true }, { title: () => "Enterprise", body: () => "Unavailable on your plan." }),
    );
    expect(actual).toBe(expected);
  });
  it("loading", () => {
    const { expected, actual } = parity(
      html(4),
      mountVue(SgCard, { loading: true }, { title: () => "Loading title", body: () => "Loading the description text here." }),
    );
    expect(actual).toBe(expected);
  });
  it("sizes", () => {
    const t = document.createElement("template");
    t.innerHTML = html(5);
    const [sm, lg] = Array.from(t.content.querySelectorAll(".sg-card")).map((c) => c.outerHTML);
    const a = parity(sm, mountVue(SgCard, { size: "sm" }, { title: () => "Small", body: () => "16px padding." }));
    expect(a.actual).toBe(a.expected);
    const b = parity(lg, mountVue(SgCard, { size: "lg" }, { title: () => "Large", body: () => "32px padding." }));
    expect(b.actual).toBe(b.expected);
  });
});

describe("SgCard behaviour", () => {
  const root = (host: HTMLElement) => host.firstElementChild as HTMLElement;

  it("flat variant adds its modifier; media comes first", () => {
    expect(root(mountVue(SgCard, { variant: "flat" })).className).toBe("sg-card sg-card--flat");
    const host = mountVue(SgCard, { variant: "flat", size: "lg" }, { media: () => h("img", { alt: "" }), title: () => "T" });
    expect(root(host).className).toBe("sg-card sg-card--lg sg-card--flat");
    expect(root(host).firstElementChild!.className).toBe("sg-card__media");
  });
  it("a plain card is a div with no interactive semantics", () => {
    const el = root(mountVue(SgCard, {}, { title: () => "T" }));
    expect(el.tagName).toBe("DIV");
    expect(el.hasAttribute("aria-pressed")).toBe(false);
    expect(el.hasAttribute("tabindex")).toBe(false);
  });
  it("interactive without href is a real button; with href a real anchor", () => {
    const b = root(mountVue(SgCard, { interactive: true }, { title: () => "T" }));
    expect(b.tagName).toBe("BUTTON");
    expect(b.getAttribute("type")).toBe("button");
    const a = root(mountVue(SgCard, { interactive: true, href: "#x" }, { title: () => "T" }));
    expect(a.tagName).toBe("A");
    expect(a.hasAttribute("aria-pressed")).toBe(false);
  });
  it("v-model:pressed toggles aria-pressed on a button card", async () => {
    const pressed = ref(false);
    const host = document.createElement("div");
    document.body.appendChild(host);
    createApp({
      render: () =>
        h(SgCard, { interactive: true, pressed: pressed.value, "onUpdate:pressed": (v: boolean | undefined) => (pressed.value = !!v) }, { title: () => "Team" }),
    }).mount(host);
    const b = host.querySelector("button")!;
    expect(b.getAttribute("aria-pressed")).toBe("false");
    b.click();
    await nextTick();
    expect(pressed.value).toBe(true);
    expect(b.getAttribute("aria-pressed")).toBe("true");
    b.click();
    await nextTick();
    expect(b.getAttribute("aria-pressed")).toBe("false");
  });
  it("a button card without pressed is not a toggle", async () => {
    const seen: unknown[] = [];
    const b = root(mountVue(SgCard, { interactive: true, "onUpdate:pressed": (v: unknown) => seen.push(v) }, { title: () => "T" }));
    b.click();
    await nextTick();
    expect(seen).toEqual([]);
    expect(b.hasAttribute("aria-pressed")).toBe(false);
  });
  it("native click listeners fire on interactive cards and not on disabled ones", () => {
    let n = 0;
    root(mountVue(SgCard, { interactive: true, onClick: () => n++ }, { title: () => "T" })).click();
    expect(n).toBe(1);
    const d = root(mountVue(SgCard, { interactive: true, disabled: true, pressed: false, onClick: () => n++ }, { title: () => "T" }));
    d.click();
    expect(d.tagName).toBe("DIV");
    expect(d.getAttribute("aria-disabled")).toBe("true");
    expect(d.getAttribute("aria-pressed")).toBeNull();
    expect(n).toBe(2);
  });
  it("loading sets aria-busy and data-loading", () => {
    const el = root(mountVue(SgCard, { loading: true }));
    expect(el.getAttribute("aria-busy")).toBe("true");
    expect(el.getAttribute("data-loading")).toBe("true");
  });
  it("class and aria attributes fall through to the root", () => {
    const el = root(mountVue(SgCard, { class: "extra", "aria-label": "Plan" }));
    expect(el.classList.contains("sg-card") && el.classList.contains("extra")).toBe(true);
    expect(el.getAttribute("aria-label")).toBe("Plan");
  });
});
