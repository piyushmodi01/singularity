import { describe, it, expect, vi, afterEach } from "vitest";
import { createApp, h, nextTick, ref } from "vue";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { mountVue, parity } from "./helpers";
import { SgDatepicker } from "../src/datepicker";

const here = dirname(fileURLToPath(import.meta.url));
const spec = JSON.parse(readFileSync(join(here, "../../../components/datepicker/spec.json"), "utf8"));
const ex = (title: string): string => spec.examples.find((e: { title: string }) => e.title === title).html;
const help = "Type 2026-11-03 or pick a day.";

function mountModel(props: Record<string, unknown>, initial: string | null = null) {
  const model = ref<string | null>(initial);
  const changes: (string | null)[] = [];
  const host = document.createElement("div");
  document.body.appendChild(host);
  createApp({
    render: () =>
      h(SgDatepicker, {
        ...props,
        modelValue: model.value,
        "onUpdate:modelValue": (v: string | null) => {
          changes.push(v);
          model.value = v;
        },
      } as never),
  }).mount(host);
  return { host, model, changes };
}
const $ = <T extends Element>(host: Element, sel: string) => host.querySelector<T>(sel)!;
const input = (host: Element) => $<HTMLInputElement>(host, ".sg-field__input");
const panel = (host: Element) => $<HTMLElement>(host, ".sg-datepicker__panel");
const day = (host: Element, iso: string) => $<HTMLButtonElement>(host, `[data-date="${iso}"]`);
const title = (host: Element) => $(host, ".sg-datepicker__title").textContent;
const flush = async () => {
  await nextTick();
  await nextTick();
};
async function key(el: Element, k: string, init: KeyboardEventInit = {}) {
  const e = new KeyboardEvent("keydown", { key: k, bubbles: true, cancelable: true, ...init });
  el.dispatchEvent(e);
  await flush();
  return e;
}
async function typeIn(host: Element, text: string) {
  const i = input(host);
  i.value = text;
  i.dispatchEvent(new Event("input", { bubbles: true }));
  await nextTick();
}
const blur = async (host: Element) => {
  input(host).dispatchEvent(new Event("blur"));
  await flush();
};

afterEach(() => vi.useRealTimers());

// Allowed differences: ids derive from the `id` prop (normalised away); the help text is the `help` prop;
// data-open is absent (not "false") until first opened.
describe("SgDatepicker parity with the catalogue markup", () => {
  it("Single date", () => {
    const { expected, actual } = parity(ex("Single date"), mountVue(SgDatepicker, { label: "Start date", help }));
    expect(actual).toBe(expected);
  });
  it("With a value", () => {
    const { expected, actual } = parity(ex("With a value"), mountVue(SgDatepicker, { label: "Due date", help, modelValue: "2026-11-03" }));
    expect(actual).toBe(expected);
  });
  it("Limited range", () => {
    const { expected, actual } = parity(
      ex("Limited range"),
      mountVue(SgDatepicker, { label: "Review date", help: "Available November 2 to 27.", min: "2026-11-02", max: "2026-11-27", modelValue: "2026-11-12" }),
    );
    expect(actual).toBe(expected);
  });
  it("Week starts on Monday", () => {
    const { expected, actual } = parity(ex("Week starts on Monday"), mountVue(SgDatepicker, { label: "Release date", help, weekStart: 1 }));
    expect(actual).toBe(expected);
  });
  it("Disabled", () => {
    const { expected, actual } = parity(ex("Disabled"), mountVue(SgDatepicker, { label: "Locked date", help: "Set by your admin.", modelValue: "2026-12-01", disabled: true }));
    expect(actual).toBe(expected);
  });
  it("Inline calendar", () => {
    const { expected, actual } = parity(ex("Inline calendar"), mountVue(SgDatepicker, { inline: true, modelValue: "2026-11-03" }));
    expect(actual).toBe(expected);
  });
});

