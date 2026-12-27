#!/usr/bin/env python3
"""Stop shell commands that destroy work before an AI agent runs them.

  python guard.py --try "git push --force origin main"    what the guard says about one command
  python guard.py --install project                       for this project; or: user, for all your projects
  python guard.py --uninstall project
Without an option it is the hook: it reads the call of the tool as JSON and answers in the format of Claude Code.
Your own rules stand in .claude/guard.json of the project or your home folder: {"allow": ["rm -rf uploads/*"], "ask": [], "deny": ["git push*"]}
"""
import argparse
import fnmatch
import json
import os
import posixpath
import re
import shutil
import sys
from pathlib import Path

DENY, ASK = "deny", "ask"
MAIN = {"main", "master", "develop", "production", "prod", "release", "trunk"}
AGAIN = {"node_modules", "dist", "build", "out", ".next", ".nuxt", ".svelte-kit", ".turbo", ".cache", ".parcel-cache", ".vite", "target", "__pycache__",
         ".pytest_cache", ".mypy_cache", ".ruff_cache", ".tox", "venv", ".venv", "coverage", ".nyc_output", "htmlcov", ".gradle", ".dart_tool", "DerivedData",
         "Pods", "tmp", "temp", "bin", "obj", "storybook-static", ".angular", ".expo", ".serverless", ".aws-sam", "test-results", "playwright-report"}
AGAIN_FILES = ("*.pyc", "*.pyo", "*.log", "*.tmp", "*.swp", ".DS_Store", "*.tsbuildinfo", "*.o", "*.class", "Thumbs.db", ".coverage", "*.egg-info")
KEEP = ("*.env", ".env.*", "*.db", "*.sqlite", "*.sqlite3", "*.pem", "*.key", "*.sql", "*.dump", "*.bak", "*.kdbx", "id_rsa*", "id_ed25519*", "*.jks", "*.p12")
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish", "ash"}
RUNNERS = SHELLS | {"python", "python3", "node", "ruby", "perl", "php", "pwsh", "powershell", "iex", "invoke-expression", "bun", "deno"}
KEYWORDS = {"if", "then", "elif", "else", "do", "while", "until", "!", "{", "}", "fi", "done", "time", "coproc"}
QUOTED = str.maketrans("*?~$", "\ue001\ue002\ue003\ue004")  # inside quotes these signs have no meaning for the shell
AS_TYPED = str.maketrans("\ue001\ue002\ue003\ue004", "*?~$")
SECRET = re.compile(r"(^|/)(\.env(\.\w+)?|id_(rsa|ed25519|ecdsa)|\.netrc|\.npmrc|\.pgpass|credentials(\.json)?|\.git-credentials|[\w.-]+\.(pem|key|kdbx))$|(^|/)\.(ssh|aws|gnupg)(/|$)")


class Command:
    """One call of a program: its words, the text that flows into it, the files it writes, the command before the pipe, the commands inside."""

    def __init__(self, words=(), source=None):
        self.words, self.stdin, self.out, self.source, self.inside = list(words), "", [], source, []


def closing(s, i, first, last):
    """Where the bracket ends that was opened just before position i."""
    depth, quote = 1, ""
    while i < len(s):
        c = s[i]
        if c == "\\" and quote != "'":
            i += 1
        elif quote:
            quote = "" if c == quote else quote
        elif c in "'\"":
            quote = c
        elif c in (first, last):
            depth += 1 if c == first else -1
            if not depth:
                return i
        i += 1
    raise ValueError("a bracket is not closed")


