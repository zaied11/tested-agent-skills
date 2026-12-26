#!/usr/bin/env python3
"""Rebuild downloads/*.zip, the files people upload to Claude on the web. Run it after changing a skill."""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def contents(folder):
    """{name inside the ZIP: file}. The folder of the skill or plugin must be the top level."""
    found = {f"{folder.name}/{p.relative_to(folder).as_posix()}": p for p in sorted(folder.rglob("*"))
             if p.is_file() and "__pycache__" not in p.parts}
    return {**found, f"{folder.name}/LICENSE": ROOT / "LICENSE"}


def packages():
    """{name of the ZIP: {name inside: file}}: every skill, and the text edition for every country as one plugin."""
    out = {p.name: contents(p) for p in sorted(ROOT.glob("plugins/*/skills/*")) if p.is_dir()}
    world = contents(ROOT / "directory" / "world")
    return {**out, "country-by-country": {k.replace("world/", "country-by-country/", 1): v for k, v in world.items()}}


if __name__ == "__main__":
    (ROOT / "downloads").mkdir(exist_ok=True)
    for package, files in packages().items():
        with zipfile.ZipFile(ROOT / "downloads" / f"{package}.zip", "w") as z:
            for name, path in files.items():
                info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
                info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
                z.writestr(info, path.read_bytes())
