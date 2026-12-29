import { describe, it, expect, vi, afterEach } from "vitest";
import { createApp, h, nextTick, ref } from "vue";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { mountVue, parity } from "./helpers";
import { SgSelect } from "../src/select";

const here = dirname(fileURLToPath(import.meta.url));
const spec = JSON.parse(readFileSync(join(here, "../../../components/select/spec.json"), "utf8"));
const ex = (title: string): string => spec.examples.find((e: { title: string }) => e.title === title).html;

const team = [
  { value: "design", label: "Design" },
  { value: "engineering", label: "Engineering" },
  { value: "product", label: "Product" },
  { value: "research", label: "Research" },
];
const platforms = ["Web", "iOS", "Android", "macOS", "visionOS"].map((l) => ({ value: l.toLowerCase(), label: l }));

function mountModel(props: Record<string, unknown>, initial?: string | string[]) {
  const model = ref(initial);
  const host = document.createElement("div");
  document.body.appendChild(host);
  createApp({
    render: () => h(SgSelect, { ...props, modelValue: model.value, "onUpdate:modelValue": (v: string | string[]) => (model.value = v) } as never),
  }).mount(host);
  return { host, model };
}
const $ = <T extends Element>(host: Element, sel: string) => host.querySelector<T>(sel)!;
const activeText = (host: Element) => $(host, '[data-active="true"]').textContent!.trim();
const press = async (el: Element, key: string, init: KeyboardEventInit = {}) => {
  el.dispatchEvent(new KeyboardEvent("keydown", { key, bubbles: true, cancelable: true, ...init }));
  await nextTick();
};

afterEach(() => vi.useRealTimers());

// Allowed differences, all documented in the report: the options come from the `options` prop instead of li markup;
// the list/option ids are derived from the trigger id; data-open is absent (not "false") until first opened.
describe("SgSelect parity with the catalogue markup", () => {
  it("Single", () => {
    const { expected, actual } = parity(ex("Single"), mountVue(SgSelect, { options: team, label: "Team", id: "s1", name: "s1", modelValue: "design" }));
    expect(actual).toBe(expected);
  });
  it("Empty", () => {
    const o = ["North America", "Europe", "Asia Pacific", "Latin America"].map((l) => ({ value: l.toLowerCase(), label: l }));
    const { expected, actual } = parity(ex("Empty"), mountVue(SgSelect, { options: o, label: "Region", id: "s2", name: "s2" }));
    expect(actual).toBe(expected);
  });
  it("Multiple", () => {
    const { expected, actual } = parity(ex("Multiple"), mountVue(SgSelect, { options: platforms, label: "Platforms", id: "s3", name: "s3", multiple: true }));
    expect(actual).toBe(expected);
  });
  it("With a disabled option", () => {
    const o = [
      { value: "free", label: "Free" },
      { value: "team", label: "Team" },
      { value: "enterprise (contact sales)", label: "Enterprise (contact sales)", disabled: true },
    ];
    const { expected, actual } = parity(ex("With a disabled option"), mountVue(SgSelect, { options: o, label: "Plan", id: "s4", name: "s4" }));
    expect(actual).toBe(expected);
  });
  it("multi with a default selection shows the joined labels and a comma separated hidden value", () => {
    const html = ex("Multiple").replace('data-value="web"', 'aria-selected="true" data-value="web"').replace('data-value="ios"', 'aria-selected="true" data-value="ios"');
    const { expected, actual } = parity(html, mountVue(SgSelect, { options: platforms, label: "Platforms", id: "s3", name: "s3", multiple: true, modelValue: ["web", "ios"] }));
    expect(actual).toBe(expected);
  });
  it("multi with more than two selected shows a count", () => {
    const host = mountVue(SgSelect, { options: platforms, label: "P", multiple: true, modelValue: ["web", "ios", "macos"] });
    expect($(host, ".sg-select__value").textContent).toBe("3 selected");
  });
});

