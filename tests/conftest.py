import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILLS = {p.name: p for p in sorted(ROOT.glob("plugins/*/skills/*"), key=lambda p: p.name) if p.is_dir()}


@pytest.fixture
def run(tmp_path):
    """run("skill/script.py", arg, ..., files={"a.csv": "text"}) runs inside an empty folder and returns (exit code, output)."""
    def go(script, *args, files=None, ok=None):
        for name, text in (files or {}).items():
            f = tmp_path / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
        skill, name = script.split("/")
        r = subprocess.run([sys.executable, str(SKILLS[skill] / "scripts" / name), *map(str, args)],
                           cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", timeout=120)
        out = r.stdout + r.stderr
        assert "Traceback" not in out, out
        if ok is not None:
            assert r.returncode == ok, out
        return r.returncode, out
    go.dir = tmp_path
    return go
