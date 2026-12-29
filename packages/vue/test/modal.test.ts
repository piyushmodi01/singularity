import { describe, it, expect, afterEach } from "vitest";
import { createApp, h, nextTick, ref, type Ref } from "vue";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { normalise, vanilla } from "./helpers";
import { SgModal } from "../src/modal";

const here = dirname(fileURLToPath(import.meta.url));
const spec = JSON.parse(readFileSync(join(here, "../../../components/modal/spec.json"), "utf8"));
const specHtml: string = spec.examples[0].html;

function specModal(id: string): string {
  const t = document.createElement("template");
  t.innerHTML = specHtml;
  const el = t.content.querySelector("#" + id)!.outerHTML;
  // Allowed difference: SgIcon always sets aria-hidden on the decorative svg; the catalogue markup omits it.
  return el.replace(/<svg class="sg-icon"/g, '<svg class="sg-icon" aria-hidden="true"');
}

const apps: Array<() => void> = [];
afterEach(() => {
  apps.splice(0).forEach((u) => u());
  document.body.innerHTML = "";
  document.body.style.overflow = "";
});

async function flush() {
  await nextTick();
  await nextTick();
}

function mount(props: Record<string, unknown>, slots: Record<string, (p: any) => unknown>, open = false) {
  const model = ref(open);
  const events: string[] = [];
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp({
    render: () =>
      h(
        SgModal,
        {
          ...props,
          modelValue: model.value,
          "onUpdate:modelValue": (v: boolean) => (model.value = v),
          onOpen: () => events.push("open"),
          onClose: () => events.push("close"),
        },
        slots as any,
      ),
  });
  app.config.idPrefix = "t" + apps.length + "-" + Math.random().toString(36).slice(2, 6);
  app.mount(host);
  apps.push(() => app.unmount());
  return { model: model as Ref<boolean>, events, el: () => document.getElementById(props.id as string)! };
}

const wrap = (el: Element, stripTitleIds = false) => {
  const d = document.createElement("div");
  d.appendChild(el.cloneNode(true));
  // Allowed difference: Vue renders ids on the title and description from the start; vanilla assigns them on open.
  if (stripTitleIds) d.querySelectorAll(".sg-modal__title,.sg-modal__desc").forEach((e) => e.removeAttribute("id"));
  return d;
};

const field = () =>
  h("div", { class: "sg-field" }, [
    h("div", { class: "sg-field__control" }, [
      h("input", { class: "sg-field__input", id: "m1", placeholder: " ", value: "Piyush" }),
      h("label", { class: "sg-field__label", for: "m1" }, "Display name"),
    ]),
  ]);

const editSlots = {
  default: () => field(),
  footer: () => [
    h("button", { class: "sg-btn sg-btn--ghost", "data-sg-close": "" }, "Cancel"),
    h("button", { class: "sg-btn sg-btn--primary", "data-sg-close": "" }, "Save changes"),
  ],
};
const editProps = { id: "v-edit", title: "Edit profile", description: "Changes are visible to your team." };
const delProps = { id: "v-del", size: "sm", variant: "confirm", title: "Delete this project?", description: "Its 14 pages and all comments are removed for everyone. This cannot be undone." };
const delSlots = {
  footer: () => [
    h("button", { class: "sg-btn sg-btn--secondary", "data-sg-close": "" }, "Keep project"),
    h("button", { class: "sg-btn sg-btn--danger", "data-sg-close": "" }, "Delete project"),
  ],
};

describe("SgModal parity with the catalogue markup", () => {
  it("closed: edit dialog (Open it, example 1)", () => {
    const m = mount(editProps, editSlots);
    expect(normalise(wrap(m.el(), true))).toBe(normalise(vanilla(specModal("m-edit"))));
  });
  it("closed: confirm dialog (Open it, example 2)", () => {
    const m = mount(delProps, delSlots);
    expect(normalise(wrap(m.el(), true))).toBe(normalise(vanilla(specModal("m-del"))));
  });
  it("open: roles, aria wiring, tabindex and layer match what Singularity.modal.open sets", async () => {
    for (const [id, props, slots] of [["m-edit", editProps, editSlots], ["m-del", delProps, delSlots]] as const) {
      const host = vanilla(specModal(id));
      (window as any).Singularity.modal.open(id);
      const expected = normalise(host.querySelector("#" + id)!.parentElement!);
      (window as any).Singularity.modal.close(id);
      host.remove();
      const m = mount(props, slots, true);
      await flush();
      expect(normalise(wrap(m.el()))).toBe(expected);
      apps.splice(0).forEach((u) => u());
    }
  });
});

