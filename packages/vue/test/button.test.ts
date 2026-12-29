import { describe, it, expect } from "vitest";
import { h } from "vue";
import { mountVue, parity } from "./helpers";
import { SgButton } from "../src";

describe("SgButton parity with the catalogue markup", () => {
  it("variant and size classes", () => {
    for (const v of ["primary", "secondary", "ghost", "danger"] as const)
      for (const s of ["sm", "md", "lg"] as const) {
        const { expected, actual } = parity(
          `<button class="sg-btn sg-btn--${v} sg-btn--${s}">Label</button>`,
          mountVue(SgButton, { variant: v, size: s }, { default: () => "Label" }),
        );
        expect(actual).toBe(expected);
      }
  });
  it("icon button keeps its aria-label", () => {
    const { expected, actual } = parity(
      `<button class="sg-btn sg-btn--secondary sg-btn--md sg-btn--icon" aria-label="Add"><svg class="sg-icon" viewBox="0 0 16 16" fill="none"><path d="M8 3v10M3 8h10" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></button>`,
      mountVue(SgButton, { icon: true, "aria-label": "Add" }, {
        default: () =>
          h("svg", { class: "sg-icon", viewBox: "0 0 16 16", fill: "none" }, [
            h("path", { d: "M8 3v10M3 8h10", stroke: "currentColor", "stroke-width": "1.5", "stroke-linecap": "round" }),
          ]),
      }),
    );
    expect(actual).toBe(expected);
  });
  it("loading adds aria-busy and a leading spinner", () => {
    const { expected, actual } = parity(
      `<button class="sg-btn sg-btn--primary sg-btn--md" aria-busy="true"><span class="sg-btn__spinner" aria-hidden="true"></span>Saving</button>`,
      mountVue(SgButton, { variant: "primary", loading: true }, { default: () => "Saving" }),
    );
    expect(actual).toBe(expected);
  });
  it("disabled and type pass through; default type is button", () => {
    const el = mountVue(SgButton, { disabled: true }, { default: () => "x" }).querySelector("button")!;
    expect(el.disabled).toBe(true);
    expect(el.getAttribute("type")).toBe("button");
  });
  it("href renders an anchor", () => {
    const el = mountVue(SgButton, { href: "#go", variant: "primary" }, { default: () => "Go" }).firstElementChild!;
    expect(el.tagName).toBe("A");
    expect(el.getAttribute("href")).toBe("#go");
    expect(el.hasAttribute("type")).toBe(false);
  });
  it("click fires once", async () => {
    let n = 0;
    const el = mountVue(SgButton, { onClick: () => n++ }, { default: () => "x" }).querySelector("button")!;
    el.click();
    expect(n).toBe(1);
  });
});
