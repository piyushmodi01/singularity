import { describe, it, expect, afterEach, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { normalise, vanilla } from "./helpers";
import { SgToast, SgToaster, useToast } from "../src/toast";

const here = dirname(fileURLToPath(import.meta.url));
const spec = JSON.parse(readFileSync(join(here, "../../../components/toast/spec.json"), "utf8"));
const toast = useToast();

const unmounts: Array<() => void> = [];
function mountToaster() {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp({ render: () => h(SgToaster) });
  app.mount(host);
  unmounts.push(() => app.unmount());
}

afterEach(() => {
  vi.useRealTimers();
  toast.clear();
  unmounts.splice(0).forEach((u) => u());
  document.body.innerHTML = "";
});

const live = () => Array.from(document.querySelectorAll<HTMLElement>(".sg-toast"));

describe("SgToaster parity with Singularity.toast", () => {
  const trigger = document.createElement("template");
  trigger.innerHTML = spec.examples[0].html;
  const buttons = Array.from(trigger.content.querySelectorAll("button"));
  const cases = buttons.map((b) => ({
    label: b.textContent!,
    kind: b.getAttribute("data-kind")!,
    title: b.getAttribute("data-sg-toast")!,
    message: b.getAttribute("data-message") || undefined,
    undo: b.hasAttribute("data-undo"),
  }));

  for (const [i, c] of cases.entries()) {
    it(`trigger: ${c.label}`, async () => {
      const host = vanilla(spec.examples[0].html);
      host.querySelectorAll("button")[i].click();
      const region = document.querySelector(".sg-toasts")!;
      const expected = normalise(region);
      region.remove();
      host.remove();

      mountToaster();
      toast.show({ kind: c.kind as any, title: c.title, message: c.message, action: c.undo ? { label: "Undo" } : undefined });
      await nextTick();
      expect(normalise(document.querySelector(".sg-toasts")!)).toBe(expected);
    });
  }

  it("specimen", () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({
      render: () => h(SgToast, { kind: "success", title: "Saved", message: "Your changes are live.", style: { animation: "none" } }),
    });
    app.mount(host);
    unmounts.push(() => app.unmount());
    // Allowed differences: the static specimen has no role (the real toast does), and SgIcon sets aria-hidden on its svgs.
    // The inline style is written as an object, so Vue serialises it as "animation: none".
    const vanillaHtml = spec.examples[1].html
      .replace(/<svg class="sg-icon"/g, '<svg class="sg-icon" aria-hidden="true"')
      .replace('class="sg-toast sg-toast--success"', 'class="sg-toast sg-toast--success" role="status"')
      .replace("animation:none", "animation: none");
    expect(normalise(host)).toBe(normalise(vanilla(vanillaHtml)));
  });
});

