import type { Directive, DirectiveBinding } from "vue";

export type SgTooltipValue = string | { text: string; delay?: number } | null | undefined;

interface Entry {
  text: string;
  delay: number;
  previousDescribedBy: string | null;
  off: () => void;
}

const GAP = 8;
const entries = new WeakMap<HTMLElement, Entry>();
let tip: HTMLElement | null = null;
let timer: ReturnType<typeof setTimeout> | undefined;
let current: HTMLElement | null = null;
let installed = 0;

const finePointer = () => window.matchMedia?.("(hover: hover) and (pointer: fine)").matches ?? false;
const focusVisible = (el: Element) => {
  try {
    return el.matches(":focus-visible");
  } catch {
    return true;
  }
};

function parse(value: SgTooltipValue): { text: string; delay: number } {
  if (!value) return { text: "", delay: 300 };
  if (typeof value === "string") return { text: value, delay: 300 };
  return { text: value.text, delay: value.delay ?? 300 };
}

function make(): HTMLElement {
  if (tip && tip.isConnected) return tip;
  tip = document.createElement("div");
  tip.className = "sg-tooltip";
  tip.setAttribute("role", "tooltip");
  tip.id = "sg-tooltip-live";
  document.body.appendChild(tip);
  return tip;
}

function place(el: HTMLElement, t: HTMLElement) {
  const r = el.getBoundingClientRect();
  const tr = t.getBoundingClientRect();
  const below = r.top - tr.height - GAP < GAP;
  const top = below ? r.bottom + GAP : r.top - tr.height - GAP;
  const left = Math.max(GAP, Math.min(window.innerWidth - tr.width - GAP, r.left + r.width / 2 - tr.width / 2));
  t.style.top = top + "px";
  t.style.left = left + "px";
  t.setAttribute("data-placement", below ? "bottom" : "top");
}

function show(el: HTMLElement) {
  const entry = entries.get(el);
  if (!entry || !entry.text) return;
  if (current && current !== el) hide();
  const t = make();
  current = el;
  t.textContent = entry.text;
  t.style.top = "0px";
  t.style.left = "0px";
  place(el, t);
  entry.previousDescribedBy = el.getAttribute("aria-describedby");
  el.setAttribute("aria-describedby", [entry.previousDescribedBy, t.id].filter(Boolean).join(" "));
  requestAnimationFrame(() => {
    if (current === el) t.setAttribute("data-open", "true");
  });
}

function hide() {
  clearTimeout(timer);
  const el = current;
  current = null;
  if (el) {
    const entry = entries.get(el);
    if (entry?.previousDescribedBy) el.setAttribute("aria-describedby", entry.previousDescribedBy);
    else el.removeAttribute("aria-describedby");
  }
  tip?.removeAttribute("data-open");
}

const onEscape = (e: KeyboardEvent) => {
  if (e.key === "Escape") hide();
};

function install() {
  if (installed++ === 0) {
    document.addEventListener("keydown", onEscape);
    window.addEventListener("scroll", hide, true);
  }
}
function uninstall() {
  if (--installed === 0) {
    document.removeEventListener("keydown", onEscape);
    window.removeEventListener("scroll", hide, true);
    hide();
    tip?.remove();
    tip = null;
  }
}

function apply(el: HTMLElement, binding: DirectiveBinding<SgTooltipValue>) {
  const { text, delay } = parse(binding.value);
  let entry = entries.get(el);
  if (!entry) {
    const over = () => {
      if (!finePointer() || el === current) return;
      clearTimeout(timer);
      timer = setTimeout(() => show(el), entries.get(el)?.delay ?? 300);
    };
    const out = (e: MouseEvent) => {
      if (!el.contains(e.relatedTarget as Node | null)) hide();
    };
    const focusIn = (e: FocusEvent) => {
      if (focusVisible(e.target as Element)) show(el);
    };
    const focusOut = () => hide();
    el.addEventListener("mouseover", over);
    el.addEventListener("mouseout", out);
    el.addEventListener("focusin", focusIn);
    el.addEventListener("focusout", focusOut);
    install();
    entry = {
      text,
      delay,
      previousDescribedBy: null,
      off() {
        el.removeEventListener("mouseover", over);
        el.removeEventListener("mouseout", out);
        el.removeEventListener("focusin", focusIn);
        el.removeEventListener("focusout", focusOut);
      },
    };
    entries.set(el, entry);
  }
  entry.text = text;
  entry.delay = delay;
  if (text) el.setAttribute("data-sg-tooltip", text);
  else el.removeAttribute("data-sg-tooltip");
  if (delay !== 300) el.setAttribute("data-sg-delay", String(delay));
  else el.removeAttribute("data-sg-delay");
  if (current === el && tip && text) tip.textContent = text;
}

/**
 * Tooltip for one control: `v-sg-tooltip="'Add a component'"` or `{ text, delay }`.
 * Keeps the vanilla data-sg-tooltip / data-sg-delay attributes, shares one floating element,
 * opens on keyboard focus-visible and on hover with a fine pointer, closes on Escape, blur, mouse out and scroll.
 */
export const vSgTooltip: Directive<HTMLElement, SgTooltipValue> = {
  mounted: apply,
  updated: apply,
  beforeUnmount(el) {
    if (current === el) hide();
    const entry = entries.get(el);
    if (!entry) return;
    entry.off();
    entries.delete(el);
    uninstall();
  },
  getSSRProps(binding) {
    const { text, delay } = parse(binding.value);
    const props: Record<string, string> = {};
    if (text) props["data-sg-tooltip"] = text;
    if (delay !== 300) props["data-sg-delay"] = String(delay);
    return props;
  },
};
