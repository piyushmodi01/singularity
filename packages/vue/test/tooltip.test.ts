import { describe, it, expect, beforeEach, afterEach, vi } from "vitest";
import { createApp, h, withDirectives, type App } from "vue";
import { mountVue, parity } from "./helpers";
import { SgTooltip, vSgTooltip } from "../src/tooltip";

const apps: App[] = [];
function mountButtons(specs: { text: string; delay?: number; label?: string }[]) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp({
    render: () =>
      h(
        "div",
        specs.map((s) =>
          withDirectives(h("button", { type: "button", "aria-label": s.label }, s.label ?? s.text), [
            [vSgTooltip, s.delay === undefined ? s.text : { text: s.text, delay: s.delay }],
          ]),
        ),
      ),
  });
  app.mount(host);
  apps.push(app);
  return { host, buttons: Array.from(host.querySelectorAll("button")) };
}
const tip = () => document.getElementById("sg-tooltip-live");

describe("v-sg-tooltip", () => {
  beforeEach(() => {
    vi.useFakeTimers();
    window.matchMedia = ((q: string) => ({ matches: true, media: q, addEventListener() {}, removeEventListener() {} })) as never;
    vi.stubGlobal("requestAnimationFrame", (cb: FrameRequestCallback) => setTimeout(() => cb(0), 0));
  });
  afterEach(() => {
    apps.splice(0).forEach((a) => a.unmount());
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it("writes the vanilla data attributes", () => {
    const { buttons } = mountButtons([{ text: "Add a component", delay: 500 }]);
    expect(buttons[0].getAttribute("data-sg-tooltip")).toBe("Add a component");
    expect(buttons[0].getAttribute("data-sg-delay")).toBe("500");
  });
  it("hover opens after 300 ms, with aria-describedby while open", () => {
    const { buttons } = mountButtons([{ text: "Hello" }]);
    buttons[0].dispatchEvent(new MouseEvent("mouseover", { bubbles: true }));
    vi.advanceTimersByTime(299);
    expect(tip()?.getAttribute("data-open")).toBeFalsy();
    vi.advanceTimersByTime(1);
    vi.advanceTimersByTime(1);
    const t = tip()!;
    expect(t.getAttribute("role")).toBe("tooltip");
    expect(t.textContent).toBe("Hello");
    expect(t.getAttribute("data-open")).toBe("true");
    expect(buttons[0].getAttribute("aria-describedby")).toBe(t.id);
  });
  it("hover does nothing without a fine pointer", () => {
    window.matchMedia = ((q: string) => ({ matches: false, media: q })) as never;
    const { buttons } = mountButtons([{ text: "Hello" }]);
    buttons[0].dispatchEvent(new MouseEvent("mouseover", { bubbles: true }));
    vi.advanceTimersByTime(1000);
    expect(tip()).toBeNull();
  });
  it("mouse out closes and removes aria-describedby", () => {
    const { buttons } = mountButtons([{ text: "Hello" }]);
    buttons[0].dispatchEvent(new MouseEvent("mouseover", { bubbles: true }));
    vi.advanceTimersByTime(310);
    buttons[0].dispatchEvent(new MouseEvent("mouseout", { bubbles: true, relatedTarget: document.body }));
    expect(tip()!.hasAttribute("data-open")).toBe(false);
    expect(buttons[0].hasAttribute("aria-describedby")).toBe(false);
  });
  it("mouse out before the delay cancels it", () => {
    const { buttons } = mountButtons([{ text: "Hello" }]);
    buttons[0].dispatchEvent(new MouseEvent("mouseover", { bubbles: true }));
    buttons[0].dispatchEvent(new MouseEvent("mouseout", { bubbles: true, relatedTarget: document.body }));
    vi.advanceTimersByTime(1000);
    expect(tip()).toBeNull();
  });
  it("keyboard focus-visible opens immediately; blur closes", () => {
    const { buttons } = mountButtons([{ text: "Hello" }]);
    buttons[0].focus();
    vi.advanceTimersByTime(1);
    expect(tip()!.getAttribute("data-open")).toBe("true");
    buttons[0].blur();
    expect(tip()!.hasAttribute("data-open")).toBe(false);
  });
  it("focus that is not focus-visible does not open", () => {
    const { buttons } = mountButtons([{ text: "Hello" }]);
    vi.spyOn(buttons[0], "matches").mockReturnValue(false);
    buttons[0].focus();
    vi.advanceTimersByTime(10);
    expect(tip()).toBeNull();
  });
  it("Escape dismisses without moving focus", () => {
    const { buttons } = mountButtons([{ text: "Hello" }]);
    buttons[0].focus();
    vi.advanceTimersByTime(1);
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    expect(tip()!.hasAttribute("data-open")).toBe(false);
    expect(buttons[0].hasAttribute("aria-describedby")).toBe(false);
    expect(document.activeElement).toBe(buttons[0]);
  });
  it("keeps an existing aria-describedby and restores it", () => {
    const { buttons } = mountButtons([{ text: "Hello" }]);
    buttons[0].setAttribute("aria-describedby", "other");
    buttons[0].focus();
    expect(buttons[0].getAttribute("aria-describedby")).toBe("other sg-tooltip-live");
    buttons[0].blur();
    expect(buttons[0].getAttribute("aria-describedby")).toBe("other");
  });
  it("places above, and flips below when there is no room", () => {
    const { buttons } = mountButtons([{ text: "Hello" }]);
    const rect = (top: number) => ({ top, bottom: top + 20, left: 100, right: 140, width: 40, height: 20, x: 100, y: top, toJSON() {} });
    buttons[0].getBoundingClientRect = () => rect(200) as DOMRect;
    buttons[0].focus();
    expect(tip()!.getAttribute("data-placement")).toBe("top");
    buttons[0].blur();
    buttons[0].getBoundingClientRect = () => rect(2) as DOMRect;
    buttons[0].focus();
    expect(tip()!.getAttribute("data-placement")).toBe("bottom");
  });
  it("uses one shared floating element", () => {
    const { buttons } = mountButtons([{ text: "A" }, { text: "B" }]);
    buttons[0].focus();
    buttons[1].focus();
    expect(document.querySelectorAll("#sg-tooltip-live").length).toBe(1);
    expect(tip()!.textContent).toBe("B");
  });
  it("removes its listeners and element when unmounted", () => {
    const { buttons } = mountButtons([{ text: "Hello" }]);
    apps.splice(0).forEach((a) => a.unmount());
    expect(tip()).toBeNull();
    expect(buttons[0].isConnected).toBe(false);
  });
});

// Last on purpose: parity() loads the vanilla script, whose document listeners would also react to data-sg-tooltip.
describe("SgTooltip specimen parity", () => {
  it("static open specimen", () => {
    const { expected, actual } = parity(
      `<span class="sg-tooltip sg-tooltip--static" data-open="true" style="opacity:1;transform:none">Shortcut: press / to search</span>`,
      mountVue(SgTooltip, {}, { default: () => "Shortcut: press / to search" }),
    );
    // Allowed difference: Vue serialises the inline style with spaces ("opacity: 1; transform: none").
    expect(actual.replace(/: /g, ":")).toBe(expected.replace(/: /g, ":"));
  });
});