def parse(s, escape="\\"):
    """The commands in a piece of shell, in order."""
    found, now, word, aim, docs, i = [], Command(), None, None, [], 0

    def end_word():
        nonlocal word, aim
        if word is not None:
            if aim == "out":
                now.out.append(word)
            elif aim == "text":
                now.stdin += word
            elif aim == "doc":
                docs.append((now, word))
            elif aim is None:
                now.words.append(word)
            word = aim = None

    def end(pipe=False):
        nonlocal now, aim
        end_word()
        aim = None
        if now.words or now.out:
            found.append(now)
        now = Command(source=now if pipe else None)

    def inner(a, first, last):
        b = closing(s, a, first, last)
        now.inside += parse(s[a:b], escape)
        return b + 1

    while i < len(s):
        c, two = s[i], s[i:i + 2]
        if c == escape:
            if s[i + 1:i + 2] not in ("\n", ""):
                word = (word or "") + s[i + 1].translate(QUOTED)
            i += 2
        elif c == "'":
            j = s.index("'", i + 1)
            word, i = (word or "") + s[i + 1:j].translate(QUOTED), j + 1
        elif two in ("$'", '$"') and two == "$'":
            j = i + 2
            while s[j] != "'":
                j += 2 if s[j] == "\\" else 1
            word, i = (word or "") + s[i + 2:j].replace("\\n", "\n").replace("\\'", "'").translate(QUOTED), j + 1
        elif c == '"':
            word, i = word or "", i + 1
            while s[i] != '"':
                if s[i] == escape:
                    word, i = word + (s[i + 1] if s[i + 1] in '"\\`' else s[i + 1].translate(QUOTED) if s[i + 1] == "$" else "" if s[i + 1] == "\n" else s[i:i + 2]), i + 2
                elif s[i:i + 2] == "$(":
                    word, i = word + "$(…)", inner(i + 2, "(", ")")
                elif s[i:i + 2] == "${":
                    j = closing(s, i + 2, "{", "}")
                    word, i = word + s[i:j + 1], j + 1
                elif s[i] == "`" and escape == "\\":
                    j = s.index("`", i + 1)
                    now.inside += parse(s[i + 1:j])
                    word, i = word + "$(…)", j + 1
                else:
                    word, i = word + (s[i] if s[i] == "$" else s[i].translate(QUOTED)), i + 1
            i += 1
        elif s[i:i + 3] == "$((":
            i, word = closing(s, closing(s, i + 3, "(", ")") + 1, "(", ")") + 1, (word or "") + "0"
        elif two in ("$(", "<(", ">("):
            word, i = (word or "") + ("$(…)" if c == "$" else "<(…)"), inner(i + 2, "(", ")")
        elif c == "`" and escape == "\\":
            j = s.index("`", i + 1)
            now.inside += parse(s[i + 1:j])
            word, i = (word or "") + "$(…)", j + 1
        elif two == "${":
            j = closing(s, i + 2, "{", "}")
            word, i = (word or "") + s[i:j + 1], j + 1
        elif c == "#" and word is None:
            i = (s + "\n").index("\n", i)
        elif c in "<>" or two == "&>":
            if word is not None and word.isdigit():
                word = None
            end_word()
            m = re.compile(r"<<<|<<-?|&?>>?\|?|>&|<>?").match(s, i)
            aim = {"<<<": "text", "<<": "doc", "<<-": "doc", "<": "in", "<>": "in"}.get(m[0], "out")
            i = m.end()
            if s[i:i + 1] == "&":  # 2>&1
                i, aim = re.compile(r"&[\d-]*").match(s, i).end(), None
        elif c == "\n":
            waiting, i = docs + ([(now, word)] if aim == "doc" and word is not None else []), i + 1
            end()
            for owner, mark in waiting:
                m = re.compile(rf"(.*?)^\t*{re.escape(mark.translate(AS_TYPED))}[ \t]*$\n?", re.S | re.M).match(s, i)
                owner.stdin, i = owner.stdin + (m[1] if m else s[i:]), m.end() if m else len(s)
            docs.clear()
        elif c in ";&|()":
            if c == "(" and word is not None and re.fullmatch(r"\w*=", word):  # a list: files=(a b)
                i, word = closing(s, i + 1, "(", ")") + 1, word + "(…)"
                continue
            if c == "(" and escape == "`" and now.words:  # a bracket in PowerShell that holds a command
                word, i = (word or "") + "$(…)", inner(i + 1, "(", ")")
                continue
            pipe = c == "|" and two != "||"
            end(pipe)
            i += 2 if two in ("&&", "||", ";;", "|&") else 1
        elif c in " \t\r":
            end_word()
            i += 1
        else:
            word, i = (word or "") + c, i + 1
    end()
    return found


def split(words, takes=()):
    """(options, other words): -rf counts as -r and -f. The words in takes are options that a value follows."""
    options, rest, i = [], [], 0
    while i < len(words):
        w = words[i]
        if w == "--":
            rest += words[i + 1:]
            break
        if w.startswith("--"):
            options.append(w.split("=")[0])
        elif w.startswith("-") and len(w) > 1:
            options += [w] if w in takes else [f"-{c}" for c in w[1:]]
        else:
            rest.append(w)
        i += 2 if w in takes else 1
    return options, rest


def on(options, *names):
    """Whether one of the options is there, also shortened as in --har for --hard."""
    return any(o in names or len(o) > 4 and o[:2] == "--" and any(n.startswith(o) for n in names) for o in options)