describe("SgSelect behaviour", () => {
  it("click opens, sets aria-expanded and activates the selected option", async () => {
    const { host } = mountModel({ options: team, label: "Team", name: "t" }, "product");
    const trig = $<HTMLButtonElement>(host, ".sg-select__trigger");
    expect(trig.getAttribute("aria-expanded")).toBe("false");
    expect($(host, ".sg-select__list").hasAttribute("hidden")).toBe(true);
    trig.click();
    await nextTick();
    expect(trig.getAttribute("aria-expanded")).toBe("true");
    expect($(host, ".sg-select__list").hasAttribute("hidden")).toBe(false);
    expect($(host, ".sg-select").getAttribute("data-open")).toBe("true");
    expect(activeText(host)).toBe("Product");
    expect(trig.getAttribute("aria-activedescendant")).toBe($(host, '[data-active="true"]').id);
    expect(trig.getAttribute("aria-controls")).toBe($(host, ".sg-select__list").id);
    trig.click();
    await nextTick();
    expect(trig.getAttribute("aria-expanded")).toBe("false");
  });
  it("Enter, Space and ArrowDown open; with no selection the first enabled option is active", async () => {
    for (const k of ["Enter", " ", "ArrowDown"]) {
      const { host } = mountModel({ options: [{ value: "a", label: "A", disabled: true }, ...team], label: "T" });
      await press($(host, ".sg-select__trigger"), k);
      expect(activeText(host)).toBe("Design");
    }
  });
  it("Arrow keys move, skip disabled options and stop at the ends", async () => {
    const o = [{ value: "a", label: "A" }, { value: "b", label: "B", disabled: true }, { value: "c", label: "C" }];
    const { host } = mountModel({ options: o, label: "T" });
    const trig = $(host, ".sg-select__trigger");
    await press(trig, "ArrowDown");
    await press(trig, "ArrowDown");
    expect(activeText(host)).toBe("C");
    await press(trig, "ArrowDown");
    expect(activeText(host)).toBe("C");
    await press(trig, "ArrowUp");
    expect(activeText(host)).toBe("A");
    await press(trig, "ArrowUp");
    expect(activeText(host)).toBe("A");
  });
  it("Home and End jump to first and last enabled", async () => {
    const { host } = mountModel({ options: team, label: "T" });
    const trig = $(host, ".sg-select__trigger");
    await press(trig, "ArrowDown");
    await press(trig, "End");
    expect(activeText(host)).toBe("Research");
    await press(trig, "Home");
    expect(activeText(host)).toBe("Design");
  });
  it("Enter chooses the active option, updates model and hidden input, closes and keeps focus", async () => {
    const { host, model } = mountModel({ options: team, label: "T", name: "team" });
    const trig = $<HTMLButtonElement>(host, ".sg-select__trigger");
    trig.focus();
    await press(trig, "ArrowDown");
    await press(trig, "ArrowDown");
    await press(trig, "Enter");
    expect(model.value).toBe("engineering");
    expect($(host, ".sg-select__value").textContent).toBe("Engineering");
    expect($<HTMLInputElement>(host, 'input[type="hidden"]').value).toBe("engineering");
    expect($(host, ".sg-select").getAttribute("data-filled")).toBe("true");
    expect(trig.getAttribute("aria-expanded")).toBe("false");
    expect(trig.hasAttribute("aria-activedescendant")).toBe(false);
    expect(document.activeElement).toBe(trig);
    expect($(host, '[aria-selected="true"]').textContent!.trim()).toBe("Engineering");
  });
  it("mouse: hover activates, click chooses, disabled options ignore both", async () => {
    const o = [{ value: "a", label: "A" }, { value: "b", label: "B", disabled: true }];
    const { host, model } = mountModel({ options: o, label: "T" });
    $<HTMLElement>(host, ".sg-select__trigger").click();
    await nextTick();
    const [a, b] = Array.from(host.querySelectorAll<HTMLElement>(".sg-select__option"));
    b.dispatchEvent(new MouseEvent("mousemove", { bubbles: true }));
    await nextTick();
    expect(b.hasAttribute("data-active")).toBe(false);
    a.dispatchEvent(new MouseEvent("mousemove", { bubbles: true }));
    await nextTick();
    expect(a.getAttribute("data-active")).toBe("true");
    b.click();
    await nextTick();
    expect(model.value).toBeUndefined();
    a.click();
    await nextTick();
    expect(model.value).toBe("a");
  });
  it("list mousedown is prevented so the trigger keeps focus", async () => {
    const { host } = mountModel({ options: team, label: "T" });
    $<HTMLElement>(host, ".sg-select__trigger").click();
    await nextTick();
    const e = new MouseEvent("mousedown", { bubbles: true, cancelable: true });
    $(host, ".sg-select__option").dispatchEvent(e);
    expect(e.defaultPrevented).toBe(true);
  });
  it("Escape closes and returns focus; Tab closes without refocus", async () => {
    const { host } = mountModel({ options: team, label: "T" });
    const trig = $<HTMLButtonElement>(host, ".sg-select__trigger");
    await press(trig, "ArrowDown");
    await press(trig, "Escape");
    expect(trig.getAttribute("aria-expanded")).toBe("false");
    expect(document.activeElement).toBe(trig);
    await press(trig, "ArrowDown");
    await press(trig, "Tab");
    expect(trig.getAttribute("aria-expanded")).toBe("false");
  });
  it("Escape while closed is not swallowed", () => {
    const { host } = mountModel({ options: team, label: "T" });
    const e = new KeyboardEvent("keydown", { key: "Escape", bubbles: true, cancelable: true });
    $(host, ".sg-select__trigger").dispatchEvent(e);
    expect(e.defaultPrevented).toBe(false);
  });
  it("type-ahead jumps to the next option starting with the buffer, opens the list; buffer resets after 600 ms", async () => {
    vi.useFakeTimers();
    const { host } = mountModel({ options: team, label: "T" });
    const trig = $(host, ".sg-select__trigger");
    await press(trig, "p");
    expect($(host, ".sg-select").getAttribute("data-open")).toBe("true");
    expect(activeText(host)).toBe("Product");
    await press(trig, "o");
    expect(activeText(host)).toBe("Product");
    await press(trig, "x");
    expect(activeText(host)).toBe("Product");
    vi.advanceTimersByTime(700);
    await press(trig, "e");
    expect(activeText(host)).toBe("Engineering");
    await press(trig, "s");
    expect(activeText(host)).toBe("Engineering");
    vi.advanceTimersByTime(700);
    await press(trig, "d");
    expect(activeText(host)).toBe("Design");
  });
  it("Space during a live type-ahead buffer is not a choose key", async () => {
    vi.useFakeTimers();
    const { host, model } = mountModel({ options: team, label: "T" });
    const trig = $(host, ".sg-select__trigger");
    await press(trig, "e");
    const e = new KeyboardEvent("keydown", { key: " ", bubbles: true, cancelable: true });
    trig.dispatchEvent(e);
    expect(e.defaultPrevented).toBe(false);
    expect(model.value).toBeUndefined();
  });
  it("multi mode toggles, stays open, emits string[] in option order", async () => {
    const { host, model } = mountModel({ options: platforms, label: "P", multiple: true, name: "p" }, []);
    const trig = $(host, ".sg-select__trigger");
    expect($(host, ".sg-select__list").getAttribute("aria-multiselectable")).toBe("true");
    await press(trig, "ArrowDown");
    await press(trig, "ArrowDown");
    await press(trig, "Enter");
    await press(trig, "Home");
    await press(trig, "Enter");
    expect(model.value).toEqual(["web", "ios"]);
    expect(trig.getAttribute("aria-expanded")).toBe("true");
    expect($(host, ".sg-select__value").textContent).toBe("Web, iOS");
    expect($<HTMLInputElement>(host, 'input[type="hidden"]').value).toBe("web,ios");
    await press(trig, "Enter");
    expect(model.value).toEqual(["ios"]);
  });
  it("works uncontrolled", async () => {
    const host = mountVue(SgSelect, { options: team, label: "T" });
    const trig = $(host, ".sg-select__trigger");
    await press(trig, "ArrowDown");
    await press(trig, "Enter");
    await nextTick();
    expect($(host, ".sg-select__value").textContent).toBe("Design");
  });
  it("outside mousedown closes; inside does not", async () => {
    const { host } = mountModel({ options: team, label: "T" });
    const trig = $(host, ".sg-select__trigger");
    await press(trig, "ArrowDown");
    $(host, ".sg-select__list").dispatchEvent(new MouseEvent("mousedown", { bubbles: true }));
    await nextTick();
    expect(trig.getAttribute("aria-expanded")).toBe("true");
    document.body.dispatchEvent(new MouseEvent("mousedown", { bubbles: true }));
    await nextTick();
    expect(trig.getAttribute("aria-expanded")).toBe("false");
  });
  it("blur to outside closes", async () => {
    vi.useFakeTimers();
    const { host } = mountModel({ options: team, label: "T" });
    const trig = $<HTMLButtonElement>(host, ".sg-select__trigger");
    trig.focus();
    await press(trig, "ArrowDown");
    trig.blur();
    vi.advanceTimersByTime(5);
    await nextTick();
    expect(trig.getAttribute("aria-expanded")).toBe("false");
  });
  it("disabled never opens", async () => {
    const { host } = mountModel({ options: team, label: "T", disabled: true });
    const trig = $<HTMLButtonElement>(host, ".sg-select__trigger");
    expect(trig.disabled).toBe(true);
    await press(trig, "ArrowDown");
    expect(trig.getAttribute("aria-expanded")).toBe("false");
  });
  it("label points at the trigger and aria-controls resolves", () => {
    const host = mountVue(SgSelect, { options: team, label: "Team" });
    const trig = $(host, ".sg-select__trigger");
    expect($(host, "label").getAttribute("for")).toBe(trig.id);
    expect(document.getElementById(trig.getAttribute("aria-controls")!)).toBe($(host, ".sg-select__list"));
  });
  it("no hidden input without a name", () => {
    expect(mountVue(SgSelect, { options: team, label: "T" }).querySelector('input[type="hidden"]')).toBeNull();
  });
});