describe("SgDatepicker field and popover", () => {
  it("shows the formatted value and a labelled, linked field", () => {
    const host = mountVue(SgDatepicker, { label: "Due", modelValue: "2026-11-03" });
    expect(input(host).value).toBe("Nov 3, 2026");
    expect($(host, "label").getAttribute("for")).toBe(input(host).id);
    expect(input(host).getAttribute("aria-describedby")).toBe($(host, ".sg-field__error").id);
    const toggle = $(host, ".sg-datepicker__toggle");
    expect(toggle.getAttribute("aria-controls")).toBe(panel(host).id);
    expect(panel(host).hasAttribute("hidden")).toBe(true);
  });
  it("ArrowDown in the field opens on the selected day and focuses it", async () => {
    const { host } = mountModel({ label: "D" }, "2026-11-03");
    input(host).focus();
    const e = await key(input(host), "ArrowDown");
    expect(e.defaultPrevented).toBe(true);
    expect(panel(host).hasAttribute("hidden")).toBe(false);
    expect($(host, ".sg-datepicker__toggle").getAttribute("aria-expanded")).toBe("true");
    expect(title(host)).toBe("November 2026");
    expect(document.activeElement).toBe(day(host, "2026-11-03"));
    expect(day(host, "2026-11-03").getAttribute("tabindex")).toBe("0");
    expect(day(host, "2026-11-04").getAttribute("tabindex")).toBe("-1");
    expect(day(host, "2026-11-03").getAttribute("aria-label")).toBe("Tuesday, November 3, 2026");
    expect(day(host, "2026-11-03").closest("td")!.getAttribute("aria-selected")).toBe("true");
  });
  it("ArrowDown is ignored when disabled or read only", async () => {
    for (const p of [{ disabled: true }, { readonly: true }]) {
      const { host } = mountModel({ label: "D", ...p });
      await key(input(host), "ArrowDown");
      expect(panel(host).hasAttribute("hidden")).toBe(true);
    }
  });
  it("toggle button opens and closes", async () => {
    const { host } = mountModel({ label: "D" }, "2026-11-03");
    const toggle = $<HTMLButtonElement>(host, ".sg-datepicker__toggle");
    toggle.click();
    await flush();
    expect(panel(host).hasAttribute("hidden")).toBe(false);
    toggle.click();
    await flush();
    expect(panel(host).hasAttribute("hidden")).toBe(true);
    expect(toggle.getAttribute("aria-expanded")).toBe("false");
  });
  it("Escape in the field closes without moving focus; Escape in the grid closes and returns focus to the field", async () => {
    const { host } = mountModel({ label: "D" }, "2026-11-03");
    await key(input(host), "ArrowDown");
    await key(input(host), "Escape");
    expect(panel(host).hasAttribute("hidden")).toBe(true);
    await key(input(host), "ArrowDown");
    expect(document.activeElement).toBe(day(host, "2026-11-03"));
    const stop = vi.fn();
    document.body.addEventListener("keydown", stop);
    await key(day(host, "2026-11-03"), "Escape");
    document.body.removeEventListener("keydown", stop);
    expect(stop).not.toHaveBeenCalled();
    expect(panel(host).hasAttribute("hidden")).toBe(true);
    expect(document.activeElement).toBe(input(host));
  });
  it("outside mousedown closes; inside does not", async () => {
    const { host } = mountModel({ label: "D" }, "2026-11-03");
    await key(input(host), "ArrowDown");
    panel(host).dispatchEvent(new MouseEvent("mousedown", { bubbles: true }));
    await flush();
    expect(panel(host).hasAttribute("hidden")).toBe(false);
    document.body.dispatchEvent(new MouseEvent("mousedown", { bubbles: true }));
    await flush();
    expect(panel(host).hasAttribute("hidden")).toBe(true);
  });
  it("focus leaving the widget closes it", async () => {
    vi.useFakeTimers();
    const { host } = mountModel({ label: "D" }, "2026-11-03");
    await key(input(host), "ArrowDown");
    day(host, "2026-11-03").blur();
    host.firstElementChild!.dispatchEvent(new FocusEvent("focusout", { bubbles: true }));
    vi.advanceTimersByTime(5);
    await flush();
    expect(panel(host).hasAttribute("hidden")).toBe(true);
  });
});

