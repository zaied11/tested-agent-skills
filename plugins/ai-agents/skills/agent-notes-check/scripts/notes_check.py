#!/usr/bin/env python3
"""Compare the notes that AI agents read (CLAUDE.md, AGENTS.md, .cursorrules, ...) with the project they describe.

  python notes_check.py PROJECT
  python notes_check.py PROJECT --file docs/agents.md    another file with such notes; can be used several times
"""
import argparse
import difflib
import fnmatch
import json
import os
import posixpath
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

NAMES = {"claude.md", "claude.local.md", "agents.md", "agents.override.md", "agent.md", "gemini.md", ".cursorrules", ".windsurfrules", ".clinerules", "copilot-instructions.md", "warp.md", "conventions.md"}
FOLDERS = (".cursor/rules/", ".claude/rules/", ".github/instructions/", ".windsurf/rules/", ".clinerules/")
SKIP = {".git", "node_modules", "vendor", "dist", "build", ".next", "venv", ".venv", "target", "__pycache__", ".dart_tool", "Pods", ".turbo", "coverage", "third_party"}
ENDINGS = ("md mdx txt py pyi js mjs cjs jsx ts mts cts tsx vue svelte astro html css scss sass less json jsonc json5 yaml yml toml ini cfg conf sh bash zsh ps1 bat go rs rb php java kt kts swift m mm c h cc cpp hpp cs fs dart sql prisma graphql gql proto "
           "tf hcl lua r jl ex exs erl clj scala sbt gradle xml svg png jpg ico lock mod sum ipynb csv tsv arb po env example dockerfile makefile mk cmake nix zig vb pl tpl hbs ejs pug njk liquid snap feature robot").split()
PLACEHOLDER = re.compile(r"[<>{}$%|=;,\"'`()!]|\.\.\.|…|(?<![a-z])(path/|your[-_/]|my[-_](app|project|feature|component|file)|foo|bar|baz|example|sample|xxx+|yyyy|name\.|filename|some[-_]|new[-_]|placeholder|x\.\w+$|[xyn]$)(?![a-z]{2})", re.I)
UNSURE = re.compile(r"\b(e\.g\.|for example|for instance|such as|like `|create[sd]?|creating|generate[sd]?|writes?|written to|output|will be|would|legacy|removed|deleted|no longer|used to|renamed|deprecated|if (it|they|present|there)|when present|optional|may (exist|contain)|"
                    r"template|instead of|don't|do not|never|avoid|wrong|bad|gone|missing|was|were|old|formerly|planned|todo|gitignored?|ignored|local only|untracked|branch(es)?|(that|other|another|separate|private|different|external|sister) repo\w*)\b"
                    r"|\bnot\s+(in |at |under )?`|❌", re.I)
ELSEWHERE = re.compile(r"`?([A-Za-z][\w.]*(?:[-/][\w.]+)+)`?(?:'s)?\s+(?:repo|repository)\b|\b(?:repo|repository)\s+`([\w.-]+/[\w.-]+)`")  # names of other repositories
COMMON = re.compile(r"(^|/)(index|main|app|data|types?|utils?|config|constants|helpers|styles?|readme|license|package|settings|__init__|mod|lib|test|setup|description|name)\b[\w.-]*$", re.I)
EMPTY = re.compile(r"^\W*(always |please |make sure (to|that you) |you should |try to |be sure to )?((write|produce|keep|ensure) (the )?(clean|good|high.quality|quality|maintainable|readable|well.structured|elegant|robust|simple)[\w, -]*(code|solutions?|codebase)?"
                   r"|follow (the )?(industry |common |general |coding |software )?(best practices|conventions|standards|good practices)|use (meaningful|descriptive|good|clear) (variable |function )*names|be (careful|concise|helpful|thorough|professional)( and \w+)?"
                   r"|think (carefully|step by step|hard)|(ensure|make sure) (the )?(code|everything|it) (works|is correct|is clean)( correctly| properly)?|(do not|don't|avoid) (write|introduce|introducing|make|making) (bugs|mistakes|errors|bad code)|handle errors (properly|gracefully|correctly)"
                   r"|optimi[sz]e (for )?performance|test (your|the) code( properly| thoroughly)?|keep it simple( and \w+)?|you are an? (expert|senior|experienced)[^.]{0,80})\W*$", re.I)
