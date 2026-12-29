import { describe, it, expect } from "vitest";
import { h, nextTick } from "vue";
import { mountVue, parity } from "./helpers";
import { SgField } from "../src/field";

// Allowed difference (applied by `check`): the vanilla markup carries `value` as an attribute, Vue binds the value property through
// v-model. The property is mirrored to an attribute on the Vue side before comparing (empty means no attribute).
function check(vanillaHtml: string, vueRoot: HTMLElement) {
  vueRoot.querySelectorAll<HTMLInputElement>("input.sg-field__input, textarea.sg-field__input").forEach((i) => (i.value ? i.setAttribute("value", i.value) : i.removeAttribute("value")));
  const { expected, actual } = parity(vanillaHtml, vueRoot);
  expect(actual).toBe(expected);
}
const mag = `<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><circle cx="7" cy="7" r="4.75" stroke="currentColor" stroke-width="1.5"/><path d="M10.6 10.6L14 14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>`;
const x = `<svg class="sg-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>`;
const help = (t: string) => `<div class="sg-field__foot"><p class="sg-field__help">${t}</p></div>`;

describe("SgField parity with the catalogue markup", () => {
  it("text field", () => {
    check(
      `<div class="sg-field"><div class="sg-field__control"><input class="sg-field__input" id="f1" placeholder=" " autocomplete="off"><label class="sg-field__label" for="f1">Work email</label></div>${help("We only use this to send the invite.")}</div>`,
      mountVue(SgField, { label: "Work email", id: "f1", autocomplete: "off", helper: "We only use this to send the invite." }),
    );
  });
  it("search and search, filled", () => {
    const search = (id: string, foot: string, value = "") =>
      `<div class="sg-field sg-field--search"><div class="sg-field__control"><span class="sg-field__affix">${mag}</span><input class="sg-field__input" type="search" id="${id}" placeholder=" " autocomplete="off"${value}><label class="sg-field__label" for="${id}">Search components</label><button type="button" class="sg-field__clear" aria-label="Clear search">${x}</button></div>${foot}</div>`;
    check(search("f10", help("Filters as you type. Esc clears.")), mountVue(SgField, { label: "Search components", type: "search", id: "f10", autocomplete: "off", helper: "Filters as you type. Esc clears." }));
    const filled = mountVue(SgField, { label: "Search components", type: "search", id: "f11", autocomplete: "off", modelValue: "Tag" });
    check(search("f11", "", ' value="Tag"'), filled);
    expect(filled.querySelector<HTMLInputElement>("input")!.value).toBe("Tag");
  });
  it("filled, with counter", () => {
    const host = mountVue(SgField, { label: "Role", id: "f2", maxlength: 40, modelValue: "Design systems lead", helper: "Shown on your profile." });
    check(
      `<div class="sg-field"><div class="sg-field__control"><input class="sg-field__input" id="f2" placeholder=" " maxlength="40" value="Design systems lead"><label class="sg-field__label" for="f2">Role</label></div><div class="sg-field__foot"><p class="sg-field__help">Shown on your profile.</p><span class="sg-field__count">19 / 40</span></div></div>`,
      host,
    );
  });
  it("error", () => {
    const host = mountVue(SgField, { label: "Work email", id: "f3", modelValue: "piyush@", error: "Enter a full address, like name@company.com." });
    check(
      `<div class="sg-field" data-invalid="true"><div class="sg-field__control"><input class="sg-field__input" id="f3" placeholder=" " value="piyush@" aria-invalid="true" aria-describedby="f3e"><label class="sg-field__label" for="f3">Work email</label></div><div class="sg-field__foot"><p class="sg-field__error" id="f3e">Enter a full address, like name@company.com.</p></div></div>`,
      host,
    );
  });
  it("disabled and read only", () => {
    check(
      `<div class="sg-field"><div class="sg-field__control"><input class="sg-field__input" id="f4" placeholder=" " value="Locked by your admin" disabled><label class="sg-field__label" for="f4">Workspace</label></div></div>`,
      mountVue(SgField, { label: "Workspace", id: "f4", modelValue: "Locked by your admin", disabled: true }),
    );
    check(
      `<div class="sg-field"><div class="sg-field__control"><input class="sg-field__input" id="f5" placeholder=" " value="SG-2041" readonly><label class="sg-field__label" for="f5">Reference</label></div></div>`,
      mountVue(SgField, { label: "Reference", id: "f5", modelValue: "SG-2041", readonly: true }),
    );
  });
  it("forced hover and focus", () => {
    for (const [s, id] of [["hover", "f6"], ["focus", "f7"]] as const)
      check(
        `<div class="sg-field"><div class="sg-field__control" data-state="${s}"><input class="sg-field__input" id="${id}" placeholder=" "><label class="sg-field__label" for="${id}">${s}</label></div></div>`,
        mountVue(SgField, { label: s, id, state: s }),
      );
  });
  it("text area", () => {
    check(
      `<div class="sg-field sg-field--textarea"><div class="sg-field__control"><textarea class="sg-field__input" id="f8" placeholder=" " maxlength="200"></textarea><label class="sg-field__label" for="f8">What should we know?</label></div><div class="sg-field__foot"><p class="sg-field__help">Plain text only.</p><span class="sg-field__count">0 / 200</span></div></div>`,
      mountVue(SgField, { label: "What should we know?", type: "textarea", id: "f8", maxlength: 200, helper: "Plain text only." }),
    );
  });
  it("native select", () => {
    check(
      `<div class="sg-field sg-field--select"><div class="sg-field__control"><select class="sg-field__input" id="f9"><option>Design</option><option>Engineering</option><option>Product</option></select><label class="sg-field__label" for="f9">Team</label></div>${help("Native menu: best on phones.")}</div>`,
      mountVue(SgField, { label: "Team", type: "select", id: "f9", helper: "Native menu: best on phones." }, {
        default: () => ["Design", "Engineering", "Product"].map((o) => h("option", o)),
      }),
    );
  });
});

