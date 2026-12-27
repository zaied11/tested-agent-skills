"""Try the skills for AI agents on public projects, to see how often they are wrong. Needs git and the internet; only reads what it downloads.

  python tests/check_public_projects.py [FOLDER for the downloads]
"""
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from conftest import SKILLS, load

SKILL_COLLECTIONS = """agentskills/agentskills anthropics/skills anthropics/claude-plugins-official blader/humanizer coreyhaines31/marketingskills emilkowalski/skills juliusbrussee/caveman leonxlnx/taste-skill mattpocock/skills
    nextlevelbuilder/ui-ux-pro-max-skill obra/superpowers pbakaus/impeccable remotion-dev/skills supabase/agent-skills vercel-labs/agent-browser vercel-labs/agent-skills vercel-labs/skills""".split()
PROJECTS = """anthropics/claude-code-action biomejs/biome browser-use/browser-use cline/cline google-gemini/gemini-cli langchain-ai/langchain langgenius/dify microsoft/playwright modelcontextprotocol/python-sdk
    modelcontextprotocol/typescript-sdk openai/codex openai/openai-agents-python pnpm/pnpm pydantic/pydantic-ai shadcn-ui/ui vercel/ai""".split()


def program(skill, name, *args):
    r = subprocess.run([sys.executable, "-I", str(SKILLS[skill] / "scripts" / name), *map(str, args)], capture_output=True, text=True, encoding="utf-8", timeout=900)
    assert "Traceback" not in r.stderr, r.stderr
    return r.stdout


def main(folder):
    for repo in SKILL_COLLECTIONS + PROJECTS:
        at = folder / repo.replace("/", "__")
        if not at.exists():
            subprocess.run(["git", "clone", "-q", "--depth", "1", f"https://github.com/{repo}", str(at)], check=True)
    count, shown = Counter(), []
    guard = load("plugins/ai-agents/skills/command-guard/scripts/guard.py")
    blocks = set()
    for repo in SKILL_COLLECTIONS:
        at = folder / repo.replace("/", "__")
        count["skills"] += len({f.read_bytes() for f in at.rglob("SKILL.md") if f.is_file()})
        out = program("skill-safety-check", "skill_check.py", at)
        count["STOP lines"] += len(re.findall(r"^  STOP", out, re.M))
        shown += [f"{repo}: {x.strip()}" for x in re.findall(r"^  STOP.*\n.*", out, re.M)]
        out = program("skill-doctor", "skill_doctor.py", at)
        count["skills that do not load or miss a program they start"] += len(re.findall(r"^  ERROR", out, re.M))
        for f in at.rglob("*.md"):
            if f.is_file():
                blocks |= {m[1] for m in re.finditer(r"^[ \t]*```(?:bash|sh|shell|zsh|console)[^\n]*\n(.*?)^[ \t]*```", f.read_text(encoding="utf-8", errors="replace"), re.S | re.M)}
    for b in blocks:
        count["blocks of shell commands"] += 1
        count["of them stopped or asked about"] += bool(guard.Guard("/home/me/shop", "/home/me").check(b))
    for repo in SKILL_COLLECTIONS + PROJECTS:
        out = program("agent-notes-check", "notes_check.py", folder / repo.replace("/", "__"))
        count["projects with notes for agents"] += "lines, about" in out
        lines = re.findall(r"^  (?:GONE|COMMAND|VERSION|AGAINST) .*", out, re.M)
        count["places in the notes that are out of date"] += len(lines)
        shown += [f"{repo}: {x.strip()}" for x in lines]
    for k, v in count.items():
        print(f"{v:7,}  {k}")
    print("\nto look at by hand:\n" + "\n".join(f"  {x}" for x in shown))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        main(Path(sys.argv[1]))
    else:
        with tempfile.TemporaryDirectory() as d:
            main(Path(d))