class Guard:
    def __init__(self, at="", home="", own=None):
        self.at = (at or os.getcwd()).replace("\\", "/")
        self.home = (home or str(Path.home())).replace("\\", "/")
        self.own, self.known, self.said = own or {}, {}, []

    # ---- what a command line contains

    def check(self, text, powershell=False):
        """[(level, command, why, what to do instead)] for a whole command line."""
        if re.search(r":\s*\(\)\s*\{\s*:\s*\|\s*:", text):
            self.said.append((DENY, text.strip(), "starts copies of itself until the computer stops", ""))
        try:
            self.all(parse(text, "`" if powershell else "\\"))
        except (ValueError, IndexError):  # not shell that can be read: look at the words alone
            for m in re.finditer(r"\bgit\b[^\n;|&]*?\b(reset\s+--hard|clean\s+-\w*f|push|checkout\s+(--\s|\.)|stash\s+(clear|drop))|\brm\s+-\w*[rf]|\b(DROP|TRUNCATE)\s+(TABLE|DATABASE)\b", text):
                self.said.append((ASK, m[0], "the command could not be read completely and contains this", "write it in a simpler way"))
        best = {}
        for x in self.said:
            if x[1] not in best or x[0] == DENY != best[x[1]][0]:
                best[x[1]] = x
        return sorted(best.values(), key=lambda x: x[0] != DENY)

    def all(self, commands):
        for c in commands:
            self.all(c.inside)
            self.one(c)

    def one(self, c, words=None):
        w = [x for word in (c.words if words is None else words) for x in self.values(word)]
        while w and (w[0] in KEYWORDS or re.match(r"[A-Za-z_]\w*\+?=", w[0])):
            if "=" in w[0]:
                name, value = w[0].split("=", 1)
                if len(w) == 1 or w[1:] and re.match(r"[A-Za-z_]\w*=", w[1]):
                    self.known[name.rstrip("+")] = [value]
            w.pop(0)
        for target in c.out:
            for t in self.values(target):
                if re.match(r"/dev/(sd|nvme|disk|hd|vd|mmcblk)", t):
                    self.say(DENY, c, "writes over a whole disk")
                self.own_files(c, t)
        if not w:
            return
        if w[0] in ("export", "local", "declare", "readonly", "set") and len(w) > 1:
            return self.one(c, w[1:]) if "=" in w[1] else None
        if w[0] == "for" and "in" in w[2:3]:
            self.known[w[1]] = w[3:] or ["$(…)"]
            return
        name, args = re.sub(r"\.(exe|cmd|bat)$", "", w[0].replace("\\", "/").rsplit("/", 1)[-1].lower()), w[1:]
        if name in ("sudo", "doas", "env", "nohup", "nice", "ionice", "timeout", "command", "builtin", "exec", "stdbuf", "setsid", "caffeinate", "xargs", "watch",
                    "npx", "bunx", "pnpx", "uvx", "start-process"):
            takes = {"sudo": "-u -g -h -p -C -T -U -r -t".split(), "nice": ["-n"], "ionice": ["-c", "-n", "-p"], "env": ["-u", "-C", "-S"], "xargs": "-I -n -P -L -d -E -s -a".split(),
                     "stdbuf": ["-i", "-o", "-e"], "timeout": ["-s", "-k"], "npx": ["-p", "--package"], "watch": ["-n"]}.get(name, [])
            i = 0
            while i < len(args) and args[i].startswith("-"):
                i += 2 if args[i] in takes else 1
            rest = args[i + (name == "timeout"):]
            return self.one(c, rest + (["$(…)"] if name == "xargs" and rest and rest[0] in ("rm", "/bin/rm", "unlink") else [])) if rest else None
        if name in ("pnpm", "yarn", "bun", "poetry", "uv", "pipenv", "bundle", "rye", "pdm", "hatch", "dotenv", "corepack") and args:
            if args[0] in ("exec", "run", "dlx", "x", "--") and len(args) > 1:
                args = args[1:]
            if args[0] in ("prisma", "drizzle-kit", "rails", "rake", "knex", "sequelize", "typeorm", "alembic", "python", "supabase", "wrangler", "vercel"):
                return self.one(c, args)
        if name in SHELLS or name == "eval" or name in ("pwsh", "powershell", "cmd"):
            i = next((i for i, a in enumerate(args) if re.fullmatch(r"-\w*c\w*|-command|/c|/k", a.lower())), -1 if name == "eval" else None)
            if i is not None and args[i + 1:]:
                self.all(parse(" ".join(args[i + 1:] if name in ("eval", "pwsh", "powershell", "cmd") else args[i + 1:i + 2]).translate(AS_TYPED),
                               "`" if name in ("pwsh", "powershell") else "^" if name == "cmd" else "\\"))
            elif c.stdin:
                self.all(parse(c.stdin))
        if name == "ssh" and len(split(args, ("-i", "-p", "-l", "-o", "-F", "-J", "-L", "-R"))[1]) > 1:
            far = Guard("/remote", "/home/remote", self.own)
            self.said += [(a, f"ssh … {b}", d, e) for a, b, d, e in far.check(" ".join(split(args, ("-i", "-p", "-l", "-o", "-F", "-J", "-L", "-R"))[1][1:]))]
        self.rules(c, name, args)

    def values(self, word):
        """The word with the variables that were set earlier in the same line, or with the default in ${NAME:-default}."""
        m = re.search(r"\$(?:\{(\w+)(?::?([-=?+])([^}]*))?\}|(\w+))", word)
        known = self.known.get(m[1] or m[4]) if m else None
        if m and known is None and m[2] and m[2] in "-=":
            known = [m[3]]
        if not known:
            return [word]
        return [x for v in known[:50] for x in ([word[:m.start()] + v + word[m.end():]] if "$" in v else self.values(word[:m.start()] + v + word[m.end():]))]

    def say(self, level, c, why, instead=""):
        text = " ".join(c.words if isinstance(c, Command) else c).translate(AS_TYPED)
        for wanted in ("allow", "deny", "ask"):
            if any(fnmatch.fnmatchcase(text, p) for p in self.own.get(wanted, [])):
                if wanted == "allow":  # the user knows this command
                    return
                level = wanted
                break
        self.said.append((level, text if len(text) < 200 else text[:200] + "…", why.translate(AS_TYPED), instead))

    # ---- where a path points

    def place(self, path):
        """all: the disk, the home folder, the project or what is above it. unknown: starts with an unset variable. Then git, outside, temp, again, inside."""
        p = path.replace("\\", "/") if re.match(r"[A-Za-z]:|.*\\", path) else path
        p = re.sub(r"^(~(?=/|$)|\$\{?HOME\}?|\$env:USERPROFILE|%USERPROFILE%|\$env:HOME)", lambda m: self.home, p, flags=re.I)
        p = re.sub(r"^(\$\{?PWD\}?|\$\(…\)(?=/\.\.))", lambda m: self.at, p)
        p = re.sub(r"^\$\{?(TMPDIR|TEMP|TMP|RUNNER_TEMP)\}?", "/tmp", p)
        if re.match(r"\$\{\w+:?\?", p):
            return "inside"
        if re.match(r"\$|%\w+%", p):
            return "unknown"
        glob = posixpath.basename(p)
        whole = re.fullmatch(r"\*+|\.\*|\{,\.\}\*|\.\[.*", glob) is not None
        p = posixpath.dirname(p) or "." if whole else p
        absolute = p.startswith("/") or re.match(r"[A-Za-z]:", p)
        full = posixpath.normpath(p if absolute else posixpath.join(self.at, p))
        full = re.sub(r"/?\$.*", "", full) or "/"
        low, at, home = full.rstrip("/").lower(), self.at.rstrip("/").lower(), self.home.rstrip("/").lower()
        if low in ("", at) or (at + "/").startswith(low + "/") or (home + "/").startswith(low + "/") or re.fullmatch(r"[a-z]:|//?", low):
            return "all"
        if re.fullmatch(r"(/private)?/(etc|usr|var|bin|sbin|lib|opt|boot|dev|home|users|root|system|library|applications|mnt|volumes|srv|proc|sys|data)(/(lib|local|log|bin))?|[a-z]:/(windows|users|program files.*)(/system32)?", low):
            return "all"
        parts = full.split("/")
        if ".git" in parts:
            return "git"
        if re.match(r"(/private)?(/var)?/tmp/|/var/folders/|.*/appdata/local/temp/|/dev/(null|stdout|stderr)", low + "/"):
            return "temp"
        if not low.startswith(at + "/"):
            return "outside"
        inner = full[len(self.at.rstrip("/")) + 1:].split("/")
        if AGAIN & set(inner) or any(fnmatch.fnmatch(inner[-1], x) for x in AGAIN_FILES) or any(fnmatch.fnmatch(posixpath.basename(path), x) for x in AGAIN_FILES):
            return "again"
        return "inside"

    def own_files(self, c, path):
        if re.search(r"(^|/)\.claude/(settings(\.local)?\.json|guard\.json|hooks(/|$))", path.replace("\\", "/")):
            self.say(ASK, c, "changes the settings that keep the agent safe, this guard among them")

    # ---- the rules

    def rules(self, c, name, args):
        options, rest = split(args)
        low = [a.lower() for a in args]
        for level in (DENY, ASK):
            if any(fnmatch.fnmatchcase(" ".join([name, *args]).translate(AS_TYPED), p) for p in self.own.get(level, [])):
                self.say(level, [name, *args], "a rule of the user in guard.json")
                break
        if name in ("rm", "unlink", "shred", "srm", "del", "erase", "rd", "rmdir", "ri", "remove-item", "trash"):
            self.delete(c, name, args)
        elif name == "git":
            self.git(c, args)
        elif name == "find":
            self.find(c, args)
        elif name in ("mv", "cp", "tee", "sed", "ln", "chmod", "truncate", "install", "move-item", "copy-item", "set-content"):
            for a in rest:
                self.own_files(c, a)
        if name == "mv" and rest and rest[-1] == "/dev/null":
            self.say(DENY, c, "moving a file to /dev/null deletes it")
        if name == "dd" and any(re.match(r"of=/dev/(?!null|zero|stdout)", a) for a in args) or re.match(r"mkfs|wipefs$|format-volume$|clear-disk$|remove-partition$", name) \
                or name == "diskutil" and low[:1] and re.match("erase|partition", low[0]) or name == "format" and rest and re.match("[a-z]:", low[0]):
            self.say(DENY, c, "erases a disk")
        if name in ("chmod", "chown", "chgrp") and on(options, "-R", "--recursive"):
            if any(self.place(x) in ("all", "unknown") for x in rest[1:]) and not all(x in (".", "./") for x in rest[1:]):
                self.say(DENY, c, "changes the rights of a whole disk, home folder or system folder")
            elif name == "chmod" and rest and re.fullmatch(r"0?777|a\+rwx|ugo\+rwx", rest[0]):
                self.say(ASK, c, "lets everybody change these files", "give only the rights that are needed, such as u+rwX")
        if name == "crontab" and "-r" in args:
            self.say(DENY, c, "deletes all timed jobs of the user", "crontab -l > jobs.txt keeps a copy; then remove one line")
        if name in ("shutdown", "reboot", "halt", "poweroff", "stop-computer", "restart-computer") or name == "init" and args[:1] in (["0"], ["6"]):
            self.say(ASK, c, "turns the computer off or restarts it")
        if name == "kill" and "-1" in args[1:]:
            self.say(DENY, c, "stops every program of the user")
        if name == "rsync" and any(o.startswith("--del") for o in options) and not on(options, "-n", "--dry-run"):
            self.say(ASK, c, "deletes files at the target that the source does not have", "run it with --dry-run first and read the list")
        self.internet(c, name, args)
        self.databases(c, name, args, low, options, rest)
        self.services(c, name, args, low, options, rest)

    def delete(self, c, name, args):
        windows = name in ("del", "erase", "rd", "ri", "remove-item") or any(re.match(r"-(rec|r$|fo)", a.lower()) for a in args)
        args = [a for a in args if not re.fullmatch(r"/[a-z]", a.lower())] if name in ("del", "erase", "rd", "rmdir") else args
        options, rest = split(args)
        if windows:
            deep = any(re.match(r"-r|/s", a.lower()) for a in c.words[1:]) or name == "rd"
            rest = [x for a in args if not a.startswith("-") for x in a.split(",") if x]
        else:
            deep = on(options, "-r", "-R", "--recursive")
        if name in ("trash", "rmdir") and not (windows or "/s" in [a.lower() for a in c.words]):
            return
        if name in ("shred", "srm"):
            return self.say(DENY, c, "deletes files so that nothing can bring them back")
        for t in rest:
            self.own_files(c, t)
            where = self.place(t)
            if t == "$(…)" or where == "unknown" and not deep:
                self.say(ASK, c, "deletes files that are only known when it runs", "print the list first and read it")
            elif where == "all":
                self.say(DENY, c, f"{t} is the whole disk, a system folder, the home folder or the whole project", "name the one folder that is meant")
            elif where == "unknown":
                self.say(DENY, c, f"if the variable in {t} is empty, this deletes from the top of the disk", "write ${NAME:?} so that it stops when the variable is empty")
            elif where == "git":
                self.say(DENY, c, ".git holds the whole history and all changes that were never pushed")
            elif where == "outside":
                self.say(DENY if deep else ASK, c, f"{t} is outside this project", "ask the user to delete it")
            elif where == "inside" and (deep or "*" in t or any(fnmatch.fnmatch(posixpath.basename(t), k) for k in KEEP)):
                self.say(ASK, c, f"deletes {t} for good; files that git does not know cannot come back", "git status shows them; or move the folder to a backup name")

    def find(self, c, args):
        starts = []
        for a in args:
            if a.startswith("-") or a in ("(", "!"):
                break
            starts.append(a)
        run = [args[i + 1:] for i, a in enumerate(args) if a in ("-exec", "-execdir", "-ok")]
        kills = "-delete" in args or any(r and r[0].rsplit("/", 1)[-1] in ("rm", "unlink", "shred") for r in run)
        for r in run:
            if not kills and r:
                self.one(Command(c.words), [x for x in r if x not in ("{}", "+", ";")])
        if kills:
            names = [args[i + 1] for i, a in enumerate(args[:-1]) if a in ("-name", "-iname", "-path")]
            names = [n.translate(AS_TYPED) for n in names]
            where = {self.place(s) if s not in (".", "./") else "inside" for s in starts or ["."]}
            if where & {"all", "unknown", "outside", "git"}:
                self.say(DENY, c, "deletes files outside this project" if "outside" in where else "deletes across a whole disk, home folder or system folder", "run it without the deletion and read the list")
            elif not names or not all(n.strip("*/") in AGAIN or n in AGAIN_FILES for n in names):
                if where != {"temp"} and where != {"again"}:
                    self.say(ASK, c, "deletes every file that matches", "run it without the deletion and read the list")

    def branch(self, at):
        for folder in [Path(at), *Path(at).parents]:
            try:
                return (folder / ".git" / "HEAD").read_text().strip().split("refs/heads/")[-1]
            except OSError:
                continue
        return ""

    def git(self, c, args):
        args, at = list(args), self.at
        while args and args[0].startswith("-"):
            o = args.pop(0)
            if o in ("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env") and args:
                v = args.pop(0)
                at = posixpath.join(at, v) if o == "-C" else at
        if not args:
            return
        sub = args[0]
        o, rest = split(args[1:], {"push": ("-o", "--push-option", "--repo"), "commit": ("-m", "-F", "-C", "-c", "-t"), "clean": ("-e",), "checkout": ("-b", "-B"),
                                   "switch": ("-c", "-C"), "restore": ("-s",), "tag": ("-m", "-F", "-u")}.get(sub, ()))
        if on(o, "--help", "-h") or sub in ("push", "clean", "rm", "commit") and on(o, "--dry-run") or sub in ("push", "clean", "rm") and "-n" in o:
            return
        after = args[args.index("--") + 1:] if "--" in args else []
        stash = "git stash -u keeps the changes; git stash pop brings them back"
        if sub == "push":
            refs = [r.lstrip("+").split(":")[-1].replace("refs/heads/", "") for r in rest[1:]] or [self.branch(at)]
            main = bool(MAIN & set(refs)) or any(r.startswith("release") for r in refs)
            if on(o, "--mirror", "--prune"):
                self.say(DENY, c, "deletes every branch on the server that is not here")
            elif on(o, "--force", "-f") or any(r.startswith("+") for r in rest):
                self.say(DENY if main else ASK, c, "replaces the history on the server; commits of other people can be lost", "git push --force-with-lease, or a new commit with git revert")
            elif on(o, "--force-with-lease", "--force-if-includes"):
                self.say(ASK, c, "replaces the history on the server")
            elif on(o, "--delete", "-d") or any(r.startswith(":") for r in rest[1:]):
                self.say(DENY if main else ASK, c, "deletes a branch or tag on the server")
            else:
                self.say(ASK, c, "publishes the commits" + (" without the checks of the hooks" if on(o, "--no-verify") else ""))
        elif sub == "commit" and on(o, "--no-verify", "-n"):
            self.say(ASK, c, "skips the checks that run before a commit", "read why the check fails and correct that")
        elif sub == "reset":
            if on(o, "--hard"):
                self.say(DENY, c, "throws away every change that is not committed", stash + "; git reset --keep refuses to lose changes")
            elif on(o, "--merge"):
                self.say(ASK, c, "throws away what is staged", stash)
        elif sub == "checkout":
            paths = after or [r for r in rest if r not in ("HEAD",) and (r in (".", "./", ":/", "*") or os.path.exists(os.path.join(at, r)) and not (Path(at) / ".git" / "refs" / "heads" / r).exists())]
            if on(o, "-f", "--force"):
                self.say(DENY, c, "throws away every change that is not committed", stash)
            elif paths and not on(o, "-p", "--patch", "-b", "-B", "--orphan", "--track", "-t"):
                self.say(DENY, c, "replaces files; their changes that are not committed are lost", stash)
            elif "-B" in o:
                self.say(ASK, c, "moves a branch that may exist to another commit", "git checkout -b refuses when the branch exists")
        elif sub == "restore" and not on(o, "-p", "--patch") and (on(o, "-W", "--worktree") or not on(o, "-S", "--staged")):
            self.say(DENY, c, "replaces files; their changes that are not committed are lost", stash)
        elif sub == "switch" and on(o, "-f", "--force", "--discard-changes"):
            self.say(DENY, c, "throws away every change that is not committed", stash)
        elif sub == "switch" and on(o, "-C", "--force-create"):
            self.say(ASK, c, "moves a branch that may exist to another commit", "git switch -c refuses when the branch exists")
        elif sub == "clean" and on(o, "-f", "--force") and not on(o, "-i", "--interactive"):
            self.say(DENY, c, "deletes files that git does not know; nothing brings them back" + (", ignored ones such as .env too" if on(o, "-x", "-X") else ""), "git clean -nd shows the list; git stash -u keeps the files")
        elif sub == "branch" and (on(o, "-D", "-M", "-C") or on(o, "-f", "--force")):
            self.say(ASK, c, "deletes or moves a branch although its commits are not merged", "git branch -d refuses when commits would be lost")
        elif sub == "stash" and rest[:1] in (["clear"], ["drop"]):
            self.say(DENY if rest[0] == "clear" else ASK, c, "deletes changes that were put aside", "git stash list and git stash show -p show what is in them")
        elif sub == "reflog" and rest[:1] in (["expire"], ["delete"]) or sub in ("gc", "prune") and (sub == "prune" or any(re.match(r"--prune=(now|all)", a) for a in args)):
            self.say(DENY if sub == "reflog" else ASK, c, "deletes the commits that could still be brought back after a mistake")
        elif sub in ("filter-branch", "filter-repo"):
            self.say(ASK, c, "writes the whole history again", "work on a fresh clone")
        elif sub == "update-ref" and on(o, "-d") or sub == "tag" and on(o, "-d", "--delete"):
            self.say(ASK, c, "deletes a branch or tag")
        elif sub == "worktree" and rest[:1] == ["remove"] and on(o, "-f", "--force"):
            self.say(DENY, c, "deletes a working folder with changes that are not committed", "leave out --force; git then refuses if something would be lost")
        elif sub == "rm" and on(o, "-f", "--force") and not on(o, "--cached"):
            self.say(ASK, c, "deletes files with changes that are not committed", "leave out -f; git then refuses if something would be lost")
        elif sub in ("read-tree", "checkout-index") and (on(o, "--reset") or on(o, "-f", "--force")):
            self.say(DENY, c, "replaces files; their changes that are not committed are lost", stash)

    def internet(self, c, name, args):
        before, chain = c.source, [c]
        while before:
            chain.append(before)
            before = before.source
        loads = lambda x: any(re.fullmatch(r"(.*/)?(curl|wget|iwr|irm|invoke-webrequest|invoke-restmethod|fetch)", w.lower()) for w in x.words[:4])
        reads = "-s" in args or not [a for a in args if not a.startswith("-") or a == "-c"] if name in SHELLS else name in ("iex", "invoke-expression") or args in ([], ["-"])
        if name in RUNNERS and (any(map(loads, chain[1:])) and reads or any(map(loads, c.inside)) and (name in SHELLS or reads)):
            self.say(ASK, chain[-1].words + ["|"] + c.words if len(chain) > 1 else c, "runs a program from the internet that nobody has read", "save it to a file, read it, then run it")
        sends = re.search(r"(^| )(-d|--data\S*|-F|--form\S*|-T|--upload-file|--post-file\S*|-X|--json)", " ".join(args)) if name in ("curl", "wget") else name in ("nc", "ncat", "netcat", "scp", "ftp", "rclone")
        if sends:
            words = [re.split(r"[@=]", w)[-1] for x in chain for w in x.words[1:]] + [w for x in chain for w in x.out]
            secret = next((w for w in words if SECRET.search(w)), None)
            if secret:
                self.say(DENY, c, f"sends {secret} to another computer; it holds secrets")

    def databases(self, c, name, args, low, options, rest):
        text = " ".join(low)
        if name in ("psql", "mysql", "mariadb", "sqlite3", "duckdb", "sqlcmd", "clickhouse-client", "clickhouse", "cockroach", "usql", "pgcli", "mycli", "bq", "snowsql", "turso", "wrangler", "supabase", "prisma"):
            sql = "\n".join([*args, c.stdin, *(" ".join(c.source.words[1:]) if c.source and c.source.words[:1] in (["echo"], ["printf"], ["cat"]) else "",), c.source.stdin if c.source else ""])
            sql = re.sub(r"--[^\n]*|/\*.*?\*/", " ", re.sub(r"'(?:''|[^'])*'", "''", sql.translate(AS_TYPED)), flags=re.S)
            trial = ":memory:" in text
            near = re.search(r"localhost|127\.0\.0\.1|[_/-]test\b|\btest_|/tmp/", text)
            for pattern, why in ((r"\bdrop\s+(database|schema|table|owned)\b", "deletes tables with their data"), (r"\btruncate\b", "empties a table"),
                                 (r"\bdelete\s+from\s+[^\s;]+\s*(;|$|\"|\)|\n)(?!\s*where)", "deletes every row: there is no WHERE"),
                                 (r"\bupdate\s+[^\s;]+\s+set\s+(?:(?!\bwhere\b)[^;])*(;|$)", "changes every row: there is no WHERE")):
                if not trial and re.search(pattern, sql, re.I):
                    self.say(ASK if near else DENY, c, why, "make a backup first; in a transaction (BEGIN) you can look at the result before COMMIT")
                    break
        if name == "dropdb" or name == "mysqladmin" and "drop" in low:
            self.say(DENY, c, "deletes a whole database")
        if name in ("redis-cli", "valkey-cli") and re.search(r"\bflush(all|db)\b", text):
            self.say(DENY, c, "empties the whole Redis database")
        if name in ("mongo", "mongosh") and re.search(r"dropdatabase\(|\.drop\(\)|deletemany\(\s*(\{\s*\})?\s*\)|\.remove\(\s*\{\s*\}", " ".join(args).lower()):
            self.say(DENY, c, "deletes a collection or database")
        tool = f"{name} {text}"
        if re.match(r"(node_modules/\.bin/)?prisma (migrate reset|db push .*(--force-reset|--accept-data-loss))|prisma db push --(force-reset|accept-data-loss)|(bin/)?(rails|rake) .*db:(drop|reset|purge|schema:load|migrate:reset)|php artisan (migrate:(fresh|refresh|reset)|db:wipe)"
                    r"|python3? \S*manage\.py (flush|reset_db|sqlflush)|\S*manage\.py (flush|reset_db)|alembic downgrade base|sequelize db:(drop|migrate:undo:all)|sequelize-cli db:(drop|migrate:undo:all)|knex migrate:rollback --all|typeorm .*schema:drop"
                    r"|drizzle-kit (drop|push .*--force)|supabase db reset|mix ecto\.(drop|reset)|dotnet ef database drop|flyway .*\bclean\b|liquibase .*drop-?all|heroku pg:reset|firebase firestore:delete .*--all-collections", tool):
            self.say(DENY, c, "empties or deletes the database", "make a backup, check which database the settings point to, and let the user run it")
        if name in ("npm", "pnpm", "yarn", "bun", "make", "just", "task") and any(re.search(r"(^|[:_-])(reset|drop|wipe|nuke|purge)([:_-]|$)", a) and re.search(r"db|data|prisma|migrat", a) for a in low):
            self.say(ASK, c, "by its name this script empties a database", "read what the script does first")

    def services(self, c, name, args, low, options, rest):
        text = " ".join(low)
        dry = on(options, "--dry-run") or "--dry-run" in text
        if name in ("terraform", "tofu", "terragrunt", "pulumi", "cdk", "sst"):
            only_looks = next((a for a in low if not a.startswith("-")), "") == "plan" or "--preview-only" in low
            if not only_looks and ("destroy" in low or "-destroy" in low or name == "sst" and "remove" in low):
                self.say(DENY, c, "deletes the running servers and databases it manages", "plan -destroy shows the list")
            elif any(a in ("-auto-approve", "--auto-approve", "--yes", "-y", "--skip-preview") for a in low) and re.search(r"\b(apply|up|deploy)\b", text):
                self.say(ASK, c, "changes running servers without showing the plan", "read the plan first")
            elif re.match(r"state (rm|push)", text):
                self.say(ASK, c, "changes the record of what exists")
        if name in ("kubectl", "oc", "k") and "delete" in low and not dry:
            wide = re.search(r"\b(ns|namespaces?|pvc?|persistentvolumes?|persistentvolumeclaims?|crds?|nodes?)\b", text) or on(options, "--all", "-A", "--all-namespaces")
            self.say(DENY if wide else ASK, c, "deletes " + ("a whole part of the cluster, with its data" if wide else "something that runs in the cluster"))
        if name == "helm" and set(low[:1]) & {"uninstall", "delete"} and not dry:
            self.say(ASK, c, "removes an application from the cluster")
        if name == "aws" and not dry and (re.match(r"s3 (rb|rm\b.*--recursive|sync\b.*--delete)", text) or re.search(r"\b(delete|terminate|purge|deregister)-", text)):
            hard = re.match(r"s3 (rb|rm)", text) or re.search(r"delete-(db|bucket|table|stack|cluster|volume|snapshot|user-pool)|terminate-", text)
            self.say(DENY if hard else ASK, c, "deletes something in the cloud")
        if name in ("gcloud", "az", "gsutil", "doctl", "hcloud", "linode-cli", "scw", "ibmcloud") and re.search(r"\b(delete|rm|rb|remove|destroy)\b", text):
            self.say(DENY if re.search(r"projects? delete|group delete|sql .*delete|rm .*-r|rb |storage .*delete|disks? delete|database", text) else ASK, c, "deletes something in the cloud")
        if name in ("docker", "podman", "docker-compose", "nerdctl"):
            down = "down" in low and on(options, "-v", "--volumes")
            if down or re.match(r"volume (rm|remove|prune)", text) or re.match(r"system prune", text) and on(options, "--volumes"):
                self.say(DENY, c, "deletes the volumes; the data of local databases is in them", "leave out -v or --volumes")
            elif re.match(r"system prune", text) or re.match(r"(image|builder|container) prune", text) and on(options, "-a", "--all"):
                self.say(ASK, c, "deletes containers and images of all projects")
            elif low[:1] == ["push"]:
                self.say(ASK, c, "publishes an image")
        if name == "gh" and not dry:
            if re.match(r"repo (delete|archive)|repo edit .*--visibility", text):
                self.say(DENY if "delete" in low else ASK, c, "deletes the repository or changes who can see it")
            elif re.match(r"\w+ delete\b|pr merge|release (create|delete)|api .*(-x|--method)[ =]?(delete|put|patch|post)", text):
                self.say(ASK, c, "changes something on GitHub")
        if name in ("npm", "pnpm", "yarn", "bun", "cargo", "twine", "gem", "poetry", "uv", "flutter", "dart", "vsce", "pod", "mvn", "gradle", "dotnet") and not dry:
            if re.match(r"(publish|unpublish|deprecate|upload|push|yank|pub publish|trunk push|nuget push|npm publish|deploy)\b", text) or name == "mvn" and "deploy" in low:
                self.say(ASK, c, "publishes a package; a version cannot be taken back")
        if re.match(r"(vercel|now) (rm|remove|project rm)|netlify sites:delete|fly(ctl)? (apps|volumes?|machines?) destroy|fly(ctl)? destroy|railway (down|delete)|heroku (apps:)?destroy|wrangler (delete|d1 delete|r2 bucket delete|kv .*delete)|supabase (projects|branches) delete|firebase (projects|hosting):(delete|disable)|render .*delete",
                    f"{name} {text}"):
            self.say(DENY, c, "deletes a running service or its data")