describe("SgDatepicker keyboard in the grid", () => {
  const open = async (props: Record<string, unknown> = {}, initial = "2026-11-03") => {
    const m = mountModel({ label: "D", ...props }, initial);
    await key(input(m.host), "ArrowDown");
    return m;
  };
  it("arrow keys move a day or a week and move focus", async () => {
    const { host } = await open();
    await key(day(host, "2026-11-03"), "ArrowLeft");
    expect(document.activeElement).toBe(day(host, "2026-11-02"));
    await key(document.activeElement!, "ArrowRight");
    await key(document.activeElement!, "ArrowRight");
    expect(document.activeElement).toBe(day(host, "2026-11-04"));
    await key(document.activeElement!, "ArrowDown");
    expect(document.activeElement).toBe(day(host, "2026-11-11"));
    await key(document.activeElement!, "ArrowUp");
    expect(document.activeElement).toBe(day(host, "2026-11-04"));
  });
  it("arrows cross month boundaries", async () => {
    const { host } = await open({}, "2026-11-30");
    await key(day(host, "2026-11-30"), "ArrowRight");
    expect(title(host)).toBe("December 2026");
    expect(document.activeElement).toBe(day(host, "2026-12-01"));
  });
  it("Home and End go to the first and last day of the week (Sunday start)", async () => {
    const { host } = await open();
    await key(day(host, "2026-11-03"), "Home");
    expect(document.activeElement).toBe(day(host, "2026-11-01"));
    await key(document.activeElement!, "End");
    expect(document.activeElement).toBe(day(host, "2026-11-07"));
  });
  it("Home and End respect weekStart", async () => {
    const { host } = await open({ weekStart: 1 });
    expect($(host, ".sg-datepicker__weekday").textContent).toBe("Mon");
    await key(day(host, "2026-11-03"), "Home");
    expect(document.activeElement).toBe(day(host, "2026-11-02"));
    await key(document.activeElement!, "End");
    expect(document.activeElement).toBe(day(host, "2026-11-08"));
  });
  it("Page Up/Down change month, Shift changes year; day is clamped to month length", async () => {
    const { host } = await open({}, "2026-01-31");
    await key(day(host, "2026-01-31"), "PageDown");
    expect(title(host)).toBe("February 2026");
    expect(document.activeElement).toBe(day(host, "2026-02-28"));
    await key(document.activeElement!, "PageUp");
    expect(title(host)).toBe("January 2026");
    await key(document.activeElement!, "PageDown", { shiftKey: true });
    expect(title(host)).toBe("January 2027");
    await key(document.activeElement!, "PageUp", { shiftKey: true });
    expect(title(host)).toBe("January 2026");
  });
  it("keys are clamped to min and max", async () => {
    const { host } = await open({ min: "2026-11-02", max: "2026-11-27" }, "2026-11-12");
    await key(day(host, "2026-11-12"), "PageDown");
    expect(document.activeElement).toBe(day(host, "2026-11-27"));
    await key(document.activeElement!, "ArrowLeft", { shiftKey: false });
    await key(document.activeElement!, "PageUp");
    expect(document.activeElement).toBe(day(host, "2026-11-02"));
  });
  it("clicking a day chooses it, emits the ISO string, formats the field, closes and focuses the field", async () => {
    const { host, model, changes } = await open();
    day(host, "2026-11-12").click();
    await flush();
    expect(model.value).toBe("2026-11-12");
    expect(changes).toEqual(["2026-11-12"]);
    expect(input(host).value).toBe("Nov 12, 2026");
    expect(panel(host).hasAttribute("hidden")).toBe(true);
    expect(document.activeElement).toBe(input(host));
    expect($(host, ".sg-datepicker").getAttribute("data-value")).toBe("2026-11-12");
  });
  it("days outside min/max are disabled and the month buttons stop at the range", async () => {
    const { host } = await open({ min: "2026-11-02", max: "2026-11-27" }, "2026-11-12");
    expect(day(host, "2026-11-01").disabled).toBe(true);
    expect(day(host, "2026-11-28").disabled).toBe(true);
    expect(day(host, "2026-11-02").disabled).toBe(false);
    expect($<HTMLButtonElement>(host, '[data-nav="-1"]').disabled).toBe(true);
    expect($<HTMLButtonElement>(host, '[data-nav="1"]').disabled).toBe(true);
    day(host, "2026-11-01").click();
    await flush();
    expect(panel(host).hasAttribute("hidden")).toBe(false);
  });
  it("month buttons change the month; focus moves to the grid when the button becomes disabled", async () => {
    const { host } = await open({ min: "2026-10-05" }, "2026-11-12");
    const prev = $<HTMLButtonElement>(host, '[data-nav="-1"]');
    expect(prev.disabled).toBe(false);
    prev.focus();
    prev.click();
    await flush();
    expect(title(host)).toBe("October 2026");
    expect(prev.disabled).toBe(true);
    expect(document.activeElement).toBe(day(host, "2026-10-12"));
    $<HTMLButtonElement>(host, '[data-nav="1"]').click();
    await flush();
    expect(title(host)).toBe("November 2026");
  });
  it("Today selects today and is disabled when today is out of range", async () => {
    const n = new Date();
    const iso = `${n.getFullYear()}-${String(n.getMonth() + 1).padStart(2, "0")}-${String(n.getDate()).padStart(2, "0")}`;
    const a = await open({}, iso);
    expect(day(a.host, iso).getAttribute("aria-current")).toBe("date");
    $(a.host, ".sg-datepicker__today").dispatchEvent(new MouseEvent("click", { bubbles: true }));
    await flush();
    expect(a.model.value).toBe(iso);
    const b = mountModel({ label: "D", min: "2001-01-01", max: "2001-12-31" });
    await key(input(b.host), "ArrowDown");
    expect($<HTMLButtonElement>(b.host, ".sg-datepicker__today").disabled).toBe(true);
  });
});

