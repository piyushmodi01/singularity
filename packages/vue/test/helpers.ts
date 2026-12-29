import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { createApp, h, type Component } from "vue";

const here = dirname(fileURLToPath(import.meta.url));
const vanillaSrc = readFileSync(join(here, "../../css/singularity.js"), "utf8");

let loaded = false;
function loadVanilla() {
  if (loaded) return;
  (0, eval)(vanillaSrc);
  loaded = true;
}

export function vanilla(html: string): HTMLElement {
  loadVanilla();
  const host = document.createElement("div");
  host.innerHTML = html;
  document.body.appendChild(host);
  (window as any).Singularity.initAll(host);
  return host;
}

export function mountVue(component: Component, props: Record<string, unknown> = {}, slots: Record<string, () => unknown> = {}) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp({ render: () => h(component, props, slots as any) });
  app.mount(host);
  return host;
}

// Normalise a DOM subtree to a comparable string. Differences that are not part of
// the contract (generated ids, whitespace, runtime measurements, init flags) are removed.
export function normalise(root: Element): string {
  const clone = root.cloneNode(true) as Element;
  const idMap = new Map<string, string>();
  const rename = (id: string) => {
    if (!idMap.has(id)) idMap.set(id, "id" + idMap.size);
    return idMap.get(id)!;
  };
  clone.querySelectorAll("[id]").forEach((el) => el.setAttribute("id", rename(el.id)));
  for (const attr of ["for", "aria-controls", "aria-labelledby", "aria-describedby", "aria-activedescendant", "data-sg-open"]) {
    clone.querySelectorAll(`[${attr}]`).forEach((el) => {
      const v = el.getAttribute(attr)!;
      el.setAttribute(attr, v.split(" ").map((x) => idMap.get(x) ?? x).join(" "));
    });
  }
  clone.querySelectorAll("*").forEach((el) => {
    el.removeAttribute("data-sg-ready");
    el.removeAttribute("data-v-app");
    // Allowed difference: Vue buttons always carry type="button" so they never submit a form by accident.
    if (el.tagName === "BUTTON" && el.getAttribute("type") === "button") el.removeAttribute("type");
    const style = el.getAttribute("style");
    if (style) {
      const kept = style.split(";").map((s) => s.trim()).filter((s) => s && !/^--sg-/.test(s));
      if (kept.length) el.setAttribute("style", kept.join("; "));
      else el.removeAttribute("style");
    }
  });
  const attrs = (el: Element) =>
    Array.from(el.attributes)
      .map((a) => `${a.name}="${a.value}"`)
      .sort()
      .join(" ");
  const walk = (n: Node): string => {
    if (n.nodeType === 3) {
      const t = (n.textContent ?? "").replace(/\s+/g, " ");
      return t.trim() ? t.trim() : "";
    }
    if (n.nodeType === 8) return "";
    const el = n as Element;
    const kids = Array.from(el.childNodes).map(walk).filter(Boolean).join("");
    return `<${el.tagName.toLowerCase()} ${attrs(el)}>${kids}</${el.tagName.toLowerCase()}>`;
  };
  return Array.from(clone.childNodes).map(walk).join("");
}

export function parity(vanillaHtml: string, vueRoot: HTMLElement) {
  return { expected: normalise(vanilla(vanillaHtml)), actual: normalise(vueRoot) };
}
