"""Fills the generated blocks of README.md (<!-- gen:name --> ... <!-- /gen -->) from design/_src/docs_copy.py,
so the prompt, the glossary and the list of what is not built yet have one source."""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from docs_copy import PROMPT, GLOSSARY, NOT_YET, NOT_YET_NOTE, ONE_COMMAND
P = pathlib.Path(__file__).resolve().parents[2] / "README.md"
BLOCKS = {
    "glossary": "\n".join("- **%s**: %s" % g for g in GLOSSARY),
    "prompt": "> " + PROMPT,
    "command": "```sh\n" + ONE_COMMAND + "\n```",
    "gaps": "%s. %s" % (NOT_YET, NOT_YET_NOTE),
}
t = P.read_text()
for k, v in BLOCKS.items():
    t, n = re.subn(r"(<!-- gen:%s -->\n).*?(<!-- /gen -->)" % k, lambda m: m.group(1) + v + "\n" + m.group(2), t, flags=re.S)
    assert n == 1, "README.md block missing: " + k
P.write_text(t)
print("ok   README.md blocks written from docs_copy.py")
