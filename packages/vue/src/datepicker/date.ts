const pad = (n: number) => (n < 10 ? "0" + n : "" + n);

export function iso(d: Date): string {
  return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate());
}

function make(y: number, m: number, d: number): Date | null {
  const x = new Date(y, m, d);
  return x.getFullYear() === y && x.getMonth() === m && x.getDate() === d ? x : null;
}

export function fromIso(s: string | null | undefined): Date | null {
  const m = /^(\d{4})-(\d{1,2})-(\d{1,2})$/.exec((s || "").trim());
  return m ? make(+m[1], +m[2] - 1, +m[3]) : null;
}

export function addDays(d: Date, n: number): Date {
  return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n);
}

export function addMonths(d: Date, n: number): Date {
  const t = new Date(d.getFullYear(), d.getMonth() + n, 1);
  const last = new Date(t.getFullYear(), t.getMonth() + 1, 0).getDate();
  return new Date(t.getFullYear(), t.getMonth(), Math.min(d.getDate(), last));
}

export function today(): Date {
  const n = new Date();
  return new Date(n.getFullYear(), n.getMonth(), n.getDate());
}

/** Accepts yyyy-mm-dd, m/d/yyyy (also . and - separators, month first) and "Nov 3, 2026" style text with a four digit year. */
export function parse(input: string): Date | null {
  const s = (input || "").trim();
  if (!s) return null;
  const d = fromIso(s);
  if (d) return d;
  const m = /^(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})$/.exec(s);
  if (m) return make(+m[3], +m[1] - 1, +m[2]);
  if (/[a-z]/i.test(s) && /\d{4}/.test(s)) {
    const t = Date.parse(s);
    if (!isNaN(t)) {
      const x = new Date(t);
      return new Date(x.getFullYear(), x.getMonth(), x.getDate());
    }
  }
  return null;
}
