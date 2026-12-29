import { describe, it, expect } from "vitest";
import { h, nextTick } from "vue";
import { mountVue, parity } from "./helpers";
import { SgChoice, SgChoiceGroup } from "../src/choice";

// Allowed differences, applied by `check` below:
// - The vanilla markup carries `data-indeterminate`, which its script turns into the indeterminate property. Vue sets the property
//   only, so the attribute is removed from the vanilla side and the property is asserted separately.
// - Radios carry a `value` attribute in Vue (needed for v-model); the catalogue examples omit it.
function check(vanillaHtml: string, vueRoot: HTMLElement) {
  vueRoot.querySelectorAll("input[type=radio][value]").forEach((i) => i.removeAttribute("value"));
  const html = vanillaHtml.replace(/ data-indeterminate/g, "");
  const { expected, actual } = parity(html, vueRoot);
  expect(actual).toBe(expected);
}

const label = (cls: string, input: string, text: string, attrs = "") =>
  `<label class="sg-choice sg-choice--${cls}"${attrs}>${input}<span class="sg-choice__box"></span><span class="sg-choice__label">${text}</span></label>`;
const cb = (extra = "") => `<input type="checkbox" class="sg-choice__input"${extra}>`;
const text = (t: string) => () => t;

describe("SgChoice parity with the catalogue markup", () => {
  it("checkbox group", () => {
    const host = mountVue(SgChoiceGroup, {}, {
      default: () => [
        h(SgChoice, { modelValue: true }, { default: text("Email me about releases") }),
        h(SgChoice, { hint: "At most once a month." }, { default: text("Product news") }),
        h(SgChoice, { indeterminate: true }, { default: text("Select all (indeterminate)") }),
        h(SgChoice, { disabled: true }, { default: text("Disabled") }),
      ],
    });
    check(
      `<div class="sg-choice-group">${label("check", cb(" checked"), "Email me about releases")}${label("check", cb(), 'Product news<span class="sg-choice__hint">At most once a month.</span>')}${label("check", cb(" data-indeterminate"), "Select all (indeterminate)")}${label("check", cb(" disabled"), "Disabled")}</div>`,
      host,
    );
    const inputs = host.querySelectorAll<HTMLInputElement>("input");
    expect([...inputs].map((i) => i.checked)).toEqual([true, false, false, false]);
    expect([...inputs].map((i) => i.indeterminate)).toEqual([false, false, true, false]);
  });
  it("radio group", () => {
    const host = mountVue(SgChoiceGroup, { legend: "Density", name: "den", modelValue: "comfortable" }, {
      default: () => [
        h(SgChoice, { type: "radio", value: "comfortable" }, { default: text("Comfortable") }),
        h(SgChoice, { type: "radio", value: "compact" }, { default: text("Compact") }),
        h(SgChoice, { type: "radio", value: "dense", disabled: true }, { default: text("Dense (unavailable)") }),
      ],
    });
    const r = (extra = "") => `<input type="radio" name="den" class="sg-choice__input"${extra}>`;
    const inputs = [...host.querySelectorAll<HTMLInputElement>("input")];
    expect(inputs.map((i) => i.checked)).toEqual([true, false, false]);
    check(
      `<fieldset class="sg-choice-group"><legend class="sg-choice-group__legend">Density</legend>${label("radio", r(" checked"), "Comfortable")}${label("radio", r(), "Compact")}${label("radio", r(" disabled"), "Dense (unavailable)")}</fieldset>`,
      host,
    );
  });
  it("switch group", () => {
    const host = mountVue(SgChoiceGroup, {}, {
      default: () => [
        h(SgChoice, { type: "switch", modelValue: true }, { default: text("Reduce motion") }),
        h(SgChoice, { type: "switch" }, { default: text("Notifications") }),
        h(SgChoice, { type: "switch", modelValue: true, disabled: true }, { default: text("Managed by your admin") }),
      ],
    });
    const sw = (extra = "") => `<input type="checkbox" role="switch" class="sg-choice__input"${extra}>`;
    check(
      `<div class="sg-choice-group">${label("switch", sw(" checked"), "Reduce motion")}${label("switch", sw(), "Notifications")}${label("switch", sw(" disabled checked"), "Managed by your admin")}</div>`,
      host,
    );
  });
  it("forced focus", () => {
    check(label("check", cb(), "Focus ring", ' data-state="focus"'), mountVue(SgChoice, { state: "focus" }, { default: text("Focus ring") }));
  });
  it("invalid", () => {
    check(
      label("check", cb(' aria-invalid="true"'), "I accept the terms (required)", ' data-invalid="true"'),
      mountVue(SgChoice, { invalid: true }, { default: text("I accept the terms (required)") }),
    );
  });
  it("row layout adds the modifier", () => {
    const host = mountVue(SgChoiceGroup, { layout: "row" });
    expect(host.firstElementChild!.className).toBe("sg-choice-group sg-choice-group--row");
  });
});

