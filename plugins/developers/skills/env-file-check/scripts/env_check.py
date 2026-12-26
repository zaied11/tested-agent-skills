#!/usr/bin/env python3
"""Compare .env, .env.example and the settings the code reads. Values are never printed.

  python env_check.py [FOLDER]
"""
import argparse
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
SKIP = {".git", "node_modules", "venv", ".venv", "build", "dist", ".dart_tool", "vendor", "__pycache__", "target", ".next", "coverage"}
N = r"([A-Z][A-Z0-9_]{1,})"
RULES = [
    ({".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte"}, rf"process\.env\.{N}\b|process\.env\[['\"]{N}['\"]\]|import\.meta\.env\.{N}\b|Deno\.env\.get\(['\"]{N}['\"]\)|Bun\.env\.{N}\b"),
    ({".py"}, rf"os\.environ(?:\.get)?[\[(]\s*['\"]{N}['\"]|os\.getenv\(\s*['\"]{N}['\"]|\benv(?:\.\w+)?\(\s*['\"]{N}['\"]|\bconfig\(\s*['\"]{N}['\"]"),
    ({".dart"}, rf"fromEnvironment\(\s*['\"]{N}['\"]|dotenv\.(?:env\[|get\(|maybeGet\()\s*['\"]{N}['\"]|Platform\.environment\[['\"]{N}['\"]\]"),
    ({".go"}, rf"os\.(?:Getenv|LookupEnv)\(\"{N}\"\)"),
    ({".php"}, rf"\benv\(\s*['\"]{N}['\"]|getenv\(\s*['\"]{N}['\"]|\$_ENV\[['\"]{N}['\"]\]"),
    ({".rb", ".erb"}, rf"ENV(?:\.fetch\(|\[)\s*['\"]{N}['\"]"),
    ({".java", ".kt", ".cs", ".rs"}, rf"(?:getenv|GetEnvironmentVariable|env::var(?:_os)?|env!)\(\s*\"{N}\""),
    ({".yml", ".yaml", ".sh", ".toml", ".conf", ".prisma"}, rf"\$\{{{N}(?::?[-?+=][^}}]*)?\}}|\$\{{\{{\s*(?:secrets|env)\.{N}\s*\}}\}}|\benv\(\"{N}\"\)"),
]
SYSTEM = {"PATH", "HOME", "USER", "SHELL", "PWD", "LANG", "TZ", "CI", "TERM", "TMPDIR", "TEMP", "TMP", "HOSTNAME", "NODE_ENV", "DEV", "PROD", "MODE", "SSR", "BASE_URL", "GITHUB_TOKEN", "OLDPWD"}
PLACEHOLDER = re.compile(r"^(change[-_ ]?me|your[-_ ].*|x{3,}|todo|fixme|replace[-_ ]?.*|<.*>|example|secret|password|placeholder|\.\.\.)$", re.I)
SECRET = re.compile(r"SECRET|TOKEN|PASSWORD|PASSWD|PRIVATE|CREDENTIAL|API_?KEY|ACCESS_KEY|DATABASE_URL|DSN", re.I)


def read(path):
    """name -> (value, line). Quotes and comments at the end are removed."""
    out, twice = {}, []
    for n, line in enumerate(path.read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1):
        m = re.match(r"\s*(?:export\s+)?([A-Za-z_][\w.]*)\s*=\s*(.*?)\s*$", line)
        if m:
            v = m[2]
            q = re.match(r"(['\"])(.*?)\1", v)
            if m[1] in out:
                twice.append(m[1])
            out[m[1]] = (q[2] if q else re.sub(r"\s+#.*$", "", v), n)
    return out, twice


def git(folder, *args):
    try:
        return subprocess.run(["git", "-C", str(folder), *args], capture_output=True, text=True)
    except OSError:
        return None


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", nargs="?", type=Path, default=Path("."))
    a = p.parse_args()
    if not a.folder.is_dir():
        sys.exit(f"error: {a.folder} is not a folder")
    envs, samples, used = [], [], {}
    for f in sorted(a.folder.rglob("*")):
        rel = f.relative_to(a.folder)
        if SKIP & set(rel.parts) or not f.is_file():
            continue
        if re.fullmatch(r"\.env(\..+)?|.+\.env", f.name):
            (samples if re.search(r"example|sample|template|dist", f.name) else envs).append(f)
            continue
        rx = next((r for kinds, r in RULES if f.suffix.lower() in kinds or (f.name == "Dockerfile" and ".sh" in kinds)), None)
        if rx and f.stat().st_size < 2_000_000:
            for m in re.finditer(rx, f.read_text(encoding="utf-8", errors="replace")):
                name = next(g for g in m.groups() if g)
                if name not in SYSTEM:
                    used.setdefault(name, f"{rel}:{m.string.count(chr(10), 0, m.start()) + 1}")
    bad, notes, have, sample = [], [], {}, {}
    for f in envs:
        rel, (values, twice) = f.relative_to(a.folder), read(f)
        have.update(values)
        r = git(f.parent, "ls-files", "--error-unmatch", f.name)
        if r and r.returncode == 0:
            bad.append(f"{rel} is tracked by git, so everyone with the repository can read it")
        elif r and git(f.parent, "check-ignore", "-q", f.name).returncode == 1 and git(f.parent, "rev-parse").returncode == 0:
            bad.append(f"{rel} is not in .gitignore and could be committed by accident")
        bad += [f"{rel}:{n}  {k} still has a placeholder value" for k, (v, n) in values.items() if PLACEHOLDER.match(v)]
        notes += [f"{rel}:{n}  {k} is empty" for k, (v, n) in values.items() if not v]
        notes += [f"{rel}  {k} is set twice; the last one counts" for k in twice]
    for f in samples:
        rel, (values, _) = f.relative_to(a.folder), read(f)
        sample.update(values)
        for k, (v, n) in values.items():
            varied = Counter(v)
            if SECRET.search(k) and len(v) >= 20 and len(varied) >= 10 and re.search(r"\d", v) and not re.search(r"localhost|example|your|change|user:pass|\$\{|127\.0\.0\.1", v, re.I):
                bad.append(f"{rel}:{n}  {k} looks like a real secret in a file meant for sharing")
    if envs:
        bad += [f"{k} is read by {where} but is in no .env file" for k, where in sorted(used.items()) if k not in have]
        bad += [f"{k} is in the example but not in .env" for k in sorted(sample) if k not in have and k not in used]
    if samples:
        notes += [f"{k} is read by {where} but is missing from the example" for k, where in sorted(used.items()) if k not in sample]
        notes += [f"{k} is in .env but not in the example" for k in sorted(have) if k not in sample and k not in used]
    if used:
        notes += [f"{k} is never read by the code found here" for k in sorted({**have, **sample}) if k not in used]
    names = lambda fs: ", ".join(str(f.relative_to(a.folder)) for f in fs) or "none"
    print(f"env files: {names(envs)}\nexamples:  {names(samples)}\nthe code reads {len(used)} settings\n")
    print("\n".join([f"PROBLEM  {x}" for x in bad] + [f"note     {x}" for x in notes]) or "Everything fits together.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
