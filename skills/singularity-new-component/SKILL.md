---
name: singularity-new-component
description: Plan a new Singularity component with its designer before anything is built. Use when a designer says they want a component the system does not have yet (tabs, tags, pills, a stepper, a table...). Runs a short interview that covers every angle of the component, then drafts the spec and a build plan.
---

# Singularity: plan a new component

A component that is built before it is thought through gets a state or a keyboard rule wrong, and every product that uses it inherits the mistake. This skill makes the designer decide each angle first, with you supplying the questions and the best-practice reference. You do not build until the brief is confirmed.

Read first: `../singularity/reference/catalog.md` (what exists), `../singularity/reference/tokens.md` (the only values allowed), `../singularity/reference/standards.md`.

## How to run it

- Ask **one topic at a time**. For each, give 2 or 3 options and a recommendation with the reason in one line. The designer answers in a word or two.
- Start with: **"What component do you want?"** Wait for the answer.
- Never invent a token, a state or a rule. If the system lacks a token, say so and flag it as new.
- Keep a running brief. Show it after every two or three topics so the designer can correct it.

## The interview

0. **Does it already exist?** Check the catalogue. If a component covers it, or two compose into it, say so and stop. Name the closest neighbour either way (tabs vs segmented control, tag vs chip).
1. **Job.** What task does it do, where does it appear, and when must it not be used? One sentence for each.
2. **Anatomy.** The named parts (root, label, icon, indicator, close button...). Each part will become a class.
3. **Variants and sizes.** As few as possible. For each, the reason it must exist. Anything else is a gap to report, not a variant to add.
4. **States.** The six every component has (default, hover, pressed, focus, disabled, loading) plus the ones this component adds (selected, expanded, invalid, read-only). For each: what changes, using which token.
5. **Interaction and motion.** Pointer, touch (44 point target), and the keyboard pattern. Check the pattern against the WAI-ARIA Authoring Practices Guide and name it. Which motion tokens apply, and what happens under reduced motion.
6. **Accessibility.** Role, accessible name, focus order, and every text and border pair to be contrast-checked, with the bar for each (4.5 to 1 for text, 3 to 1 for control borders).
7. **Content.** Longest and shortest label, truncation, empty, many items, right-to-left.
8. **Responsive.** Where it sits on the 4, 8 and 12 column grid, and what it does at phone width.
9. **Tokens.** The existing tokens it will use. Any value with no token is raised with the designer, not hard-coded.
10. **Edge cases.** What breaks it: nesting, very long text, disabled inside a group, dark and light, all three themes.

## Before any code

Show the confirmed brief as:
- a draft `spec.json` in the same shape as the existing components (`component`, `class`, `variants`, `sizes`, `states`, `tokens`, `title`, `level`, `summary`, `selectors`, plus `guidance` and a `viewer` block so the docs page can render it with controls);
- the files to create (`components/<name>/<name>.css`, `.js` if it needs behaviour, `spec.json`);
- the checks it must pass: `python3 components/check_components.py components/<name>` and the contrast rows it adds to `tokens/check.py`;
- open questions, if any.

Ask the designer to confirm. Only then build, run the checks, and add the decision to the project's decision log with the date and who decided.

## Rules

- No component is added without the designer's confirmation of the brief.
- One interview per component. If the designer wants two, finish the first.
- If the designer skips a topic, say which angle is now uncovered and record it as an open question in the spec. Do not fill it with a guess.
