import { describe, it, expect } from "vitest";
import { h, nextTick } from "vue";
import { mountVue, parity } from "./helpers";
import { SgTabs } from "../src/tabs";

const P1 = "Tokens are the single source of truth. Everything else is generated from them.";
const P2 = "Components use tokens only. A check fails the build on a raw value.";
const P3 = "Patterns say when to use which component, and when not to.";

const tab = (sel: boolean, label: string) => `<button type="button" class="sg-tabs__tab" aria-selected="${sel}">${label}</button>`;
const panel = (hidden: boolean, text: string) => `<div class="sg-tabs__panel"${hidden ? " hidden" : ""}>${text}</div>`;
const panels = (...t: string[]) => Object.fromEntries(t.map((x, i) => [String(i), () => x]));

// Allowed difference: vanilla emits sg:change once at init; Vue does not emit on mount.
describe("SgTabs parity with the catalogue markup", () => {
  it("default", () => {
    const { expected, actual } = parity(
      `<div class="sg-tabs"><div class="sg-tabs__list" aria-label="Sections">${tab(true, "Foundations")}${tab(false, "Components")}${tab(false, "Patterns")}</div>${panel(false, P1)}${panel(true, P2)}${panel(true, P3)}</div>`,
      mountVue(SgTabs, { label: "Sections", tabs: [{ label: "Foundations" }, { label: "Components" }, { label: "Patterns" }] }, panels(P1, P2, P3)),
    );
    expect(actual).toBe(expected);
  });
  it("scrolls when narrow (six tabs, second selected)", () => {
    const labels = ["Overview", "Tokens", "Components", "Patterns", "Changelog", "Roadmap"];
    const texts = [P1, P2, P3, P1, P2, P3];
    const wrapper = {
      render: () =>
        h("div", { style: { maxWidth: "20rem" } }, [
          h(SgTabs, { label: "Sections", modelValue: 1, tabs: labels.map((label) => ({ label })) }, panels(...texts)),
        ]),
    };
    const { expected, actual } = parity(
      `<div style="max-width: 20rem"><div class="sg-tabs"><div class="sg-tabs__list" aria-label="Sections">${labels.map((l, i) => tab(i === 1, l)).join("")}</div>${texts.map((t, i) => panel(i !== 1, t)).join("")}</div></div>`,
      mountVue(wrapper),
    );
    expect(actual).toBe(expected);
  });
});

describe("SgTabs behaviour", () => {
  const tabs = [{ label: "One" }, { label: "Two" }, { label: "Three", disabled: true }, { label: "Four" }];
  const slots = panels("a", "b", "c", "d");
  const tabEls = (host: HTMLElement) => Array.from(host.querySelectorAll<HTMLButtonElement>(".sg-tabs__tab"));
  const panelEls = (host: HTMLElement) => Array.from(host.querySelectorAll<HTMLElement>(".sg-tabs__panel"));
  const key = (el: Element, k: string) => el.dispatchEvent(new KeyboardEvent("keydown", { key: k, bubbles: true, cancelable: true }));

  it("wires tablist, tab, tabpanel, aria-controls and aria-labelledby; panels are focusable", () => {
    const host = mountVue(SgTabs, { tabs, label: "x" }, slots);
    expect(host.querySelector(".sg-tabs__list")!.getAttribute("role")).toBe("tablist");
    tabEls(host).forEach((t, i) => {
      const p = panelEls(host)[i];
      expect(t.getAttribute("role")).toBe("tab");
      expect(t.getAttribute("aria-controls")).toBe(p.id);
      expect(p.getAttribute("aria-labelledby")).toBe(t.id);
      expect(p.getAttribute("role")).toBe("tabpanel");
      expect(p.tabIndex).toBe(0);
    });
    expect(tabEls(host).map((t) => t.tabIndex)).toEqual([0, -1, -1, -1]);
    expect(host.querySelector(".sg-tabs__list")!.hasAttribute("data-sg-ready")).toBe(true);
  });
  it("click shows the panel and emits update:modelValue and change with index and id", async () => {
    const seen: number[] = [];
    const changes: { index: number; id: string }[] = [];
    const host = mountVue(SgTabs, { tabs, "onUpdate:modelValue": (v: number) => seen.push(v), onChange: (d: { index: number; id: string }) => changes.push(d) }, slots);
    tabEls(host)[1].click();
    await nextTick();
    expect(seen).toEqual([1]);
    expect(changes).toEqual([{ index: 1, id: tabEls(host)[1].id }]);
    expect(panelEls(host).map((p) => p.hidden)).toEqual([true, false, true, true]);
    expect(tabEls(host)[1].getAttribute("aria-selected")).toBe("true");
  });
  it("arrows move, show and focus, wrap and skip disabled; Home and End", async () => {
    const host = mountVue(SgTabs, { tabs }, slots);
    const t = tabEls(host);
    t[0].focus();
    key(t[0], "ArrowRight");
    await nextTick();
    expect(document.activeElement).toBe(t[1]);
    expect(panelEls(host)[1].hidden).toBe(false);
    key(t[1], "ArrowRight");
    await nextTick();
    expect(document.activeElement).toBe(t[3]);
    key(t[3], "ArrowRight");
    await nextTick();
    expect(document.activeElement).toBe(t[0]);
    key(t[0], "ArrowLeft");
    await nextTick();
    expect(document.activeElement).toBe(t[3]);
    key(t[3], "Home");
    await nextTick();
    expect(document.activeElement).toBe(t[0]);
    key(t[0], "End");
    await nextTick();
    expect(document.activeElement).toBe(t[3]);
    expect(panelEls(host).map((p) => p.hidden)).toEqual([true, true, true, false]);
  });
  it("disabled tabs do not select", () => {
    const seen: number[] = [];
    const host = mountVue(SgTabs, { tabs, "onUpdate:modelValue": (v: number) => seen.push(v) }, slots);
    tabEls(host)[2].click();
    expect(seen).toEqual([]);
  });
  it("named slots by key", () => {
    const host = mountVue(SgTabs, { tabs: [{ label: "A", key: "a" }, { label: "B", key: "b" }] }, { a: () => "alpha", b: () => "beta" });
    expect(panelEls(host).map((p) => p.textContent)).toEqual(["alpha", "beta"]);
  });
});