SECRET = re.compile(r"\b(sk-(ant-|proj-|live_)?[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{40,}|AKIA[0-9A-Z]{16}|xox[abprs]-[\w-]{20,}|AIza[\w-]{30,}|glpat-[\w-]{18,}|eyJ[\w-]{20,}\.eyJ[\w-]{20,}\.[\w-]{10,}|(postgres(ql)?|mysql|mongodb(\+srv)?|redis)://[^\s:/@]+:[^\s@<>{}$*]{4,}@(?!localhost|127\.)[^\s/]+)")
PACKAGES = {"react": "react", "next.js": "next", "nextjs": "next", "vue": "vue", "nuxt": "nuxt", "svelte": "svelte", "sveltekit": "@sveltejs/kit", "angular": "@angular/core", "typescript": "typescript", "tailwind": "tailwindcss", "tailwind css": "tailwindcss",
            "tailwindcss": "tailwindcss", "express": "express", "prisma": "prisma", "vite": "vite", "vitest": "vitest", "jest": "jest", "eslint": "eslint", "zod": "zod", "expo": "expo", "react native": "react-native", "electron": "electron", "astro": "astro", "remix": "@remix-run/react",
            "storybook": "storybook", "playwright": "@playwright/test", "fastify": "fastify", "nestjs": "@nestjs/core", "drizzle": "drizzle-orm", "three.js": "three", "biome": "@biomejs/biome"}
LOCKS = {"package-lock.json": "npm", "npm-shrinkwrap.json": "npm", "pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn", "bun.lock": "bun", "bun.lockb": "bun"}
BUILT_IN = {"npm": "install i ci add uninstall remove rm update up run run-script exec x init create publish pack link outdated audit view info login logout whoami version config cache ls list prune dedupe why help root bin doctor fund explain query sbom pkg token owner "
                   "deprecate dist-tag unpublish search org team access ping rebuild set get completion edit repo docs bugs star stars unlink shrinkwrap diff"}
BUILT_IN = {k: set(v.split()) for k, v in BUILT_IN.items()}
OTHERS = set("install i add remove rm uninstall un update up upgrade upgrade-interactive run exec dlx x create init publish pack link unlink outdated audit why list ls ll la import store patch patch-commit patch-remove deploy fetch rebuild rb prune env setup config get set node global workspace workspaces "
             "info cache global bin root self-update server approve-builds dedupe constraints plugin npm version versions policies login logout tag team owner login pm upgrade build test start completion help doctor licenses c recursive multi m -r search view catalog ci plugins stage unplug explain set".split())


