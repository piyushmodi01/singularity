import { describe, it, expect } from "vitest";
import { nextTick } from "vue";
import { mountVue, parity } from "./helpers";
import { SgSegmented } from "../src/segmented";

const item = (v: string, checked: boolean, label: string, extra = "") =>
  `<button type="button" class="sg-segmented__item" role="radio" aria-checked="${checked}"${v ? ` data-value="${v}"` : ""}${extra}>${label}</button>`;

// Allowed difference: the catalogue's default example has a trailing space in class ("sg-segmented "); Vue renders the trimmed class.
describe("SgSegmented parity with the catalogue markup", () => {
  it("default (md)", () => {
    const { expected, actual } = parity(
      `<div class="sg-segmented" aria-label="View">${item("day", false, "Day")}${item("week", true, "Week")}${item("month", false, "Month")}</div>`,
      mountVue(SgSegmented, {
        "aria-label": "View",
        modelValue: "week",
        items: [{ label: "Day", value: "day" }, { label: "Week", value: "week" }, { label: "Month", value: "month" }],
      }),
    );
    expect(actual).toBe(expected);
  });
  it("sizes", () => {
    for (const s of ["sm", "lg"] as const) {
      const { expected, actual } = parity(
        `<div class="sg-segmented sg-segmented--${s}" aria-label="View">${item("list", true, "List")}${item("grid", false, "Grid")}</div>`,
        mountVue(SgSegmented, { size: s, "aria-label": "View", modelValue: "list", items: [{ label: "List", value: "list" }, { label: "Grid", value: "grid" }] }),
      );
      expect(actual).toBe(expected);
    }
  });
  it("block, three options", () => {
    const { expected, actual } = parity(
      `<div class="sg-segmented sg-segmented--block" aria-label="Section">${item("overview", true, "Overview")}${item("activity", false, "Activity")}${item("settings", false, "Settings")}</div>`,
      mountVue(SgSegmented, {
        block: true,
        "aria-label": "Section",
        modelValue: "overview",
        items: [{ label: "Overview", value: "overview" }, { label: "Activity", value: "activity" }, { label: "Settings", value: "settings" }],
      }),
    );
    expect(actual).toBe(expected);
  });
  it("one disabled, no data-value; the first enabled item is selected by default", () => {
    const { expected, actual } = parity(
      `<div class="sg-segmented" aria-label="Plan">${item("", true, "Monthly")}${item("", false, "Yearly")}${item("", false, "Lifetime", " disabled")}</div>`,
      mountVue(SgSegmented, { "aria-label": "Plan", items: [{ label: "Monthly" }, { label: "Yearly" }, { label: "Lifetime", disabled: true }] }),
    );
    expect(actual).toBe(expected);
  });
});

describe("SgSegmented behaviour", () => {
  const items = [{ label: "Day", value: "day" }, { label: "Week", value: "week" }, { label: "Month", value: "month" }, { label: "Off", value: "off", disabled: true }];
  const buttons = (host: HTMLElement) => Array.from(host.querySelectorAll<HTMLButtonElement>(".sg-segmented__item"));
  const key = (el: Element, k: string) => el.dispatchEvent(new KeyboardEvent("keydown", { key: k, bubbles: true, cancelable: true }));

  it("has radiogroup semantics, roving tabindex and data-sg-ready", () => {
    const host = mountVue(SgSegmented, { items, modelValue: "week" });
    const group = host.firstElementChild!;
    expect(group.getAttribute("role")).toBe("radiogroup");
    expect(group.hasAttribute("data-sg-ready")).toBe(true);
    expect(buttons(host).map((b) => b.tabIndex)).toEqual([-1, 0, -1, -1]);
  });
  it("click selects, emits update:modelValue and change", async () => {
    const seen: string[] = [];
    const changed: string[] = [];
    const host = mountVue(SgSegmented, { items, modelValue: "week", "onUpdate:modelValue": (v: string) => seen.push(v), onChange: (v: string) => changed.push(v) });
    buttons(host)[2].click();
    expect(seen).toEqual(["month"]);
    expect(changed).toEqual(["month"]);
  });
  it("uncontrolled: click moves aria-checked and tabindex", async () => {
    const host = mountVue(SgSegmented, { items });
    buttons(host)[1].click();
    await nextTick();
    expect(buttons(host).map((b) => b.getAttribute("aria-checked"))).toEqual(["false", "true", "false", "false"]);
    expect(buttons(host).map((b) => b.tabIndex)).toEqual([-1, 0, -1, -1]);
  });
  it("disabled items do not select", () => {
    const seen: string[] = [];
    const host = mountVue(SgSegmented, { items, "onUpdate:modelValue": (v: string) => seen.push(v) });
    buttons(host)[3].click();
    expect(seen).toEqual([]);
  });
  it("arrows move, select and focus, wrap and skip disabled; Home and End", async () => {
    const host = mountVue(SgSegmented, { items });
    const b = buttons(host);
    b[0].focus();
    key(b[0], "ArrowRight");
    await nextTick();
    expect(document.activeElement).toBe(b[1]);
    expect(b[1].getAttribute("aria-checked")).toBe("true");
    key(b[1], "ArrowRight");
    await nextTick();
    key(document.activeElement!, "ArrowRight");
    await nextTick();
    expect(document.activeElement).toBe(b[0]);
    key(b[0], "ArrowLeft");
    await nextTick();
    expect(document.activeElement).toBe(b[2]);
    key(b[2], "Home");
    await nextTick();
    expect(document.activeElement).toBe(b[0]);
    key(b[0], "End");
    await nextTick();
    expect(document.activeElement).toBe(b[2]);
  });
  it("ignores keys when focus is outside the items", () => {
    const seen: string[] = [];
    const host = mountVue(SgSegmented, { items, "onUpdate:modelValue": (v: string) => seen.push(v) });
    key(host.firstElementChild!, "ArrowRight");
    expect(seen).toEqual([]);
  });
});
