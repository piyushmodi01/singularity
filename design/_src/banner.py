"""One place for the licence banner that heads every shipped css and js file.
The version comes from the VERSION file at the project root (components/sync_version.py copies it into the package files)."""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
URL = "piyushmodi.com/singularity"

def version():
    return (ROOT / "VERSION").read_text().strip()

def banner(filename):
    return ("/*!\n"
            f" * Singularity design system v{version()} ({filename})\n"
            " * MIT License. Copyright (c) 2026 Piyush Modi\n"
            f" * {URL}\n"
            " */\n")