describe("SgToaster behaviour", () => {
  it("the region is a polite live region named Notifications, present before any toast", async () => {
    mountToaster();
    await nextTick();
    const r = document.querySelector(".sg-toasts")!;
    expect(r.getAttribute("role")).toBe("region");
    expect(r.getAttribute("aria-label")).toBe("Notifications");
    expect(r.getAttribute("aria-live")).toBe("polite");
  });
  it("danger uses role=alert, the other kinds role=status", async () => {
    mountToaster();
    for (const k of ["info", "success", "warning", "danger"] as const) toast.show({ kind: k, title: k, duration: 0 });
    await nextTick();
    expect(live().map((e) => e.getAttribute("role"))).toEqual(["status", "status", "status", "alert"]);
  });
  it("info is the default kind", async () => {
    mountToaster();
    toast.show({ title: "x" });
    await nextTick();
    expect(live()[0].className).toBe("sg-toast sg-toast--info");
  });
  it("dismisses after 5 s, leaving first and removed after the exit animation", async () => {
    vi.useFakeTimers();
    mountToaster();
    toast.show({ kind: "success", title: "Saved" });
    await nextTick();
    vi.advanceTimersByTime(4999);
    await nextTick();
    expect(live()[0].hasAttribute("data-leaving")).toBe(false);
    vi.advanceTimersByTime(1);
    await nextTick();
    expect(live()[0].getAttribute("data-leaving")).toBe("true");
    vi.advanceTimersByTime(400);
    await nextTick();
    expect(live()).toHaveLength(0);
  });
  it("animationend removes a leaving toast early", async () => {
    mountToaster();
    toast.show({ title: "x", duration: 0 }).dismiss();
    await nextTick();
    live()[0].dispatchEvent(new Event("animationend"));
    await nextTick();
    expect(live()).toHaveLength(0);
  });
  it("animationend of the entrance animation does not remove it", async () => {
    mountToaster();
    toast.show({ title: "x", duration: 0 });
    await nextTick();
    live()[0].dispatchEvent(new Event("animationend"));
    await nextTick();
    expect(live()).toHaveLength(1);
  });
  it("errors stay", async () => {
    vi.useFakeTimers();
    mountToaster();
    toast.show({ kind: "danger", title: "Could not save" });
    await nextTick();
    vi.advanceTimersByTime(600000);
    await nextTick();
    expect(live()).toHaveLength(1);
    expect(live()[0].hasAttribute("data-leaving")).toBe(false);
  });
  it("an action extends the time to 8 s; duration overrides", async () => {
    vi.useFakeTimers();
    mountToaster();
    toast.show({ title: "Deleted", action: { label: "Undo" } });
    toast.show({ title: "Quick", duration: 1000 });
    await nextTick();
    vi.advanceTimersByTime(1000);
    await nextTick();
    expect(live().map((e) => e.hasAttribute("data-leaving"))).toEqual([false, true]);
    vi.advanceTimersByTime(6999);
    await nextTick();
    expect(live()[0].hasAttribute("data-leaving")).toBe(false);
    vi.advanceTimersByTime(1);
    await nextTick();
    expect(live()[0].getAttribute("data-leaving")).toBe("true");
  });
  it("the action runs onClick once and dismisses", async () => {
    mountToaster();
    const onClick = vi.fn();
    toast.show({ title: "Deleted", action: { label: "Undo", onClick } });
    await nextTick();
    document.querySelector<HTMLElement>(".sg-toast__action")!.click();
    await nextTick();
    expect(onClick).toHaveBeenCalledTimes(1);
    expect(live()[0].getAttribute("data-leaving")).toBe("true");
  });
  it("the dismiss button closes it", async () => {
    mountToaster();
    toast.show({ title: "x", duration: 0 });
    await nextTick();
    expect(document.querySelector(".sg-toast__close")!.getAttribute("aria-label")).toBe("Dismiss");
    document.querySelector<HTMLElement>(".sg-toast__close")!.click();
    await nextTick();
    expect(live()[0].getAttribute("data-leaving")).toBe("true");
  });
  it("shows at most three; the oldest leaves", async () => {
    mountToaster();
    for (const t of ["a", "b", "c", "d"]) toast.show({ title: t, duration: 0 });
    await nextTick();
    expect(live().map((e) => e.hasAttribute("data-leaving"))).toEqual([true, false, false, false]);
  });
  it("hover pauses the timer and resuming leaves at least 1.5 s", async () => {
    vi.useFakeTimers();
    mountToaster();
    toast.show({ title: "x" });
    await nextTick();
    vi.advanceTimersByTime(4000);
    live()[0].dispatchEvent(new MouseEvent("mouseenter"));
    vi.advanceTimersByTime(60000);
    await nextTick();
    expect(live()[0].hasAttribute("data-leaving")).toBe(false);
    live()[0].dispatchEvent(new MouseEvent("mouseleave"));
    vi.advanceTimersByTime(1499);
    await nextTick();
    expect(live()[0].hasAttribute("data-leaving")).toBe(false);
    vi.advanceTimersByTime(1);
    await nextTick();
    expect(live()[0].getAttribute("data-leaving")).toBe("true");
  });
  it("focus pauses too, and the timer stays paused while either hover or focus remains", async () => {
    vi.useFakeTimers();
    mountToaster();
    toast.show({ title: "x" });
    await nextTick();
    const el = live()[0];
    el.dispatchEvent(new MouseEvent("mouseenter"));
    el.dispatchEvent(new FocusEvent("focusin", { bubbles: true }));
    el.dispatchEvent(new MouseEvent("mouseleave"));
    vi.advanceTimersByTime(60000);
    await nextTick();
    expect(el.hasAttribute("data-leaving")).toBe(false);
    el.dispatchEvent(new FocusEvent("focusout", { bubbles: true }));
    vi.advanceTimersByTime(5000);
    await nextTick();
    expect(el.getAttribute("data-leaving")).toBe("true");
  });
  it("moving focus between the toast's own buttons does not resume the timer", async () => {
    vi.useFakeTimers();
    mountToaster();
    toast.show({ title: "x", action: { label: "Undo" } });
    await nextTick();
    const el = live()[0];
    const [action, close] = Array.from(el.querySelectorAll("button"));
    el.dispatchEvent(new FocusEvent("focusin", { bubbles: true }));
    action.dispatchEvent(new FocusEvent("focusout", { bubbles: true, relatedTarget: close }));
    vi.advanceTimersByTime(60000);
    await nextTick();
    expect(el.hasAttribute("data-leaving")).toBe(false);
  });
  it("renders title and message as text, not markup", async () => {
    mountToaster();
    toast.show({ title: "<b>x</b>", message: "<i>y</i>", action: { label: "<u>z</u>" }, duration: 0 });
    await nextTick();
    expect(document.querySelector(".sg-toast__title")!.textContent).toBe("<b>x</b>");
    expect(document.querySelector(".sg-toast b, .sg-toast i, .sg-toast u")).toBeNull();
  });
});
