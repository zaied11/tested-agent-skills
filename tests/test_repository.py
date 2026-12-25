import importlib.util
import json
import zipfile

from conftest import SKILLS

ROOT = SKILLS.parent
NAMES = sorted(p.name for p in SKILLS.iterdir() if p.is_dir())


def test_every_skill_is_listed():
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert len(NAMES) == 50 and sorted(s.split("/")[-1] for p in market["plugins"] for s in p["skills"]) == NAMES
    for page in ("README.md", "README.ar.md"):
        text = (ROOT / page).read_text(encoding="utf-8")
        for n in NAMES:
            assert text.count(f"(skills/{n}/SKILL.md)") == text.count(f"/raw/main/downloads/{n}.zip)") == 1, (page, n)


def test_downloads_are_up_to_date():
    spec = importlib.util.spec_from_file_location("make_zips", ROOT / "make_zips.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert sorted(p.stem for p in (ROOT / "downloads").glob("*.zip")) == NAMES
    for n in NAMES:
        with zipfile.ZipFile(ROOT / "downloads" / f"{n}.zip") as z:
            assert {x: z.read(x) for x in z.namelist()} == {k: v.read_bytes() for k, v in m.contents(SKILLS / n).items()}, "run: python make_zips.py"
