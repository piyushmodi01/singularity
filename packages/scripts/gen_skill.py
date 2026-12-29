"""Builds the skill that ships in @singularity-ds/cli: packages/cli/skill/.
Reads component specs (components/*/spec.json) and the Vue sources (packages/vue/src) so the Vue catalogue
cannot drift from the code. Run after `python3 components/build.py` and `python3 components/build_skill_refs.py`.
"""
import json, re, pathlib, shutil

root = pathlib.Path(__file__).resolve().parent.parent.parent
vue_src = root / "packages/vue/src"
skill_src = root / "skills/singularity"
out = root / "packages/cli/skill"
if out.exists():
    shutil.rmtree(out)
(out / "reference").mkdir(parents=True)

raw = (root / "design/dist/components.js").read_text()
specs = json.loads(raw[raw.index("=") + 1 : raw.rindex(";")])


def balanced(text, start):
    """Return the text from `start` (an opening bracket) to its matching close."""
    pairs = {"{": "}", "(": ")", "[": "]", "<": ">"}
    open_c = text[start]
    close_c = pairs[open_c]
    depth = 0
    for i in range(start, len(text)):
        if text[i] == open_c:
            depth += 1
        elif text[i] == close_c and text[i - 1] != "=":
            depth -= 1
            if depth == 0:
                return text[start : i + 1]
    return ""


def block_after(text, marker):
    i = text.find(marker)
    if i < 0:
        return ""
    return balanced(text, i + len(marker) - 1)


def sfc_info(path):
    t = path.read_text()
    script = re.search(r"<script setup[^>]*>(.*?)</script>", t, re.S)
    script = script.group(1) if script else ""
    props = block_after(script, "defineProps<{")
    models = re.findall(r"defineModel<([^>]+)>\(\s*(?:\"([^\"]+)\")?", script)
    emits = block_after(script, "defineEmits<{")
    tpl = t[t.find("<template>") :]
    slots = sorted(set(re.findall(r'<slot(?:\s+name="([^"]+)")?', tpl)), key=lambda s: (s != "", s))
    return props, models, emits, slots


def dedent(block):
    lines = block.splitlines()
    return "\n".join(l[2:] if l.startswith("  ") else l for l in lines)


# map spec key -> component files
cat = [
    "# Singularity Vue catalogue",
    "",
    "Generated from the Vue sources and each spec.json. Do not edit by hand. Import from `@singularity-ds/vue`. If a component, prop or slot is not listed here, it does not exist.",
    "",
    "Setup, once, in the app entry: `import \"@singularity-ds/vue/styles.css\"`, and set `data-theme=\"accretion\"` and `data-mode=\"dark\"` (or `light`) on `<html>`.",
    "Nothing imports the vanilla singularity.js. Behaviour (keyboard, focus, aria) lives in the components.",
    "",
]
for key, s in specs.items():
    folder = vue_src / key
    files = sorted(folder.glob("*.vue")) if folder.exists() else []
    cat += [f"## {s['title']} ({s['level']})", s["summary"], ""]
    names = []
    for f in files:
        name = "Sg" + f.stem[2:] if f.stem.startswith("Sg") else f.stem
        names.append(name)
    extra = {"tooltip": ["vSgTooltip"], "toast": ["useToast"]}.get(key, [])
    cat += ["Import: `import { " + ", ".join(names + extra) + " } from \"@singularity-ds/vue\"`", ""]
    for f in files:
        props, models, emits, slots = sfc_info(f)
        cat += [f"### {f.stem}"]
        if props:
            cat += ["Props:", "```ts", "{" + dedent(props)[1:] if props.startswith("{") else dedent(props), "```"]
        for typ, nm in models:
            cat += [f"v-model{':' + nm if nm else ''}: `{typ.strip()}`"]
        if emits:
            cat += ["Events:", "```ts", dedent(emits), "```"]
        if slots:
            cat += ["Slots: " + ", ".join(f"`{x or 'default'}`" for x in slots)]
        cat += [""]
    cat += [
        "Do: " + " | ".join(s.get("do", [])),
        "Do not: " + " | ".join(s.get("dont", [])),
        "Keyboard (built in, do not re-implement): " + " | ".join(f"{a}: {b}" for a, b in s.get("keyboard", [])),
        "",
    ]
(out / "reference/catalog-vue.md").write_text("\n".join(cat))

for f in ["catalog.md", "tokens.md", "standards.md"]:
    shutil.copy(skill_src / "reference" / f, out / "reference" / f)
shutil.copy(skill_src / "reference/page-skeleton.html", out / "reference/page-skeleton.html")
shutil.copy(root / "packages/scripts/skill-template/SKILL.md", out / "SKILL.md")
print("skill reference:", len(specs), "components")
