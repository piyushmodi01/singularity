import { onBeforeUnmount, onMounted, watch, type Ref, type WatchSource } from "vue";

export interface PillGroupOptions {
  /** CSS selector of the items inside the group, e.g. ".sg-segmented__item". */
  itemSelector: string;
  /** The attribute that marks the selected item: aria-checked or aria-selected. */
  selectedAttr: "aria-checked" | "aria-selected";
  /** Called for a click or an arrow/Home/End move. The component updates its own state. */
  onSelect: (item: HTMLElement, index: number) => void;
  /** Re-measure the thumb after this source changes (runs after the DOM updates). */
  source?: WatchSource;
}

const isEnabled = (el: HTMLElement) =>
  !(el as HTMLButtonElement).disabled && el.getAttribute("aria-disabled") !== "true";

/**
 * Sliding-thumb behaviour shared by the segmented control and tabs: positions the thumb
 * through --sg-x / --sg-w and data-sg-ready on the group, and handles click, arrow keys
 * (wrapping), Home and End. Tabindex and the selected attribute are rendered by the component.
 */
export function usePillGroup(group: Ref<HTMLElement | null>, opts: PillGroupOptions) {
  const all = () => Array.from(group.value?.querySelectorAll<HTMLElement>(opts.itemSelector) ?? []);
  const enabled = () => all().filter(isEnabled);

  function sync() {
    const g = group.value;
    if (!g) return;
    const item = g.querySelector<HTMLElement>(`${opts.itemSelector}[${opts.selectedAttr}="true"]`);
    if (item) {
      g.style.setProperty("--sg-x", item.offsetLeft + "px");
      g.style.setProperty("--sg-w", item.offsetWidth + "px");
    }
    g.setAttribute("data-sg-ready", "");
  }

  function choose(item: HTMLElement, focus: boolean) {
    if (focus) item.focus();
    opts.onSelect(item, all().indexOf(item));
  }

  function onClick(e: MouseEvent) {
    const g = group.value;
    const target = e.target as Element | null;
    const item = target?.closest<HTMLElement>(opts.itemSelector);
    if (item && g?.contains(item) && isEnabled(item)) choose(item, false);
  }

  function onKeydown(e: KeyboardEvent) {
    const g = group.value;
    if (!g) return;
    const list = enabled();
    const cur = list.indexOf(document.activeElement as HTMLElement);
    const n = list.length;
    if (cur < 0) return;
    const horizontal = g.getAttribute("aria-orientation") !== "vertical";
    let next: HTMLElement | null = null;
    if (e.key === (horizontal ? "ArrowRight" : "ArrowDown")) next = list[(cur + 1) % n];
    else if (e.key === (horizontal ? "ArrowLeft" : "ArrowUp")) next = list[(cur - 1 + n) % n];
    else if (e.key === "Home") next = list[0];
    else if (e.key === "End") next = list[n - 1];
    if (next) {
      e.preventDefault();
      choose(next, true);
    }
  }

  let observer: ResizeObserver | undefined;
  let alive = false;

  onMounted(() => {
    const g = group.value;
    if (!g) return;
    alive = true;
    g.addEventListener("click", onClick);
    g.addEventListener("keydown", onKeydown);
    window.addEventListener("resize", sync);
    if (typeof ResizeObserver !== "undefined") {
      observer = new ResizeObserver(sync);
      observer.observe(g);
    }
    document.fonts?.ready?.then(() => alive && sync());
    sync();
  });

  onBeforeUnmount(() => {
    alive = false;
    const g = group.value;
    g?.removeEventListener("click", onClick);
    g?.removeEventListener("keydown", onKeydown);
    window.removeEventListener("resize", sync);
    observer?.disconnect();
  });

  if (opts.source) watch(opts.source, sync, { flush: "post" });

  return { sync };
}
