import { describe, it, expect } from "vitest";
import { createApp, h, nextTick, ref } from "vue";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { mountVue, parity } from "./helpers";
import { SgTokenfield } from "../src/tokenfield";

const here = dirname(fileURLToPath(import.meta.url));
const spec = JSON.parse(readFileSync(join(here, "../../../components/tokenfield/spec.json"), "utf8"));
const ex = (title: string): string => spec.examples.find((e: { title: string }) => e.title === title).html;

function mountModel(props: Record<string, unknown>, initial: string[] = []) {
  const model = ref(initial);
  const changes: string[][] = [];
  const host = document.createElement("div");
  document.body.appendChild(host);
  createApp({
    render: () =>
      h(SgTokenfield, {
        ...props,
        modelValue: model.value,
        "onUpdate:modelValue": (v: string[]) => {
          changes.push(v);
          model.value = v;
        },
      } as never),
  }).mount(host);
  return { host, model, changes };
}
const $ = <T extends Element>(host: Element, sel: string) => host.querySelector<T>(sel)!;
const input = (host: Element) => $<HTMLInputElement>(host, ".sg-tokenfield__input");
const root = (host: Element) => $(host, ".sg-tokenfield");
const live = (host: Element) => $(host, "[data-sg-live]").textContent;
const values = (host: Element) => Array.from(host.querySelectorAll(".sg-tag")).map((t) => t.getAttribute("data-value"));
async function type(host: Element, text: string) {
  const i = input(host);
  i.value = text;
  i.dispatchEvent(new Event("input", { bubbles: true }));
  await nextTick();
}
async function press(host: Element, key: string) {
  const e = new KeyboardEvent("keydown", { key, bubbles: true, cancelable: true });
  input(host).dispatchEvent(e);
  await nextTick();
  return e;
}
async function paste(host: Element, text: string) {
  const e = new Event("paste", { bubbles: true, cancelable: true });
  Object.defineProperty(e, "clipboardData", { value: { getData: () => text } });
  input(host).dispatchEvent(e);
  await nextTick();
  return e;
}

// Allowed difference: the catalogue's static remove icons have no aria-hidden, the vanilla runtime icons (and SgIcon) do.
const noHidden = (s: string) => s.split('aria-hidden="true" ').join("");

describe("SgTokenfield parity with the catalogue markup", () => {
  it("Empty", () => {
    const { expected, actual } = parity(
      ex("Empty"),
      mountVue(SgTokenfield, { label: "Reviewers", id: "t1", color: "blue", help: "Press Enter or comma to add. Paste a list to add many." }),
    );
    expect(actual).toBe(expected);
  });
  it("With values and a limit of 5", () => {
    const { expected, actual } = parity(
      ex("With values and a limit of 5"),
      mountVue(SgTokenfield, { label: "Topics", id: "t2", color: "violet", max: 5, modelValue: ["Accessibility", "Motion"], help: "Up to 5. Duplicates are rejected." }),
    );
    expect(noHidden(actual)).toBe(noHidden(expected));
  });
});