describe("SgChoice behaviour", () => {
  const input = (host: HTMLElement, i = 0) => host.querySelectorAll<HTMLInputElement>("input")[i];

  it("checkbox round trip through v-model", async () => {
    const seen: unknown[] = [];
    const host = mountVue(SgChoice, { modelValue: false, "onUpdate:modelValue": (v: unknown) => seen.push(v) }, { default: text("x") });
    input(host).click();
    expect(seen).toEqual([true]);
  });
  it("uncontrolled checkbox toggles with Space-equivalent click", async () => {
    const host = mountVue(SgChoice, {}, { default: text("x") });
    input(host).click();
    await nextTick();
    expect(input(host).checked).toBe(true);
  });
  it("array model adds and removes the value", () => {
    const seen: unknown[][] = [];
    const host = mountVue(SgChoice, { value: "b", modelValue: ["a"], "onUpdate:modelValue": (v: unknown[]) => seen.push(v) }, { default: text("x") });
    input(host).click();
    expect(seen[0]).toEqual(["a", "b"]);
    const host2 = mountVue(SgChoice, { value: "a", modelValue: ["a"], "onUpdate:modelValue": (v: unknown[]) => seen.push(v) }, { default: text("x") });
    expect(input(host2).checked).toBe(true);
    input(host2).click();
    expect(seen[1]).toEqual([]);
  });
  it("radios in a group share the name and one value", async () => {
    const seen: unknown[] = [];
    const host = mountVue(SgChoiceGroup, { legend: "L", modelValue: "a", "onUpdate:modelValue": (v: unknown) => seen.push(v) }, {
      default: () => ["a", "b"].map((v) => h(SgChoice, { type: "radio", value: v }, { default: text(v) })),
    });
    const [a, b] = [input(host, 0), input(host, 1)];
    expect(a.name).toBe(b.name);
    expect(a.name).not.toBe("");
    expect(a.checked).toBe(true);
    b.click();
    expect(seen).toEqual(["b"]);
  });
  it("indeterminate clears on the first change and is reported", async () => {
    const seen: boolean[] = [];
    const host = mountVue(SgChoice, { indeterminate: true, "onUpdate:indeterminate": (v: boolean) => seen.push(v) }, { default: text("x") });
    expect(input(host).indeterminate).toBe(true);
    input(host).click();
    expect(seen).toEqual([false]);
  });
  it("disabled input cannot be toggled", () => {
    const seen: unknown[] = [];
    const host = mountVue(SgChoice, { disabled: true, "onUpdate:modelValue": (v: unknown) => seen.push(v) }, { default: text("x") });
    input(host).click();
    expect(seen).toEqual([]);
  });
  it("the label wraps the input so the whole label is the hit area", () => {
    const host = mountVue(SgChoice, {}, { default: text("x") });
    expect(host.querySelector("label")!.contains(input(host))).toBe(true);
  });
  it("class and style land on the label, other attributes on the input", () => {
    const host = mountVue(SgChoice, { class: "mine", name: "n", id: "i1", "aria-label": "al" }, { default: text("x") });
    expect(host.querySelector("label")!.classList.contains("mine")).toBe(true);
    expect(input(host).getAttribute("name")).toBe("n");
    expect(input(host).id).toBe("i1");
  });
});
