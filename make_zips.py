#!/usr/bin/env python3
"""Put the shared files into the skills and rebuild downloads/*.zip, the files people upload to Claude on the web.

Every skill must work alone, so a program that needs a file of shared/ gets a copy of it. Change shared/, never the copies.
Run it after changing a skill or a shared file.
"""
import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EDITIONS = {"world": "country-by-country", "checks": "second-look", "deploy": "calm-deploys", "shop": "shop-counter", "home": "home-ledger", "desk": "desk-lamp", "pages": "tidy-pages"}


def copies():
    """{file in a skill: file in shared/ that it must equal}"""
    shared = {p.stem: p for p in (ROOT / "shared").glob("*.py")}
    needs = lambda p: {n for n in re.findall(r"^\s*(?:from|import) (\w+)", p.read_text(encoding="utf-8"), re.M) if n in shared}
    out = {}
    for program in ROOT.glob("plugins/*/skills/*/scripts/*.py"):
        if program.stem not in shared:
            todo = needs(program)
            while todo:
                name = todo.pop()
                if program.with_name(f"{name}.py") not in out:
                    out[program.with_name(f"{name}.py")] = shared[name]
                    todo |= needs(shared[name])
    return out


def contents(folder):
    """{name inside the ZIP: file}. The folder of the skill or plugin must be the top level."""
    found = {f"{folder.name}/{p.relative_to(folder).as_posix()}": p for p in sorted(folder.rglob("*"))
             if p.is_file() and "__pycache__" not in p.parts}
    return {**found, f"{folder.name}/LICENSE": ROOT / "LICENSE"}


def packages():
    """{name of the ZIP: {name inside: file}}: every skill, and the seven text editions that are not only for Arabic, each as one plugin."""
    out = {p.name: contents(p) for p in sorted(ROOT.glob("plugins/*/skills/*")) if p.is_dir()}
    for folder, name in EDITIONS.items():
        out[name] = {k.replace(f"{folder}/", f"{name}/", 1): v for k, v in contents(ROOT / "directory" / folder).items()}
    return out


if __name__ == "__main__":
    wanted = copies()
    for stale in (p for p in ROOT.glob("plugins/*/skills/*/scripts/*.py") if (ROOT / "shared" / p.name).exists() and p not in wanted):
        stale.unlink()
    for copy, original in wanted.items():
        shutil.copyfile(original, copy)
    (ROOT / "downloads").mkdir(exist_ok=True)
    for package, files in packages().items():
        with zipfile.ZipFile(ROOT / "downloads" / f"{package}.zip", "w") as z:
            for name, path in files.items():
                info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
                info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
                z.writestr(info, path.read_bytes())
