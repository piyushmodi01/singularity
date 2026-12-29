import { describe, it, expect } from "vitest";
import { h } from "vue";
import { mountVue, parity } from "./helpers";
import { SgFooter, SgLogo } from "../src/footer";

const LOGO = `<svg viewBox="0 0 64 64" fill="currentColor" aria-hidden="true"><path d="M 0.8 33.3 C 4.3 34 7.5 35 10.2 35 C 18.2 35 27.84 34.8 30.4 34.4 C 25.9 33.2 15.38 32.1 15.88 28.5 A 16.5 16.5 0 0 1 47.12 25.4 L 54.03 25.4 A 23 23 0 0 0 9 31.6 C 8.95 32.9 5.5 33.3 0.8 33.3ZM 63.2 30.7 C 59.7 30 56.5 29 53.8 29 C 45.8 29 36.16 29.2 33.6 29.6 C 38.1 30.8 48.62 31.9 48.12 35.5 A 16.5 16.5 0 0 1 16.88 38.6 L 9.97 38.6 A 23 23 0 0 0 55 32.4 C 55.05 31.1 58.5 30.7 63.2 30.7Z"/></svg>`;
const DESC = "A small design system. Tokens, components and the decisions behind them.";
const LEGAL = "A personal project by Piyush Modi. Not affiliated with any company or product of the same name.";

const groups = [
  { heading: "System", links: [{ label: "Tokens", href: "#a" }, { label: "Components", href: "#b" }, { label: "Patterns", href: "#c" }] },
  { heading: "Build", links: [{ label: "Getting started", href: "#d" }, { label: "Agent skills", href: "#e" }, { label: "Checks", href: "#f" }] },
  { heading: "Project", links: [{ label: "Changelog", href: "#h" }] },
];

const full = `<footer class="sg-footer"><div class="sg-footer__grid"><div class="sg-footer__brand"><a class="sg-footer__logo" href="#">${LOGO}<span>Singularity</span></a><p>${DESC}</p></div><div><h3 class="sg-footer__heading">System</h3><ul class="sg-footer__list"><li><a class="sg-footer__link" href="#a">Tokens</a></li><li><a class="sg-footer__link" href="#b">Components</a></li><li><a class="sg-footer__link" href="#c">Patterns</a></li></ul></div><div><h3 class="sg-footer__heading">Build</h3><ul class="sg-footer__list"><li><a class="sg-footer__link" href="#d">Getting started</a></li><li><a class="sg-footer__link" href="#e">Agent skills</a></li><li><a class="sg-footer__link" href="#f">Checks</a></li></ul></div><div><h3 class="sg-footer__heading">Project</h3><ul class="sg-footer__list"><li><a class="sg-footer__link" href="#h">Changelog</a></li></ul></div></div><div class="sg-footer__legal"><span>${LEGAL}</span><span>v0.1</span></div></footer>`;

describe("SgFooter parity with the catalogue markup", () => {
  it("groups prop", () => {
    const { expected, actual } = parity(
      full,
      mountVue(SgFooter, { href: "#", groups, legal: LEGAL, version: "v0.1" }, { description: () => DESC }),
    );
    expect(actual).toBe(expected);
  });

  it("groups slot", () => {
    const { expected, actual } = parity(
      full,
      mountVue(SgFooter, { href: "#" }, {
        description: () => DESC,
        groups: () =>
          groups.map((g) =>
            h("div", [
              h("h3", { class: "sg-footer__heading" }, g.heading),
              h("ul", { class: "sg-footer__list" }, g.links.map((l) => h("li", [h("a", { class: "sg-footer__link", href: l.href }, l.label)]))),
            ]),
          ),
        legal: () => [h("span", LEGAL), h("span", "v0.1")],
      }),
    );
    expect(actual).toBe(expected);
  });

  // The slim markup is not in spec.json; this follows the CSS (flex column of logo then legal row).
  it("slim variant", () => {
    const { expected, actual } = parity(
      `<footer class="sg-footer sg-footer--slim"><a class="sg-footer__logo" href="#">${LOGO}<span>Singularity</span></a><div class="sg-footer__legal"><span>${LEGAL}</span><span>v0.1</span></div></footer>`,
      mountVue(SgFooter, { slim: true, href: "#", legal: LEGAL, version: "v0.1" }),
    );
    expect(actual).toBe(expected);
  });

  it("no legal row when there is nothing to say", () => {
    expect(mountVue(SgFooter, { groups }).querySelector(".sg-footer__legal")).toBeNull();
  });

  it("renders a contentinfo footer element with real headings", () => {
    const host = mountVue(SgFooter, { groups });
    expect(host.firstElementChild!.tagName).toBe("FOOTER");
    expect(host.querySelectorAll("h3.sg-footer__heading").length).toBe(3);
  });
});

describe("SgLogo", () => {
  it("matches the catalogue svg and is hidden from assistive tech", () => {
    const { expected, actual } = parity(LOGO, mountVue(SgLogo));
    expect(actual).toBe(expected);
  });
});