describe("SgModal behaviour", () => {
  it("v-model opens and closes, and emits open/close", async () => {
    const m = mount(editProps, editSlots);
    expect(m.el().hidden).toBe(true);
    m.model.value = true;
    await flush();
    expect(m.el().hidden).toBe(false);
    expect(m.events).toEqual(["open"]);
    m.model.value = false;
    await flush();
    expect(m.el().hidden).toBe(true);
    expect(m.events).toEqual(["open", "close"]);
  });
  it("Escape closes; persistent ignores Escape and scrim", async () => {
    const m = mount(editProps, editSlots, true);
    await flush();
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    await flush();
    expect(m.model.value).toBe(false);

    const p = mount({ ...editProps, id: "v-p", persistent: true }, editSlots, true);
    await flush();
    expect(p.el().hasAttribute("data-persistent")).toBe(true);
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    p.el().querySelector<HTMLElement>(".sg-modal__scrim")!.click();
    await flush();
    expect(p.model.value).toBe(true);
  });
  it("scrim and close button close it; footer slot receives close", async () => {
    const a = mount(editProps, editSlots, true);
    await flush();
    a.el().querySelector<HTMLElement>(".sg-modal__scrim")!.click();
    await flush();
    expect(a.model.value).toBe(false);
    a.model.value = true;
    await flush();
    a.el().querySelector<HTMLElement>(".sg-modal__close")!.click();
    await flush();
    expect(a.model.value).toBe(false);

    const b = mount({ id: "v-s" }, { default: () => "x", footer: (p: any) => h("button", { id: "done", onClick: p.close }, "Done") }, true);
    await flush();
    document.getElementById("done")!.click();
    await flush();
    expect(b.model.value).toBe(false);
  });
  it("confirm has no close button and role alertdialog; default is dialog", async () => {
    const c = mount(delProps, delSlots, true);
    await flush();
    expect(c.el().querySelector(".sg-modal__close")).toBeNull();
    expect(c.el().querySelector(".sg-modal__panel")!.getAttribute("role")).toBe("alertdialog");
    const d = mount(editProps, editSlots, true);
    await flush();
    const panel = d.el().querySelector(".sg-modal__panel")!;
    expect(panel.getAttribute("role")).toBe("dialog");
    expect(panel.getAttribute("aria-modal")).toBe("true");
  });
  it("aria-labelledby and aria-describedby resolve, also for header slot markup", async () => {
    const a = mount(editProps, editSlots, true);
    await flush();
    const panel = a.el().querySelector(".sg-modal__panel")!;
    expect(document.getElementById(panel.getAttribute("aria-labelledby")!)!.textContent).toBe("Edit profile");
    expect(document.getElementById(panel.getAttribute("aria-describedby")!)!.textContent).toBe("Changes are visible to your team.");

    const b = mount(
      { id: "v-h" },
      {
        header: () => [h("h2", { class: "sg-modal__title" }, "Custom"), h("p", { class: "sg-modal__desc" }, "Why")],
        default: () => "body",
      },
      true,
    );
    await flush();
    const bp = b.el().querySelector(".sg-modal__panel")!;
    expect(document.getElementById(bp.getAttribute("aria-labelledby")!)!.textContent).toBe("Custom");
    expect(document.getElementById(bp.getAttribute("aria-describedby")!)!.textContent).toBe("Why");
  });
  it("focus moves to the first field, confirm focuses the safe action", async () => {
    mount(editProps, editSlots, true);
    await flush();
    expect(document.activeElement!.id).toBe("m1");
    document.body.innerHTML = "";
    const c = mount(delProps, delSlots, true);
    await flush();
    expect(document.activeElement!.textContent).toBe("Keep project");
    c.model.value = false;
  });
  it("closing returns focus to the opener", async () => {
    const opener = document.createElement("button");
    document.body.appendChild(opener);
    opener.focus();
    const m = mount(editProps, editSlots);
    m.model.value = true;
    await flush();
    expect(document.activeElement).not.toBe(opener);
    m.model.value = false;
    await flush();
    expect(document.activeElement).toBe(opener);
  });
  it("Tab and Shift+Tab cycle inside the dialog", async () => {
    mount(editProps, editSlots, true);
    await flush();
    const btns = Array.from(document.querySelectorAll<HTMLElement>(".sg-modal__footer button"));
    btns[btns.length - 1].focus();
    const tab = new KeyboardEvent("keydown", { key: "Tab", bubbles: true, cancelable: true });
    document.dispatchEvent(tab);
    expect(tab.defaultPrevented).toBe(true);
    expect(document.activeElement).toBe(document.querySelector(".sg-modal__close"));
    const back = new KeyboardEvent("keydown", { key: "Tab", shiftKey: true, bubbles: true, cancelable: true });
    document.dispatchEvent(back);
    expect(document.activeElement).toBe(btns[btns.length - 1]);
  });
  it("locks scroll and makes the page behind inert, then restores both", async () => {
    const page = document.createElement("main");
    document.body.appendChild(page);
    const m = mount(editProps, editSlots);
    m.model.value = true;
    await flush();
    expect(document.body.style.overflow).toBe("hidden");
    expect(page.hasAttribute("inert")).toBe(true);
    m.model.value = false;
    await flush();
    expect(document.body.style.overflow).toBe("");
    expect(page.hasAttribute("inert")).toBe(false);
  });
  it("with two modals Escape closes only the top one and scroll stays locked", async () => {
    const a = mount({ ...editProps, id: "v-a" }, editSlots, true);
    await flush();
    const b = mount({ ...editProps, id: "v-b" }, editSlots, true);
    await flush();
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    await flush();
    expect(b.model.value).toBe(false);
    expect(a.model.value).toBe(true);
    expect(document.body.style.overflow).toBe("hidden");
    expect(a.el().hasAttribute("inert")).toBe(false);
  });
  it("unmounting while open releases scroll lock and inert", async () => {
    const page = document.createElement("main");
    document.body.appendChild(page);
    mount(editProps, editSlots, true);
    await flush();
    apps.splice(0).forEach((u) => u());
    expect(document.body.style.overflow).toBe("");
    expect(page.hasAttribute("inert")).toBe(false);
  });
});