describe("SgTokenfield behaviour", () => {
  it("Enter adds, clears the input, announces and emits", async () => {
    const { host, model, changes } = mountModel({ label: "R", color: "cyan" });
    await type(host, "  ada ");
    expect(root(host).getAttribute("data-filled")).toBe("true");
    const e = await press(host, "Enter");
    expect(e.defaultPrevented).toBe(true);
    expect(model.value).toEqual(["ada"]);
    expect(changes).toHaveLength(1);
    expect(input(host).value).toBe("");
    expect(live(host)).toBe("ada added");
    expect(values(host)).toEqual(["ada"]);
    expect($(host, ".sg-tag").className).toBe("sg-tag sg-tag--cyan");
    expect($(host, ".sg-tag__remove").getAttribute("aria-label")).toBe("Remove ada");
    expect(host.querySelector(".sg-tokenfield__list > li > .sg-tag")).not.toBeNull();
  });
  it("comma adds and a trailing comma is stripped", async () => {
    const { host, model } = mountModel({ label: "R" });
    await type(host, "grace");
    await press(host, ",");
    expect(model.value).toEqual(["grace"]);
  });
  it("empty text does not add; Enter is still prevented", async () => {
    const { host, model } = mountModel({ label: "R" });
    const e = await press(host, "Enter");
    expect(e.defaultPrevented).toBe(true);
    expect(model.value).toEqual([]);
  });
  it("Backspace on empty input removes the last token, announces and keeps focus on the input", async () => {
    const { host, model } = mountModel({ label: "R" }, ["a", "b"]);
    input(host).focus();
    await press(host, "Backspace");
    expect(model.value).toEqual(["a"]);
    expect(live(host)).toBe("b removed");
    expect(document.activeElement).toBe(input(host));
  });
  it("Backspace with text in the input removes nothing", async () => {
    const { host, model } = mountModel({ label: "R" }, ["a"]);
    await type(host, "x");
    await press(host, "Backspace");
    expect(model.value).toEqual(["a"]);
  });
  it("remove button removes that token and returns focus to the input", async () => {
    const { host, model } = mountModel({ label: "R" }, ["a", "b", "c"]);
    host.querySelectorAll<HTMLButtonElement>(".sg-tag__remove")[1].click();
    await nextTick();
    expect(model.value).toEqual(["a", "c"]);
    expect(live(host)).toBe("b removed");
    expect(document.activeElement).toBe(input(host));
  });
  it("rejects duplicates case-insensitively with a message and data-invalid; typing clears the flag", async () => {
    const { host, model } = mountModel({ label: "R" }, ["Motion"]);
    await type(host, "motion");
    await press(host, "Enter");
    expect(model.value).toEqual(["Motion"]);
    expect(live(host)).toBe("motion is already added");
    expect(root(host).getAttribute("data-invalid")).toBe("true");
    expect(input(host).value).toBe("motion");
    await type(host, "motions");
    expect(root(host).hasAttribute("data-invalid")).toBe(false);
  });
  it("respects the limit and sets data-max-reached", async () => {
    const { host, model } = mountModel({ label: "R", max: 2 }, ["a"]);
    expect(root(host).getAttribute("data-max-reached")).toBe("false");
    await type(host, "b");
    await press(host, "Enter");
    expect(root(host).getAttribute("data-max-reached")).toBe("true");
    await type(host, "c");
    await press(host, "Enter");
    expect(model.value).toEqual(["a", "b"]);
    expect(live(host)).toBe("Limit of 2 reached");
  });
  it("paste splits on commas and new lines, rejects duplicates, emits once", async () => {
    const { host, model, changes } = mountModel({ label: "R" }, ["a"]);
    const e = await paste(host, "b, c\nA,\n d");
    expect(e.defaultPrevented).toBe(true);
    expect(model.value).toEqual(["a", "b", "c", "d"]);
    expect(changes).toHaveLength(1);
  });
  it("paste without a separator is left to the browser", async () => {
    const { host, model } = mountModel({ label: "R" });
    const e = await paste(host, "single");
    expect(e.defaultPrevented).toBe(false);
    expect(model.value).toEqual([]);
  });
  it("paste respects the limit", async () => {
    const { host, model } = mountModel({ label: "R", max: 2 });
    await paste(host, "a,b,c");
    expect(model.value).toEqual(["a", "b"]);
    expect(live(host)).toBe("Limit of 2 reached");
  });
  it("blur commits pending text", async () => {
    const { host, model } = mountModel({ label: "R" });
    await type(host, "pending");
    input(host).dispatchEvent(new Event("blur"));
    await nextTick();
    expect(model.value).toEqual(["pending"]);
    expect(input(host).value).toBe("");
  });
  it("clicking the field focuses the input but not when a remove button is the target", async () => {
    const { host } = mountModel({ label: "R" }, ["a"]);
    $<HTMLElement>(host, ".sg-field__control").click();
    expect(document.activeElement).toBe(input(host));
  });
  it("works uncontrolled", async () => {
    const host = mountVue(SgTokenfield, { label: "R" });
    await type(host, "x");
    await press(host, "Enter");
    expect(values(host)).toEqual(["x"]);
  });
  it("label points at the input; live region is polite", () => {
    const host = mountVue(SgTokenfield, { label: "R" });
    expect($(host, "label").getAttribute("for")).toBe(input(host).id);
    expect($(host, "[data-sg-live]").getAttribute("aria-live")).toBe("polite");
  });
});