describe("SgDatepicker typing", () => {
  it.each([
    ["11/3/2026", "2026-11-03"],
    ["11-03-2026", "2026-11-03"],
    ["11.3.2026", "2026-11-03"],
    ["2026-11-03", "2026-11-03"],
    ["2026-1-5", "2026-01-05"],
    ["Nov 3, 2026", "2026-11-03"],
    ["November 3 2026", "2026-11-03"],
  ])("Enter parses %s", async (text, iso) => {
    const { host, model } = mountModel({ label: "D" });
    await typeIn(host, text);
    await key(input(host), "Enter");
    expect(model.value).toBe(iso);
    expect(input(host).value).toBe(new Intl.DateTimeFormat("en-US", { year: "numeric", month: "short", day: "numeric" }).format(new Date(+iso.slice(0, 4), +iso.slice(5, 7) - 1, +iso.slice(8))));
    expect($(host, ".sg-field").hasAttribute("data-invalid")).toBe(false);
  });
  it("blur commits and reformats", async () => {
    const { host, model } = mountModel({ label: "D" });
    await typeIn(host, "11/3/2026");
    await blur(host);
    expect(model.value).toBe("2026-11-03");
    expect(input(host).value).toBe("Nov 3, 2026");
  });
  it("an unreadable date sets the error, aria-invalid and keeps the model", async () => {
    const { host, model } = mountModel({ label: "D" }, "2026-11-03");
    await typeIn(host, "13/45/2026");
    await key(input(host), "Enter");
    expect(model.value).toBe("2026-11-03");
    expect($(host, ".sg-field").getAttribute("data-invalid")).toBe("true");
    expect(input(host).getAttribute("aria-invalid")).toBe("true");
    expect($(host, ".sg-field__error").textContent).toBe("Enter a date like 2026-11-03.");
  });
  it("February 30 is rejected", async () => {
    const { host, model } = mountModel({ label: "D" });
    await typeIn(host, "2/30/2026");
    await key(input(host), "Enter");
    expect(model.value).toBeNull();
    expect($(host, ".sg-field").getAttribute("data-invalid")).toBe("true");
  });
  it("an out of range date names the range", async () => {
    const { host, model } = mountModel({ label: "D", min: "2026-11-02", max: "2026-11-27" });
    await typeIn(host, "12/1/2026");
    await key(input(host), "Enter");
    expect(model.value).toBeNull();
    expect($(host, ".sg-field__error").textContent).toBe("Choose a date from Nov 2, 2026 to Nov 27, 2026.");
    const only = mountModel({ label: "D", min: "2026-11-02" });
    await typeIn(only.host, "1/1/2026");
    await key(input(only.host), "Enter");
    expect($(only.host, ".sg-field__error").textContent).toBe("Choose Nov 2, 2026 or later.");
    const after = mountModel({ label: "D", max: "2026-11-02" });
    await typeIn(after.host, "1/1/2027");
    await key(after.host.querySelector(".sg-field__input")!, "Enter");
    expect($(after.host, ".sg-field__error").textContent).toBe("Choose Nov 2, 2026 or earlier.");
  });
  it("once invalid, typing a valid date clears the error live without reformatting", async () => {
    const { host, model } = mountModel({ label: "D" });
    await typeIn(host, "nope");
    await blur(host);
    expect($(host, ".sg-field").getAttribute("data-invalid")).toBe("true");
    await typeIn(host, "11/3/2026");
    expect($(host, ".sg-field").hasAttribute("data-invalid")).toBe(false);
    expect(input(host).hasAttribute("aria-invalid")).toBe(false);
    expect(model.value).toBe("2026-11-03");
    expect(input(host).value).toBe("11/3/2026");
  });
  it("clearing the field clears the model with null", async () => {
    const { host, model, changes } = mountModel({ label: "D" }, "2026-11-03");
    await typeIn(host, "");
    await key(input(host), "Enter");
    expect(model.value).toBeNull();
    expect(changes).toEqual([null]);
  });
  it("an unchanged date does not emit", async () => {
    const { host, changes } = mountModel({ label: "D" }, "2026-11-03");
    await key(input(host), "Enter");
    expect(changes).toEqual([]);
  });
  it("an external model change updates the field", async () => {
    const m = mountModel({ label: "D" }, "2026-11-03");
    m.model.value = "2027-02-14";
    await flush();
    expect(input(m.host).value).toBe("Feb 14, 2027");
    m.model.value = null;
    await flush();
    expect(input(m.host).value).toBe("");
  });
  it("uses the locale for names and format", () => {
    const host = mountVue(SgDatepicker, { label: "D", locale: "de-DE", modelValue: "2026-11-03", weekStart: 1 });
    expect(input(host).value).toBe("3. Nov. 2026");
    expect(title(host)).toBe("November 2026");
    expect($(host, ".sg-datepicker__weekday").textContent).toBe("Mo");
  });
  it("committing the untouched formatted value never errors, even where the shown format cannot be re-parsed (fr-FR)", async () => {
    const { host, model, changes } = mountModel({ label: "D", locale: "fr-FR" }, "2026-11-03");
    expect(input(host).value).toBe("3 nov. 2026");
    await blur(host);
    expect($(host, ".sg-field").hasAttribute("data-invalid")).toBe(false);
    expect(model.value).toBe("2026-11-03");
    expect(changes).toEqual([]);
  });
});

