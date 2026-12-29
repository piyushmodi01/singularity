import { describe, it, expect } from "vitest";
import { h } from "vue";
import { mountVue, parity } from "./helpers";
import { SgTag } from "../src";

describe("SgTag parity with the catalogue markup", () => {
  it("colours", () => {
    for (const c of ["ember", "blue", "violet", "cyan", "fuchsia", "slate"]) {
      const { expected, actual } = parity(`<span class="sg-tag sg-tag--${c}">X</span>`, mountVue(SgTag, { color: c }, { default: () => "X" }));
      expect(actual).toBe(expected);
    }
    const n = parity(`<span class="sg-tag">Neutral</span>`, mountVue(SgTag, {}, { default: () => "Neutral" }));
    expect(n.actual).toBe(n.expected);
  });
  it("small", () => {
    const { expected, actual } = parity(`<span class="sg-tag sg-tag--sm sg-tag--blue">Design</span>`, mountVue(SgTag, { size: "sm", color: "blue" }, { default: () => "Design" }));
    expect(actual).toBe(expected);
  });
  it("removable", () => {
    const { expected, actual } = parity(
      `<span class="sg-tag sg-tag--violet">Accessibility<button type="button" class="sg-tag__remove" aria-label="Remove Accessibility"><svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></button></span>`,
      mountVue(SgTag, { color: "violet", removable: true, removeLabel: "Remove Accessibility" }, { default: () => "Accessibility" }),
    );
    expect(actual).toBe(expected);
  });
  it("remove emits", () => {
    let n = 0;
    const host = mountVue(SgTag, { removable: true, removeLabel: "Remove", onRemove: () => n++ }, { default: () => "x" });
    host.querySelector<HTMLButtonElement>(".sg-tag__remove")!.click();
    expect(n).toBe(1);
  });
  it("selectable toggles aria-pressed through v-model", async () => {
    const seen: boolean[] = [];
    const host = mountVue(SgTag, { selectable: true, pressed: false, "onUpdate:pressed": (v: boolean) => seen.push(v) }, { default: () => "Tokens" });
    const b = host.querySelector("button")!;
    expect(b.getAttribute("aria-pressed")).toBe("false");
    b.click();
    expect(seen).toEqual([true]);
  });
  it("icon slot adds the icon modifier", () => {
    const host = mountVue(SgTag, { color: "cyan" }, {
      icon: () => h("svg", { class: "sg-icon sg-tag__icon", viewBox: "0 0 16 16" }),
      default: () => "Reviewed",
    });
    expect(host.firstElementChild!.className).toBe("sg-tag sg-tag--icon sg-tag--cyan");
  });
});
