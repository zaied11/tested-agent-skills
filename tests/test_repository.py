import importlib.util
import json
import re
import struct
import zipfile

from conftest import ROOT, SKILLS

EDITIONS = ("checks", "deploy", "desk", "home", "pages", "shop", "world")  # and arabic, which has the name of the plugin with programs
PLUGINS = sorted(p for p in (ROOT / "plugins").iterdir() if p.is_dir())


def test_every_skill_is_listed():
    assert len(SKILLS) == len(list(ROOT.glob("plugins/*/skills/*/SKILL.md"))) == 65
    for page in ("CATALOG.md", "CATALOG.ar.md"):
        text = (ROOT / page).read_text(encoding="utf-8")
        for n, folder in SKILLS.items():
            assert text.count(f"({folder.relative_to(ROOT).as_posix()}/SKILL.md)") in (1, 2) and text.count(f"/raw/main/downloads/{n}.zip)") == 1, (page, n)


def test_plugins():
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    listed = {p["source"]: p for p in market["plugins"]}
    assert sorted(listed) == [*(f"./directory/{e}" for e in EDITIONS), *(f"./plugins/{p.name}" for p in PLUGINS)] and len(PLUGINS) == 9
    for edition in (f"./directory/{e}" for e in EDITIONS):
        about = json.loads((ROOT / edition / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        assert (about["name"], about["description"]) == (listed[edition]["name"], listed[edition]["description"])
    for p in PLUGINS:
        about = json.loads((p / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        readme = (p / "README.md").read_text(encoding="utf-8")
        assert about["name"] == listed[f"./plugins/{p.name}"]["name"] and about["description"] == listed[f"./plugins/{p.name}"]["description"]
        assert (p / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes()
        assert all(f"- **{s.name}**: " in readme for s in (p / "skills").iterdir()) and f"/plugin install {about['name']} --marketplace" in readme
        assert readme.count("\n- \"") + readme.count("\n- «") >= 3, "three or more example requests"
        if p.name == "deploy":
            continue  # the directory refused it with any picture
        icon = (p / ".claude-plugin" / "icon.png").read_bytes()
        assert icon[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", icon[16:24]) == (1024, 1024)


def test_every_program_has_a_page_of_text():
    text = (ROOT / "directory" / "README.md").read_text(encoding="utf-8")
    pairs = re.findall(r"^\| \[([\w-]+)\]\(\.\./(\S+?)\) \| \[([\w-]+)\]\((\S+?)\) \|$", text, re.M)
    assert sorted(a for a, *_ in pairs) == sorted(SKILLS) and all((ROOT / one).exists() and (ROOT / "directory" / two).exists() for _, one, _, two in pairs)
    pages = {p.parent.name for p in [*(ROOT / "directory").glob("*/skills/*/SKILL.md"), *(ROOT / "more-pages").glob("*/SKILL.md")]}
    assert pages - {b for _, _, b, _ in pairs} == {"numbers-dates-money"} and len(pages) == 66
    for page in ("README.md", "README.ar.md"):
        front = (ROOT / page).read_text(encoding="utf-8")
        assert all(f"(directory/{e}/README.md)" in front for e in EDITIONS) and "(directory/README.md)" in front


def test_downloads_are_up_to_date():
    spec = importlib.util.spec_from_file_location("make_zips", ROOT / "make_zips.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    packages = m.packages()
    assert sorted(p.stem for p in (ROOT / "downloads").glob("*.zip")) == sorted(packages) == sorted([*SKILLS, *m.EDITIONS.values()]) and sorted(m.EDITIONS) == list(EDITIONS)
    for n, files in packages.items():
        with zipfile.ZipFile(ROOT / "downloads" / f"{n}.zip") as z:
            assert {x: z.read(x) for x in z.namelist()} == {k: v.read_bytes() for k, v in files.items()}, "run: python make_zips.py"
            assert all(x.startswith(f"{n}/") for x in z.namelist())
