#!/usr/bin/env python3
"""Rebuild downloads/*.zip, the files people upload to Claude on the web. Run it after changing a skill."""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def contents(skill):
    """{name inside the ZIP: file}. The skill folder must be the top level."""
    found = {f"{skill.name}/{p.relative_to(skill).as_posix()}": p for p in sorted(skill.rglob("*"))
             if p.is_file() and "__pycache__" not in p.parts}
    return {**found, f"{skill.name}/LICENSE": ROOT / "LICENSE"}


if __name__ == "__main__":
    (ROOT / "downloads").mkdir(exist_ok=True)
    for skill in sorted(p for p in ROOT.glob("plugins/*/skills/*") if p.is_dir()):
        with zipfile.ZipFile(ROOT / "downloads" / f"{skill.name}.zip", "w") as z:
            for name, path in contents(skill).items():
                info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
                info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
                z.writestr(info, path.read_bytes())