def settings_of(at):
    """The user's own rules: of the project first, then of the home folder."""
    found = {}
    for folder in [Path.home(), *reversed([Path(at), *Path(at).parents])]:
        try:
            more = json.loads((folder / ".claude" / "guard.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for k in ("allow", "ask", "deny"):
            found[k] = [*more.get(k, []), *found.get(k, [])]
    return found


def hook():
    """Answer one call of a tool."""
    try:
        call = json.load(sys.stdin)
        given, at = call.get("tool_input") or {}, call.get("cwd") or os.getcwd()
        g = Guard(at, own=settings_of(at))
        if given.get("file_path"):
            g.own_files([str(call.get("tool_name")), given["file_path"]], given["file_path"])
            said = g.said
        else:
            said = g.check(str(given.get("command") or ""), call.get("tool_name") == "PowerShell")
    except Exception as e:  # a guard that breaks must not open the door
        said = [(ASK, "", f"the guard could not read this command ({type(e).__name__})", "")]
    if said:
        text = "\n".join(f"{x[1]}: {x[2]}." + (f" Instead: {x[3]}." if x[3] else "") for x in said[:5])
        level = DENY if any(x[0] == DENY for x in said) else ASK
        if level == DENY:
            text += "\nThis is a rule of the user. Do not look for a way around it; if it is really needed, ask the user to run it."
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": level, "permissionDecisionReason": text}}, ensure_ascii=False))


def install(scope, away=False):
    """Copy this file to the hooks and name it in the settings, or take both away."""
    base = (Path.cwd() if scope == "project" else Path.home()) / ".claude"
    place, settings = base / "hooks" / "guard.py", base / "settings.json"
    try:
        old = settings.read_text(encoding="utf-8") if settings.exists() else ""
        data = json.loads(old) if old.strip() else {}
        groups = data.setdefault("hooks", {}).setdefault("PreToolUse", [])
    except (ValueError, AttributeError):
        sys.exit(f"error: {settings} is not valid JSON; correct it first")
    data["hooks"]["PreToolUse"] = groups = [g for g in groups if not any("hooks/guard.py" in str(h.get("command", "")) for h in g.get("hooks", []))]
    if not away:
        place.parent.mkdir(parents=True, exist_ok=True)
        if Path(__file__).resolve() != place.resolve():
            shutil.copyfile(__file__, place)
        path = f'"{place.as_posix()}"' if scope == "user" or os.name == "nt" else '"$CLAUDE_PROJECT_DIR"/.claude/hooks/guard.py'
        groups.append({"matcher": "Bash|PowerShell|Edit|Write|NotebookEdit", "hooks": [{"type": "command", "command": f"{'python' if os.name == 'nt' else 'python3'} {path}", "timeout": 20}]})
    elif not groups:
        del data["hooks"]["PreToolUse"]
        if not data["hooks"]:
            del data["hooks"]
    kept = settings.with_name("settings.before-guard.json")
    if old and not away and "hooks/guard.py" not in old:
        kept.write_text(old, encoding="utf-8")
    settings.parent.mkdir(parents=True, exist_ok=True)
    settings.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if away and place.exists():
        place.unlink()
    print(f"the guard is {'removed from' if away else 'in'} {settings}" + (f"; the settings from before are in {kept}" if kept.exists() else ""))
    print("start a new session of the agent" + ("" if away else ", then ask it to run: git push --delete origin a-branch-that-does-not-exist"))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--try", dest="text", metavar="COMMAND", help="only say what the guard thinks of this command; nothing is run")
    p.add_argument("--powershell", action="store_true", help="the command is PowerShell")
    p.add_argument("--install", choices=["project", "user"])
    p.add_argument("--uninstall", choices=["project", "user"])
    a = p.parse_args()
    if a.install or a.uninstall:
        return install(a.install or a.uninstall, bool(a.uninstall))
    if a.text is None:
        return hook()
    said = Guard(own=settings_of(os.getcwd())).check(a.text, a.powershell)
    for level, text, why, instead in said:
        print(f"{level.upper():5} {text}\n      {why}" + (f"\n      instead: {instead}" if instead else ""))
    if not said:
        print("fine: nothing here destroys work or publishes something")
    sys.exit(1 if said else 0)


if __name__ == "__main__":
    for s in (sys.stdin, sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    main()