describe("SgField behaviour", () => {
  const input = (host: HTMLElement) => host.querySelector<HTMLInputElement>(".sg-field__input")!;
  const type = (el: HTMLInputElement, v: string) => {
    el.value = v;
    el.dispatchEvent(new Event("input", { bubbles: true }));
  };

  // The parity tests above load the vanilla script, whose document listeners also clear a search field. The Vue handler is
  // checked by its last emitted value and emitted event, not by the number of update events.
  it("typing updates v-model and the counter", async () => {
    const seen: string[] = [];
    const host = mountVue(SgField, { label: "L", maxlength: 10, modelValue: "", "onUpdate:modelValue": (v: string) => seen.push(v) });
    type(input(host), "abc");
    expect(seen).toEqual(["abc"]);
  });
  it("uncontrolled: the counter follows typing", async () => {
    const host = mountVue(SgField, { label: "L", maxlength: 10 });
    expect(host.querySelector(".sg-field__count")!.textContent).toBe("0 / 10");
    type(input(host), "abc");
    await nextTick();
    expect(host.querySelector(".sg-field__count")!.textContent).toBe("3 / 10");
  });
  it("clear button empties, focuses and emits", async () => {
    const seen: string[] = [];
    let cleared = 0;
    const host = mountVue(SgField, { label: "L", type: "search", modelValue: "abc", onClear: () => cleared++, "onUpdate:modelValue": (v: string) => seen.push(v) });
    host.querySelector<HTMLButtonElement>(".sg-field__clear")!.click();
    expect(seen.at(-1)).toBe("");
    expect(cleared).toBe(1);
    expect(document.activeElement).toBe(input(host));
  });
  it("Escape clears a search field with a value and prevents default", () => {
    const seen: string[] = [];
    const host = mountVue(SgField, { label: "L", type: "search", modelValue: "abc", "onUpdate:modelValue": (v: string) => seen.push(v) });
    const e = new KeyboardEvent("keydown", { key: "Escape", bubbles: true, cancelable: true });
    input(host).dispatchEvent(e);
    expect(seen.at(-1)).toBe("");
    expect(e.defaultPrevented).toBe(true);
  });
  it("Escape does nothing in other fields or when empty", () => {
    const seen: string[] = [];
    const a = mountVue(SgField, { label: "L", modelValue: "abc", "onUpdate:modelValue": (v: string) => seen.push(v) });
    const e = new KeyboardEvent("keydown", { key: "Escape", bubbles: true, cancelable: true });
    input(a).dispatchEvent(e);
    const b = mountVue(SgField, { label: "L", type: "search", modelValue: "", "onUpdate:modelValue": (v: string) => seen.push(v) });
    input(b).dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true, cancelable: true }));
    expect(seen).toEqual([]);
    expect(e.defaultPrevented).toBe(false);
  });
  it("label is linked to the control, with a generated id when none is given", () => {
    const host = mountVue(SgField, { label: "L" });
    const l = host.querySelector("label")!;
    expect(l.htmlFor).toBe(input(host).id);
    expect(input(host).id).not.toBe("");
  });
  it("error links aria-describedby to the message", () => {
    const host = mountVue(SgField, { label: "L", error: "Bad" });
    const err = host.querySelector(".sg-field__error")!;
    expect(input(host).getAttribute("aria-describedby")).toBe(err.id);
    expect(input(host).getAttribute("aria-invalid")).toBe("true");
  });
  it("select v-model round trip", () => {
    const seen: string[] = [];
    const host = mountVue(SgField, { label: "T", type: "select", "onUpdate:modelValue": (v: string) => seen.push(v) }, {
      default: () => [h("option", { value: "a" }, "A"), h("option", { value: "b" }, "B")],
    });
    const s = host.querySelector("select")!;
    s.value = "b";
    s.dispatchEvent(new Event("change", { bubbles: true }));
    expect(seen).toEqual(["b"]);
  });
});