describe("SgDatepicker inline", () => {
  it("has no field, an always visible Calendar dialog and no toggle", () => {
    const host = mountVue(SgDatepicker, { inline: true, modelValue: "2026-11-03" });
    expect(host.querySelector(".sg-field")).toBeNull();
    expect(host.querySelector(".sg-datepicker__toggle")).toBeNull();
    expect(panel(host).hasAttribute("hidden")).toBe(false);
    expect(panel(host).getAttribute("aria-label")).toBe("Calendar");
    expect($(host, ".sg-datepicker").className).toBe("sg-datepicker sg-datepicker--inline");
  });
  it("picking keeps the calendar open and focused on the picked day", async () => {
    const { host, model } = mountModel({ inline: true }, "2026-11-03");
    day(host, "2026-11-10").click();
    await flush();
    expect(model.value).toBe("2026-11-10");
    expect(document.activeElement).toBe(day(host, "2026-11-10"));
    expect(panel(host).hasAttribute("hidden")).toBe(false);
  });
  it("arrow keys work and Escape is not intercepted", async () => {
    const { host } = mountModel({ inline: true }, "2026-11-03");
    day(host, "2026-11-03").focus();
    await key(day(host, "2026-11-03"), "ArrowDown");
    expect(document.activeElement).toBe(day(host, "2026-11-10"));
    const e = await key(document.activeElement!, "Escape");
    expect(e.defaultPrevented).toBe(false);
    expect(panel(host).hasAttribute("hidden")).toBe(false);
  });
  it("an external model change moves the visible month", async () => {
    const m = mountModel({ inline: true }, "2026-11-03");
    m.model.value = "2027-03-09";
    await flush();
    expect(title(m.host)).toBe("March 2027");
    expect(day(m.host, "2027-03-09").closest("td")!.getAttribute("aria-selected")).toBe("true");
  });
});
