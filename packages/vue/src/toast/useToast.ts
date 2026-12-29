import { reactive } from "vue";

export type ToastKind = "info" | "success" | "warning" | "danger";

export interface ToastAction {
  label: string;
  onClick?: () => void;
}

export interface ToastOptions {
  /** Defaults to `info`. `danger` uses role=alert and stays until dismissed. */
  kind?: ToastKind;
  title: string;
  message?: string;
  /** Extends the default time to 8 s. Clicking it runs `onClick` and dismisses. */
  action?: ToastAction;
  /** Milliseconds; 0 keeps the toast. Default 5000, 8000 with an action, 0 for `danger`. */
  duration?: number;
}

export interface ToastRecord {
  id: number;
  kind: ToastKind;
  title: string;
  message?: string;
  action?: ToastAction;
  leaving: boolean;
}

interface Clock {
  timer?: ReturnType<typeof setTimeout>;
  left: number;
  startedAt: number;
  hover: boolean;
  focus: boolean;
}

const MAX = 3;
const LEAVE_MS = 400;
const MIN_LEFT_MS = 1500;

export const toastRecords = reactive<ToastRecord[]>([]);
const clocks = new Map<number, Clock>();
const leaving = new Map<number, ReturnType<typeof setTimeout>>();
let seq = 0;

function stop(c: Clock) {
  if (c.timer === undefined) return;
  clearTimeout(c.timer);
  c.timer = undefined;
  c.left = Math.max(MIN_LEFT_MS, c.left - (Date.now() - c.startedAt));
}

function start(id: number) {
  const c = clocks.get(id);
  if (!c || !c.left || c.timer !== undefined || c.hover || c.focus) return;
  c.startedAt = Date.now();
  c.timer = setTimeout(() => dismiss(id), c.left);
}

/** Pauses the timer while the pointer or focus is inside the toast; resumes when both have left. */
export function holdToast(id: number, source: "hover" | "focus", on: boolean) {
  const c = clocks.get(id);
  if (!c) return;
  c[source] = on;
  if (c.hover || c.focus) stop(c);
  else start(id);
}

export function removeToast(id: number) {
  const t = leaving.get(id);
  if (t !== undefined) clearTimeout(t);
  leaving.delete(id);
  clocks.delete(id);
  const i = toastRecords.findIndex((r) => r.id === id);
  if (i >= 0) toastRecords.splice(i, 1);
}

function dismiss(id: number) {
  const r = toastRecords.find((x) => x.id === id);
  if (!r || r.leaving) return;
  r.leaving = true;
  const c = clocks.get(id);
  if (c?.timer !== undefined) clearTimeout(c.timer);
  clocks.delete(id);
  leaving.set(id, setTimeout(() => removeToast(id), LEAVE_MS));
}

function show(o: ToastOptions) {
  const kind = o.kind ?? "info";
  const id = ++seq;
  toastRecords.push({ id, kind, title: o.title, message: o.message, action: o.action, leaving: false });
  clocks.set(id, {
    left: o.duration ?? (kind === "danger" ? 0 : o.action ? 8000 : 5000),
    startedAt: 0,
    hover: false,
    focus: false,
  });
  const live = toastRecords.filter((r) => !r.leaving);
  if (live.length > MAX) dismiss(live[0].id);
  start(id);
  return { id, dismiss: () => dismiss(id) };
}

function clear() {
  clocks.forEach((c) => c.timer !== undefined && clearTimeout(c.timer));
  leaving.forEach((t) => clearTimeout(t));
  clocks.clear();
  leaving.clear();
  toastRecords.splice(0);
}

/** Toasts are shared state: call `show` from anywhere, render them once with `<SgToaster />`. */
export function useToast() {
  return { show, dismiss, clear };
}