class Project:
    def __init__(self, root):
        self.root = root
        self.files, self.folders, self.gone = set(), set(), None
        for at, folders, files in os.walk(root):
            folders[:] = [f for f in folders if f not in SKIP or f in ("build", "vendor", "target", "dist") and not (Path(at) / f / ".gitkeep").exists() and self.tracked(at, f)]
            inside = Path(at).relative_to(root).as_posix()
            inside = "" if inside == "." else inside + "/"
            self.folders |= {inside + f for f in folders}
            self.files |= {inside + f for f in files}
        self.by_name = defaultdict(list)
        for f in self.files | self.folders:
            self.by_name[posixpath.basename(f).lower()].append(f)
        self.scripts = {}
        for f in self.files:
            if posixpath.basename(f) == "package.json":
                try:
                    about = json.loads(self.read(f))
                except ValueError:
                    continue
                if isinstance(about, dict) and isinstance(about.get("scripts") or {}, dict):
                    self.scripts[posixpath.dirname(f)] = about
        self.make = self.targets(r"(^|/)(GNU|BSD)?[Mm]akefile$|\.mk$", r"^([\w./%-]+(?:\s+[\w./%-]+)*)\s*:(?!=)")
        self.just = self.targets(r"(^|/)\.?[Jj]ustfile$|\.just$", r"^(?:@?([\w-]+)(?:[ \t]+[^:\n]*)?:(?!=)|alias[ \t]+([\w-]+)[ \t]*:=)")
        self.task = self.targets(r"(^|/)[Tt]askfile\.ya?ml$", r"^  ([\w:-]+):")
        self.composer = set()
        for f in self.files:
            if posixpath.basename(f) == "composer.json":
                try:
                    self.composer |= set(json.loads(self.read(f)).get("scripts", {}))
                except (ValueError, AttributeError):
                    pass

    def tracked(self, at, folder):
        return (Path(at) / ".git").exists() and bool(self.git("ls-files", "--", folder))

    def git(self, *words):
        try:
            r = subprocess.run(["git", "-C", str(self.root), *words], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
            return r.stdout.strip() if r.returncode == 0 else ""
        except (OSError, subprocess.TimeoutExpired):
            return ""

    def read(self, name):
        try:
            return (self.root / name).read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""

    def targets(self, files, pattern):
        found = [f for f in self.files if re.search(files, f)]
        return {t for f in found for m in re.finditer(pattern, self.read(f), re.M) for t in (m[1] or m[m.lastindex]).split()} if found else None

    def ignored(self, names):
        """Those of the names that git leaves out on purpose, such as .env.local or dist/."""
        if not names:
            return set()
        try:
            r = subprocess.run(["git", "-C", str(self.root), "check-ignore", "--no-index", "--stdin"], input="\n".join(names), capture_output=True, text=True, encoding="utf-8", timeout=30)
            return set(r.stdout.splitlines())
        except (OSError, subprocess.TimeoutExpired):
            return set()

    def find(self, name, near):
        """Whether a path from the notes is there: from the folder of the notes, from the top, or as the end of a longer path."""
        name = name.rstrip("/")
        tries = [posixpath.normpath(posixpath.join(d, name)) for d in (near, *self.above(near))]
        if any(t in self.files or t in self.folders or t == "." for t in tries):
            return True
        if any(c in name for c in "*?") or "[" in name and "]" not in name:
            pattern = name.replace("**/", "*")
            return any(fnmatch.fnmatch(f, x) for x in (pattern, "*/" + pattern) for f in self.files | self.folders)
        if (self.root / near / name).exists() or (self.root / name).exists():
            return True
        return any(f == name or f.endswith("/" + name) for f in self.by_name.get(posixpath.basename(name).lower(), []))

    def above(self, folder):
        while folder:
            folder = posixpath.dirname(folder)
            yield folder

    def similar(self, name):
        """Where a file with the same name, or the same name and another ending, stands now."""
        base = posixpath.basename(name.rstrip("/"))
        stem, end = posixpath.splitext(base.lower())
        kin = [{".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts"}, {".yml", ".yaml", ".toml", ".json", ".jsonc"}, {".css", ".scss", ".sass", ".less"}, {".md", ".mdx", ".txt", ".rst"}]
        near = next((k for k in kin if end in k), {end})
        same = self.by_name.get(base.lower(), []) or [f for n, fs in self.by_name.items() if posixpath.splitext(n)[0] == stem and posixpath.splitext(n)[1] in near and len(stem) > 3 for f in fs]
        best = max(same, key=lambda f: difflib.SequenceMatcher(None, f, name).ratio()) if same else ""
        return best if len(same) == 1 or best and difflib.SequenceMatcher(None, best, name).ratio() > 0.6 else ""

    def deleted(self, name):
        """The day on which git deleted this file, if it knows."""
        if self.gone is None:
            self.gone, day = {}, ""
            for line in self.git("log", "--diff-filter=D", "--name-only", "--format=>%cs", "-n", "20000").splitlines():
                if line.startswith(">"):
                    day = line[1:]
                elif line:
                    self.gone.setdefault(line, day)
                    self.gone.setdefault("/" + posixpath.basename(line), day)
        name = name.rstrip("/")
        return self.gone.get(name if "/" in name else "/" + name) or next((d for f, d in self.gone.items() if f.endswith("/" + name) or f.startswith(name + "/")), "") if self.gone else ""


def pieces(text):
    """(line number, text, kind) of everything in backticks, code blocks, links and imports."""
    fence, language = None, ""
    for n, line in enumerate(text.split("\n"), 1):
        m = re.match(r"\s*(```+|~~~+)\s*([\w+-]*)", line)
        if m:
            fence, language = (None, "") if fence else (m[1], m[2].lower())
            continue
        if fence:
            if language in ("", "bash", "sh", "shell", "zsh", "console", "text", "txt", "plaintext", "tree", "powershell"):
                yield n, line, "tree" if re.search(r"[├└│]|^\s*\S+/\s*(#|$)", line) else "shell" if language not in ("text", "txt", "plaintext", "tree") else "other", line
            continue
        for m in re.finditer(r"(?<!`)`([^`\n]+)`(?!`)", line):
            yield n, m[1], "code", line
        for m in re.finditer(r"\[[^\]\n]*\]\(\s*<?([^)\s>]+)", line):
            yield n, m[1], "link", line
        for m in re.finditer(r"(?:^|\s)@((?:~|\.{0,2})/?[\w.-]+(?:/[\w.@-]+)+|[\w-]+\.(?:md|mdc|txt))(?=[\s,;)]|$)", re.sub(r"`[^`]*`", "", line)):
            yield n, m[1].rstrip("."), "import", line


def path_in(word, kind, project):
    """The path that a word in the notes means, or None when it is something else."""
    w = re.sub(r"[#?].*$" if kind == "link" else r"(?<=\w)#[\w-]*$", "", word.strip().strip("'\"(),;"))
    w = re.sub(r":\d+(-\d+)?(:\d+)?$|::.*$", "", w).rstrip(".,:") if not w.endswith("..") else w
    if not w or re.match(r"[a-z][\w+.-]*:|//|~|#|@|-|\\", w, re.I) or re.search(r"\s", w) or PLACEHOLDER.search(w.replace("[", "").replace("]", "")) or len(w) > 200 or len(w) < 3:
        return None
    rooted = w.startswith("/")
    w = re.sub(r"^(\./|/)+", "", w)
    parts = w.rstrip("/").split("/")
    last = parts[-1]
    ending = last.rsplit(".", 1)[-1].lower() if "." in last else ""
    known = ending in ENDINGS and re.search(r"[A-Za-z_\d\])-]\.\w+$", last)
    top = parts[0] in project.folders or parts[0] in project.files
    if kind == "link":
        return w if known or top or w.endswith("/") else None
    if len(parts) == 1:
        if not known or not re.fullmatch(r"[\w.@-]+\.\w+", w) or re.fullmatch(r"[A-Z]?[a-z]*\.(js|io|ai|co|py|c|h|m|r|env|lock|example|mod|sum|md)", w) and w.lower() not in ("readme.md",):
            return None  # Next.js, node.js, ctx.env are no files of the project
        return None if re.fullmatch(r"[\w$]+\.(c|h|m|r|pl|env|po|sql|lock|example|sum|mod|snap|feature|conf|html|json|css|go|rs|swift|fs|vb)", w) and not re.search(r"[-_]|^[A-Z]", w) and w.split(".")[0] in (
            "process", "res", "req", "ctx", "this", "self", "app", "db", "window", "document", "response", "request", "context", "c", "e", "event", "config", "options", "import", "z", "t") else w
    if rooted and not top:
        return None  # an address of a web page or interface
    if top:
        return w
    return w if known and not re.search(r"\.(com|org|io|dev|net)/", w) and not parts[0].startswith(".") else None


def script_missing(project, line, near):
    """(command, why) for scripts of package.json, make, just and task that do not exist."""
    out = []
    here = re.search(r"\bcd\s+([\w./-]+)", line)
    for m in re.finditer(r"(?<![\w./-])(npm|pnpm|yarn|bun)((?:\s+(?:-\S+|--\S+(?:=\S+)?))*)\s+(run(?:-script)?\s+)?((?:--?\S+\s+)*)([A-Za-z][\w:.@/-]*)", line):
        tool, flags, run, more, name = m[1], m[2] + m[4], m[3], "", m[5]
        name = name.rstrip(".,:;")
        if not project.scripts or re.search(r"(^|\s)(-w|--workspace|--filter|-F|--cwd|--prefix|-C|--dir|-g|--global)\b", flags) or re.search(r"[<>{}\[\]$*]", line[m.end(5):m.end(5) + 1]) or PLACEHOLDER.search(name):
            if not (project.scripts and run and re.search(r"(-w|--workspace|--filter|-F)", flags)):
                continue
        if not run and (name in OTHERS or tool == "npm" and (name in BUILT_IN["npm"] or name not in ("test", "start", "stop", "restart", "t"))):
            if name not in ("test", "start") or tool == "bun":
                continue
        if not run and tool in ("yarn", "pnpm", "bun") and (project.root / "node_modules").exists() is False and not re.search(r"[:]", name) and name not in ("test", "start", "lint", "build", "dev", "format", "typecheck", "type-check", "e2e", "check"):
            continue  # it may be a program of a package, such as yarn tsc
        name = {"t": "test"}.get(name, name)
        found = [d for d, p in project.scripts.items() if name in (p.get("scripts") or {})]
        if not found and (name in ("start",) and "server.js" in project.files):
            continue
        if not found:
            almost = difflib.get_close_matches(name, {s for p in project.scripts.values() for s in (p.get("scripts") or {})}, 1, 0.6)
            out.append((f"{tool} {run or ''}{name}", "there is no such script in package.json" + (f"; there is {almost[0]}" if almost else "")))
    for tool, known in (("make", project.make), ("just", project.just), ("task", project.task), ("composer", project.composer or None)):
        for m in re.finditer(rf"(?:^|[;&|]\s*|\$ ){tool}\s+(?:-\w+\s+)*([a-z][\w:.-]*)(?=\s|$|[;&|])", line.strip()) if known is not None else ():
            if tool == "composer" and m[1] in "install update require remove dump-autoload run run-script exec create-project show outdated validate audit why global self-update config init test".split():
                continue
            if m[1] not in known and not any("%" in k and fnmatch.fnmatch(m[1], k.replace("%", "*")) for k in known):
                almost = difflib.get_close_matches(m[1], known, 1, 0.6)
                out.append((f"{tool} {m[1]}", f"there is no such target for {tool}" + (f"; there is {almost[0]}" if almost else "")))
    return out


def installed(project):
    """{name: versions in use}, and {name: smallest version allowed} of what the project really uses."""
    out, least = {}, {}
    for d, p in sorted(project.scripts.items(), key=lambda x: len(x[0])):
        for group in ("dependencies", "devDependencies", "peerDependencies"):
            for name, v in (p.get(group) or {}).items() if isinstance(p.get(group) or {}, dict) else ():
                m = re.match(r"[~^=v]{0,2}(\d+)", str(v))
                if m and "||" not in str(v):
                    out.setdefault(name, set()).add(m[1])
        m = re.search(r"\d+", str((p.get("engines") or {}).get("node", ""))) if isinstance(p.get("engines") or {}, dict) else None
        if m and not d:
            least["node"] = m[0]
    for f, name in ((".nvmrc", "node"), (".node-version", "node"), (".python-version", "python")):
        m = re.match(r"\s*v?(\d+(?:\.\d+)?)", project.read(f)) if f in project.files else None
        if m:
            out.setdefault(name, set()).add(m[1].split(".")[0] if name == "node" else m[1])
    for f, pattern, name in (("pyproject.toml", r"requires-python\s*=\s*[\"'][^\d\"']*(3\.\d+)", "python"), ("go.mod", r"^go\s+(\d+\.\d+)", "go")):
        m = re.search(pattern, project.read(f), re.M) if f in project.files else None
        if m:
            least[name] = m[1]
    return out, least


def tokens(text):
    """Roughly how many tokens a text is: about four letters each, and one for every Chinese, Japanese or Korean sign."""
    dense = len(re.findall("[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]", text))
    other = len(re.findall("[\u0370-\u1fff]", text))
    return round(dense * 1.1 + other / 2.3 + (len(text) - dense - other) / 4)


def norm(line):
    return re.sub(r"[^\w ]+", "", re.sub(r"^\s*([-*+]|\d+[.)]|#+)\s*", "", line)).lower().strip()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("project", type=Path)
    p.add_argument("--file", action="append", default=[], help="another file with notes, named from the top of the project")
    a = p.parse_args()
    if not a.project.is_dir():
        sys.exit(f"error: {a.project} is not a folder")
    root = a.project.resolve()
    project = Project(root)
    notes = sorted({f for f in project.files if posixpath.basename(f).lower() in NAMES and (posixpath.basename(f).lower() not in ("conventions.md", "agent.md", "warp.md") or "/" not in f) or any(x in f"/{f}" and f.endswith((".md", ".mdc")) for x in map("/{}".format, FOLDERS))} | {x.replace("\\", "/") for x in a.file},
                   key=lambda f: (f.count("/"), f))
    for f in a.file:
        if not (root / f).is_file():
            sys.exit(f"error: {f} is not in {a.project}")
    if not notes:
        print("no notes for agents here (CLAUDE.md, AGENTS.md, GEMINI.md, .cursorrules, .cursor/rules, copilot-instructions.md)")
        sys.exit(0)
    said, texts, seen, links = defaultdict(list), {}, {}, {}
    versions, least = installed(project)
    number = lambda v: [int(x) for x in v.split(".")]
    locks = {t for f, t in LOCKS.items() if f in project.files}
    for f in notes:
        if (root / f).is_symlink():
            links[f] = os.readlink(root / f)
            continue
        text = texts[f] = re.sub(r"[^\n]{5000,}", "", project.read(f))  # nobody writes notes in lines like that
        near = posixpath.dirname(f)
        checks, told, elsewhere = [], set(), set()
        others = {next(filter(None, m)) for m in ELSEWHERE.findall(text)}
        others = {o for o in others if posixpath.basename(o) not in (root.name, "")}
        section = []
        for n, line in enumerate([*text.split("\n"), "# end"], 1):  # parts that talk about another repository
            if re.match(r"#{1,6}\s", line):
                if any(re.search(r"\b(that|other|another|separate|private|different|external|sister) repo", x, re.I) for _, x in section[:4]):
                    elsewhere |= {i for i, _ in section}
                section = []
            section.append((n, line))
            if any(o in line for o in others):
                elsewhere.add(n)
        for n, piece, kind, line in pieces(text):
            if kind == "import":
                if not project.find(piece, near) and not piece.startswith("~") and (posixpath.splitext(piece)[1] or piece.split("/")[0] in project.folders):
                    said[f].append((n, "GONE", f"@{piece} is imported, but the file is not there" + (f"; there is {project.similar(piece)}" if project.similar(piece) else "")))
                continue
            if kind == "tree":
                continue
            if kind in ("code", "shell") and n not in elsewhere:
                for command, why in script_missing(project, piece, near):
                    if command not in told and not re.search(r"\b(not|don't|never|instead of|no longer)\b", line[:line.find(piece)] if kind == "code" else "", re.I):
                        told.add(command)
                        said[f].append((n, "COMMAND", f"`{command}`: {why}"))
                m = re.search(r"(?<![\w./-])(npm|pnpm|yarn|bun)\s+(i|install|ci|add)\b", piece)
                if m and (kind == "shell" or re.match(r"\W*(\d+\W+)?(run|use|install|execute)?\W*$", line[:line.find(piece)], re.I)) and len(locks) == 1 and m[1] not in locks and ("tool", m[1]) not in told and not re.search(rf"\b(not|don't|never|instead of|avoid|no)\b[^.]*{m[1]}", line, re.I) and not re.search(r"-g\b|--global", piece):
                    told.add(("tool", m[1]))
                    said[f].append((n, "COMMAND", f"`{m[0]}`: the project uses {next(iter(locks))}, by its lock file"))
            for word in piece.split() if kind == "shell" else [piece]:
                name = path_in(word, kind, project)
                if kind == "shell" and name and (re.search(r"^\s*(\w+=|#)", piece) or name.split("/")[0] not in project.folders or re.search(rf"(>|-o|--out\S*|mkdir\s+-p|mkdir|touch|--name)\s*[\"']?(\./)?{re.escape(word.strip('./'))}", piece)):
                    name = None
                if name and not project.find(name, near):
                    checks.append((n, name, line))
        ignored = project.ignored([c[1] for c in checks])
        for n, name, line in checks:
            if name in ignored or name in told or name.split("/")[0] in SKIP or n in elsewhere or UNSURE.search(re.sub(r"`[^`]*`", "`", line)):
                continue
            top = name.split("/")[0]
            home = name.count("/") > 1 and project.find(posixpath.dirname(name.rstrip("/")), near) or "/" in name and any(posixpath.normpath(posixpath.join(d, top)) in project.folders for d in (near, *project.above(near)))
            when, other = project.deleted(name), project.similar(name)
            file = "." in posixpath.basename(name.rstrip("/"))
            if not (when or home and (file or name.endswith("/")) or "/" in name and file and other and not COMMON.search(name)):
                continue  # it may stand in another project, or be no path at all
            told.add(name)
            said[f].append((n, "GONE", f"{name} is not in the project" + (f"; there is {other}" if other and not COMMON.search(name) else "") + (f"; it was deleted on {when}" if when else "")))
        block = False
        for n, line in enumerate(text.split("\n"), 1):
            for m in re.finditer(r"(?<![\w@/.-])(" + "|".join(sorted(map(re.escape, PACKAGES), key=len, reverse=True)) + r"|node(?:\.js)?|python|go)\s*(?:version\s*)?(?:v|>=?\s*|\^|~)?\s*(\d+(?:\.\d+)?)(?![\d%]|\s*(?:files?|lines?|rules?|components?|px|ms|times|minutes?|x\b))", line, re.I):
                name = m[1].lower()
                key = "node" if name.startswith("node") else name if name in ("python", "go") else PACKAGES[name]
                want = m[2] if key in ("python", "go") else m[2].split(".")[0]
                real = versions.get(key) or ({least[key]} if key in least and number(want) < number(least[key]) else None)
                both = real and any(re.search(rf"(?<!\w){re.escape(m[1])}\s*(version\s*)?v?{re.escape(v)}(?!\d)", text, re.I) for v in real)
                if real and want not in real and not both and not (key in ("python", "go") and "." not in want) and not re.search(r"\b(upgrad|migrat|from|was|before|until|older|legacy|or (later|newer|above|higher)|\+)", line, re.I) and f"{m[2]}+" not in line and ">" not in m[0]:
                    said[f].append((n, "VERSION", f"{m[0].strip()}: the project uses {', '.join(sorted(real))}"))
            if EMPTY.match(re.sub(r"[*_`]", "", re.sub(r"^\s*([-*+]|\d+[.)])\s*", "", line))):
                said[f].append((n, "EMPTY", f"\"{line.strip(' -*')[:80]}\" says nothing that an agent could do differently"))
            m = SECRET.search(line)
            if m:
                said[f].append((n, "SECRET", f"{m[0][:7]}… looks like a password or key; everybody who has the project has it. Change it, then remove it"))
            if re.search("[\U000e0000-\U000e007f\u202a-\u202e\u2066-\u2069]|\u200b{3,}", line):
                said[f].append((n, "HIDDEN", "characters that nobody can see on the screen"))
            key = norm(line)
            if re.match(r"\s*(```|~~~)", line):
                block = not block
            if len(key.split()) >= 7 and not block:
                before = seen.get(key)
                if before and (before[0] == f or posixpath.dirname(before[0]) == near and {posixpath.basename(before[0]).lower(), posixpath.basename(f).lower()} != {"claude.md", "agents.md"}):
                    said[f].append((n, "TWICE", f"the same as {'' if before[0] == f else before[0] + ' '}line {before[1]}: \"{line.strip()[:70]}\""))
                seen.setdefault(key, (f, n))
        style = defaultdict(list)
        for n, line in enumerate(text.split("\n"), 1):
            low = line.lower()
            for topic, choices in {"indentation": {"tabs": r"\b(use|prefer|indent with)\b[^.]{0,25}\btabs\b", "spaces": r"\b(use|prefer|indent with)\b[^.]{0,25}\bspaces\b|\b[248][- ]spaces?\b"},
                                   "quotes": {"single quotes": r"\b(use|prefer)\b[^.]{0,20}\bsingle quotes", "double quotes": r"\b(use|prefer)\b[^.]{0,20}\bdouble quotes"},
                                   "semicolons": {"no semicolons": r"\b(no|omit|without|avoid) semicolons", "semicolons": r"\b(always |do )?(use|add|require)\b[^.]{0,12}\bsemicolons"}}.items():
                hits = [c for c, r in choices.items() if re.search(r, low)]
                if len(hits) == 1 and not re.search(r"\b(not|don't|never|instead)\b", low) or hits == ["no semicolons"]:
                    style[topic].append((hits[0], n, re.findall(r"\b(python|go|makefiles?|typescript|javascript|css|yaml|json|rust|java|html|swift|kotlin|php|ruby|c\+\+|sql)\b", low)))
        for topic, all_ in style.items():
            for i, (c1, n1, l1) in enumerate(all_):
                for c2, n2, l2 in all_[i + 1:]:
                    if c1 != c2 and (not l1 and not l2 or set(l1) & set(l2)):
                        said[f].append((n2, "AGAINST", f"line {n1} asks for {c1}, this line for {c2}"))
                        break
    by_folder = defaultdict(dict)
    for f in texts:
        by_folder[posixpath.dirname(f)][posixpath.basename(f).lower()] = f
    for d, names in by_folder.items():
        if "claude.md" in names and "agents.md" in names:
            c, g = texts[names["claude.md"]], texts[names["agents.md"]]
            if not re.search(r"@(\./)?agents\.md", c, re.I) and not re.search(r"@(\./)?claude\.md", g, re.I) and min(len(c), len(g)) > 300:
                alike = difflib.SequenceMatcher(None, [norm(x) for x in c.split("\n") if x.strip()], [norm(x) for x in g.split("\n") if x.strip()], autojunk=False).ratio()
                if alike > 0.5:
                    said[names["claude.md"]].append((0, "TWICE", f"{alike:.0%} of the lines also stand in AGENTS.md, and copies drift apart; keep one text and write @AGENTS.md into CLAUDE.md"))
    total = 0
    for f in notes:
        if f in links:
            print(f"\n{f}: points to {links[f]}")
            continue
        t = texts[f]
        lines = t.count("\n") + 1
        print(f"\n{f}: {lines} lines, about {tokens(t):,} tokens" + ("; long notes are followed less, so move what is rarely needed into files of its own" if lines > 300 else ""))
        for n, kind, message in sorted(said[f], key=lambda x: (x[0], x[1])):
            total += 1
            print(f"  {kind:7} {f'line {n}: ' if n else ''}{message}")
        if not said[f]:
            print("  nothing wrong found")
    everything = "\n".join(texts.values()).lower()
    top = (project.scripts.get("") or {}).get("scripts") or {}
    silent = [s for s in ("test", "lint", "build", "typecheck", "type-check") if s in top and not re.search(rf"\b(npm|pnpm|yarn|bun)\b[^\n`]*\b{re.escape(s)}\b", everything)]
    if silent and texts:
        print(f"\nnot in the notes, although package.json has it: {', '.join(silent)}")
    print(f"\n{total} thing{'s' * (total != 1)} to look at in {len(notes)} file{'s' * (len(notes) != 1)}")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
