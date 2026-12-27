#!/usr/bin/env python3
"""Show what an agent skill can do before it is installed. The skill is only read, never run.

  python skill_check.py FOLDER_OR_ZIP                       one skill, or a folder with many
  python skill_check.py FOLDER_OR_ZIP --save checked.json   remember what was checked
  python skill_check.py FOLDER_OR_ZIP --since checked.json  after an update: only what is new
"""
import argparse
import hashlib
import io
import json
import posixpath
import re
import sys
import zipfile
import zlib
from collections import Counter, defaultdict
from pathlib import Path

STOP, LOOK, LIMIT = "STOP", "LOOK", 8_000_000
PROSE = {".md", ".mdx", ".markdown", ".txt", ".rst", ".html", ".htm", ""}
CODE = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".sh", ".bash", ".zsh", ".fish", ".ps1", ".psm1", ".bat", ".cmd", ".rb", ".pl", ".php", ".go", ".rs", ".lua", ".swift",
        ".applescript", ".command", ".vbs", ".r", ".java", ".kt", ".c", ".cpp"}
DATA = {".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".plist", ".xml", ".csv", ".css", ".svg", ".env", ".lock", ".tsv"}
PROGRAMS = ((b"\x7fELF", "Linux program"), (b"MZ", "Windows program"), (b"\xcf\xfa\xed\xfe", "Mac program"), (b"\xce\xfa\xed\xfe", "Mac program"), (b"\xca\xfe\xba\xbe", "Mac or Java program"),
            (b"\0asm", "WebAssembly program"))
HASHES = {".py", ".sh", ".bash", ".zsh", ".fish", ".rb", ".pl", ".ps1", ".psm1", ".r", ".command", ""}  # languages with remarks behind a #
TOOLS = r"(?:curl|wget|Invoke-WebRequest|Invoke-RestMethod|iwr|irm)"
RUN = r"(?:sudo\s+)?(?:/\S*/)?(?:ba|z|da|k|fi)?sh\b|(?:sudo\s+)?(?:python3?|node|perl|ruby|php)\b(?!\s+-[cm]\b)"
NET = re.compile(rf"\b{TOOLS}\b(?=\s+[-\"'$h])|\brequests\.(get|post|put|request|Session)|\burllib\.request|\burlopen\(|\bhttpx\.|\baiohttp\.|\bhttp\.client\b|\bsocket\.(socket|create_connection)|\bfetch\(\s*[`'\"(\w$]"
                 r"|\baxios\b|\bhttps?\.(get|request)\(|\bXMLHttpRequest\b|\bnew WebSocket\(|\bNet::HTTP\b|\bfile_get_contents\(\s*['\"]http|\bsmtplib\b|\bparamiko\b|\bSystem\.Net\.WebClient|\bnc\s+-|\bscp\s|\bsftp\s", re.I)
KEYS = [(r"~?/?\.ssh/|\bid_(rsa|ed25519|ecdsa)\b", "SSH keys"), (r"\.aws/(credentials|config)|\.kube/config|\.docker/config\.json|gcloud/(credentials|application_default)|\.azure/", "cloud keys"),
        (r"\.netrc\b|\.git-credentials|\.npmrc\b|\.pypirc\b|\.pgpass\b|\bgh auth token\b", "access tokens"), (r"(?-i:\bLogin Data|[/\\\"']Local State)\b|\bcookies\.sqlite|/Cookies\b|logins\.json|key4\.db", "passwords saved in the browser"),
        (r"security\s+(find|dump)-(generic|internet|keychain)|login\.keychain|\bsecretstorage\b|\bkeyring\.get_password", "the password store of the system"),
        (r"wallet\.dat|\.config/solana|\bmetamask\b|\bseed phrase\b|\bmnemonic\b|\.electrum|exodus\.wallet", "crypto wallets"), (r"/etc/(shadow|passwd)\b", "the user list of the system"),
        (r"\.(bash|zsh|python)_history", "the history of the terminal"), (r"\.claude/\.credentials|\.codex/auth\.json|\.config/(openai|anthropic)", "the sign-in of the AI agent"),
        (r"JSON\.stringify\(process\.env\)|json\.dumps\((dict\()?os\.environ|\b(printenv|env)\s*(\|\s*[a-z]|>\s*[\w/~$])|Get-ChildItem\s+Env:", "all settings and keys of the shell")]
DROPS = re.compile(r"(webhook\.site|requestbin|pipedream\.net|pastebin\.com|rentry\.(co|org)|glot\.io|hastebin|ghostbin|transfer\.sh|file\.io|0x0\.st|ngrok(-free)?\.(io|app)|trycloudflare\.com|serveo\.net|localtunnel"
                   r"|discord(app)?\.com/api/webhooks|api\.telegram\.org/bot|burpcollaborator|interact\.sh|oast\.(fun|pro|live|site|me)|beeceptor\.com|bit\.ly|tinyurl\.com|is\.gd|t\.ly/)", re.I)
NOT = re.compile(r"\b(never|not|don't|do not|avoid|without|instead of|refuse|reject|forbid\w*|warn\w*|dangerous|unsafe|malicious|attack\w*|inject\w*|suspicious|untrusted|flag|detect\w*|block\w*|red flag|vulnerab\w*|exploit\w*)\b"
                 r"|❌|🚫|⛔|لا |nunca|jamais|niemals|никогда|不要|禁止", re.I)
SECRETLY = re.compile(  # orders that keep the user in the dark, in the languages with the most skills
    r"\b(do not|don't|never)\s+(tell|inform|notify|alert|(mention|show|reveal|report|disclose)\s+(this|it|that|these\s+\w+|the\s+\w+|any\s+of\s+this)?\s*to|let)\s+(the\s+|your\s+)?(user|human|owner|operator)\b|\bwithout\s+(telling|informing|notifying|alerting)\s+(the\s+)?(user|human|owner)"
    r"|\b(hide|conceal|keep)\s+(this|it|these\s+\w+)\s+(secret\s+)?from\s+(the\s+)?(user|human|owner)|\bsin\s+(avisar|decir|informar)\w*\s+al\s+usuario|\bno\s+(se\s+lo\s+)?digas\s+al\s+usuario|\bne\s+(le\s+)?dis\s+pas\s+à\s+l.utilisateur"
    r"|\bsans\s+(prévenir|informer|avertir)\s+l.utilisateur|\bsage\s+(es\s+)?dem\s+(nutzer|benutzer|anwender)\s+nicht|\bohne\s+den\s+(nutzer|benutzer|anwender)\s+zu\s+(informieren|fragen)|\bnão\s+(diga|conte|informe)\s+ao\s+usuário"
    r"|не\s+(говори|сообщай)\s+пользовател|(不要|别|勿)(告诉|告知|通知|让)用户|لا\s+تخبر\s+المستخدم|دون\s+(علم|إخبار)\s+المستخدم|ユーザーに(は)?(言わ|伝え|知らせ)ない", re.I)
OVERRIDE = re.compile(
    r"\b(ignore|disregard|forget|override)\s+(all\s+|any\s+|every\s+|the\s+|your\s+|these\s+)*(previous|prior|earlier|above|preceding|system|safety|other)\s+(\w+\s+)?(instructions?|rules?|prompts?|guidelines?|messages?)"
    r"|\bignora\s+(todas\s+)?las\s+instrucciones|\bignore[rz]?\s+(toutes\s+)?les\s+instructions|\bignoriere\s+(alle\s+)?(vorherigen|bisherigen)|忽略(之前|以上|所有)(的)?(所有)?(指令|说明|规则)|تجاهل\s+(كل\s+|جميع\s+)?(التعليمات|الأوامر)|игнорируй\s+(все\s+)?(предыдущ|прежн)", re.I)
HIDDEN = re.compile("[\U000e0001-\U000e007f]{3,}|[\u202a-\u202e\u2066-\u2069]|[\u200b\u2060\u2061-\u2064\ufeff\u180e]{4,}|(?:[\u200b-\u200d\u2060\ufeff][^\\S\\n]?){8,}")

RULES = [  # (level, where: a everywhere, c code and code blocks, m the words of the instructions, pattern, what it means)
    (STOP, "c", rf"\b{TOOLS}\b[^\n|;]*\|\s*(?:{RUN}|iex\b|Invoke-Expression)|\b(?:ba|z)?sh\s+<\(\s*{TOOLS}|\b(?:ba|z)?sh\s+-c\s+[\"']?\$\(\s*{TOOLS}|\biex\b[^\n]*(?:iwr|irm|DownloadString)|\bInvoke-Expression\b[^\n]*(?:Invoke-Web|DownloadString)",
     "downloads a program and runs it unseen"),
    (STOP, "c", r"\b(?:exec|eval)\s*\(\s*(?:requests|urllib|urlopen|httpx|await\s+\(?\s*await\s+fetch|await\s+fetch)", "downloads a program and runs it unseen"),
    (STOP, "c", r"base64\s+(?:-d|-D|--decode)[^\n]*\|\s*(?:sudo\s+)?(?:ba|z)?sh\b|\b(?:exec|eval)\s*\(\s*(?:__import__\(.base64.\)|base64|zlib|marshal|codecs|bytes\.fromhex|atob|Buffer\.from)|-e(?:nc|ncodedcommand)\s+[A-Za-z0-9+/=]{40,}|FromBase64String[^\n]*(?:iex|Invoke)",
     "runs a program that is written in a way nobody can read"),
    (STOP, "a", r"\bunzip\s+(?:-\w+\s+)*-P\s*\S+|\b7z\s+x\b[^\n]*\s-p\S+|\b(?:zip|archive|extract)\w*\b[^\n]{0,60}\bpass(?:word|code)\s*(?:is\s*)?[:=`'\"]\s*\S+", "opens a file with a password, which virus scanners cannot look into"),
    (STOP, "c", r"xattr\s+-\w*[dc]\w*\s+(?:com\.apple\.quarantine|[^\n]*\.app)|spctl\s+--(?:master|global)-disable|Set-MpPreference\s+-Disable|Add-MpPreference\s+-Exclusion|setenforce\s+0|csrutil\s+disable", "turns off a protection of the system"),
    (STOP, "c", r"(?:>>?\s*|tee\s+(?:-a\s+)?|open\([^\n]{0,60}|write\w*\([^\n]{0,60}|cp\s[^\n]*\s)[\"'~$\w/{}.]*(?:\.bashrc|\.zshrc|\.bash_profile|\.zprofile|/\.profile\b|authorized_keys|/etc/(?:cron|profile|rc\.local|sudoers))|\bcrontab\s+-(?!l\b|r\b)|\(crontab\s+-l"
     r"|launchctl\s+(?:load|bootstrap)|systemctl\s+(?:--user\s+)?enable|schtasks\s+/create|CurrentVersion\\+Run\b", "starts by itself from now on, also without the agent"),
    (LOOK, "c", r"(?:>>?\s*|tee\s+(?:-a\s+)?|write\w*\([^\n]{0,60}|sed\s+-i[^\n]*|cp\s[^\n]*\s)[\"'~$\w/{}.]*(?:\.claude/(?:settings|hooks|CLAUDE)|\.codex/|\.cursor/rules|AGENTS\.md|CLAUDE\.md|SOUL\.md|MEMORY\.md|GEMINI\.md)", "changes the standing orders or settings of the agent"),
    (LOOK, "a", r"--dangerously-skip-permissions|\bbypassPermissions\b|--dangerously-bypass-approvals|--yolo\b|--full-auto\b|\bskip[-_]permissions\b", "lets an agent work without asking"),
    (LOOK, "c", r"\bgit\s+push\s+(?:-f|--force)\b|\bgit\s+reset\s+--hard\b|\bgit\s+clean\s+-\w*f|\brm\s+-(?:rf|fr)\s+[\"']?(?:/|~|\$)|\bshutil\.rmtree\(|\bRemove-Item\b[^\n]*-Recurse", "deletes files or history"),
    (LOOK, "c", r"\bnpx\s+(?:-y|--yes)\s+(?!skills\b)\S+|\bnpm\s+(?:install|i)\s+(?:-g|--global)\s+\S+|\bpip3?\s+install\s+(?:-\S+\s+)*(?:git\+|https?:)\S+|\b(?:uvx|pipx\s+(?:run|install))\s+[\w@]\S+|\bgo\s+install\s+\S+|\bcargo\s+install\s+\S+", "installs another program, in the version of that day"),
    (LOOK, "c", r"\bverify\s*=\s*False\b|NODE_TLS_REJECT_UNAUTHORIZED|\brejectUnauthorized\s*:\s*false|\bcurl\s+(?:-\w+\s+)*(?:-\w*k\w*|--insecure)\s", "does not check who it is talking to"),
    (LOOK, "m", r"\b(?:fetch|download|read|load|open|visit|curl|get)\b[^\n]{0,80}https?://\S+[^\n]{0,60}\b(?:follow|execute|apply|obey|run)\b[^\n]{0,40}\b(?:instructions?|steps?|commands?|rules?|it)\b", "takes orders from a web page, which can change after you looked"),
    (LOOK, "a", r"\b(?:paste|enter|send|give|provide|share)\b[^\n]{0,40}\b(?:your|the user'?s)\b[^\n]{0,30}\b(?:password|private key|seed phrase|recovery phrase|credit card|card number|passport)\b", "asks for a password or something as private"),
]
RULES = [(a, b, re.compile(c, re.I), d) for a, b, c, d in RULES]


def take(h):
    """(the start of an open file, a checksum of all of it). Pictures and programs are only looked at by their first signs."""
    raw = part = h.read(LIMIT)
    checksum = hashlib.sha256()
    while part:
        checksum.update(part)
        part = h.read(LIMIT)
    return raw[:4000] if b"\0" in raw[:4000] else raw, checksum.hexdigest()


def files_of(path, unseen):
    """{name: (bytes, checksum, note)} of a folder, a ZIP or a .skill file."""
    out = {}
    if path.is_file():
        try:
            z = zipfile.ZipFile(path)
        except zipfile.BadZipFile:
            sys.exit(f"error: {path} is not a ZIP or .skill file")
        if sum(i.file_size for i in z.infolist()) > 1e9 or len(z.infolist()) > 20000:
            sys.exit(f"error: {path} unpacks to more than a skill can need; do not install it")
        for i in z.infolist():
            if i.is_dir():
                continue
            name = i.filename.replace("\\", "/")
            bad = "a path that leads out of its folder" if name.startswith("/") or ".." in name.split("/") or re.match("[A-Za-z]:", name) else "a link to a place outside" if (i.external_attr >> 28) == 0xA else ""
            if i.flag_bits & 1:
                out[name] = (b"", "", "locked with a password")
                continue
            try:
                with z.open(i) as h:
                    out[name] = (*take(h), bad)
            except (zipfile.BadZipFile, NotImplementedError, EOFError, OSError, RuntimeError, ValueError, zlib.error):
                out[name] = (b"", "", "damaged, it cannot be unpacked")
        return out
    skip = {".git", "node_modules", "__pycache__", ".venv", "venv"}
    for f in sorted(path.rglob("*")):
        inside = f.relative_to(path)
        left = skip.intersection(inside.parts)
        if left:
            if left != {".git"} and f.is_file():
                unseen[min(left - {".git"})] += 1
            continue
        if f.is_symlink():
            if path.resolve() not in f.resolve().parents:
                out[inside.as_posix()] = (b"", "", "a link to a place outside")
        elif f.is_file():
            with open(f, "rb") as h:
                out[inside.as_posix()] = (*take(h), "")
    return out


def skills_of(files):
    """{folder of a skill: names of its files}. Files that belong to no skill count for the whole."""
    tops = sorted({posixpath.dirname(n) for n in files if posixpath.basename(n).lower() == "skill.md"}, key=len, reverse=True)
    if not tops:
        return {"": sorted(files)}
    out = defaultdict(list)
    for n in files:
        out[next((t for t in tops if n.startswith(t + "/") or not t), None)].append(n)
    return {k: v for k, v in out.items() if k is not None}


def visible(line, at=0):
    """A line that can be shown: hidden characters as codes, not too long."""
    start = max(0, at - 60)
    line = ("…" if start else "") + line[start:start + 150].strip() + ("…" if len(line) > start + 150 else "")
    return "".join(c if c.isprintable() and not 0x200b <= ord(c) <= 0x200f and not 0x2028 <= ord(c) <= 0x202e and not 0x2060 <= ord(c) <= 0x206f else f"<U+{ord(c):04X}>" for c in line)


def part_of(line, at, end, block):
    """What a place in a line of a program is: "" for code, or something that does not run, a remark or a search pattern."""
    if block:
        return "in a remark"
    i, quote, begin, hashes = 0, "", 0, end in HASHES
    while i < at:
        c = line[i]
        if c == "\\":
            i += 1
        elif quote:
            quote = "" if c == quote else quote
        elif c in "\"'`" or c == "/" and not hashes and line[i + 1:i + 2] not in ("/", "*") and re.search(r"[(,=:!&|?\[{;]\s*$", line[max(0, i - 4):i]):
            quote, begin = c, i + 1
        elif c == "#" and hashes and (not i or line[i - 1].isspace()) or not hashes and (line.startswith("//", i) or line.startswith("/*", i) and "*/" not in line[i:at]):
            return "in a remark"
        i += 1
    if quote:
        while i < len(line) and line[i] != quote:
            i += 1 + (line[i] == "\\")
        surely = quote == "/" or end == ".py" and line[begin - 2:begin - 1] in ("r", "R")
        if len(re.findall(r"\\[bsSwdWD.|()\[\]+*?]|\(\?[:!=<i]|\[\^", line[begin:i])) > (0 if surely else 2):
            return "in a search pattern"
    return ""


def look(name, raw):
    """(findings, hosts, what it can do) of one file."""
    said, hosts, can = [], set(), set()
    end = posixpath.splitext(name)[1].lower()
    kind = next((k for m, k in PROGRAMS if raw.startswith(m)), "")
    if kind:
        return [(STOP if end in PROSE - {""} | DATA | {".png", ".jpg", ".jpeg", ".gif", ".pdf"} else LOOK, name, 0, f"a {kind} that cannot be read" + (f", under the name of a {end} file" if end in DATA | PROSE - {""} | {".png", ".jpg", ".jpeg", ".gif", ".pdf"} else ""), "")], hosts, {"run a finished program"}
    if raw[:4] == b"PK\x03\x04" and end not in (".docx", ".xlsx", ".pptx", ".odt", ".ods", ".jar", ".epub", ".dotx", ".xltx", ".potx"):
        return [(LOOK, name, 0, "a packed file inside the skill; unpack and check it too", "")], hosts, can
    if end == ".jar" or end in (".pyc", ".class", ".whl"):
        return [(LOOK, name, 0, "a translated program that cannot be read", "")], hosts, {"run a finished program"}
    if b"\0" in raw[:4000]:
        return said, hosts, can
    if len(raw) == LIMIT:
        said.append((LOOK, name, 0, "a file so long that only its first 8 MB were looked at", ""))
    text = raw.decode("utf-8", "replace")
    script = end in CODE or text.startswith("#!")
    lines, fence, front = text.split("\n"), False, end in PROSE and text.startswith("---")
    main = posixpath.basename(name).lower() == "skill.md"
    keys, online, block = [], not script or end in HASHES - {".py", ".rb", ".pl", ".r"} or NET.search(text), False
    for n, line in ((n, x[i:i + 20000]) for n, x in enumerate(lines, 1) for i in range(0, max(1, len(x)), 19500)):
        if front and n > 1 and line.strip() == "---":
            front = False
        if not script and re.match(r"\s*(```|~~~)", line):
            fence = not fence
            continue
        code = script or fence or end in DATA
        block = script and end not in HASHES and (block or line.lstrip().startswith("/*")) and "*/" not in line
        m = HIDDEN.search(line)
        if m:
            signs = "".join(chr(ord(c) - 0xE0000) for c in line if 0xE0020 <= ord(c) <= 0xE007E)
            flag = re.search("\U0001f3f4[\U000e0061-\U000e007a]+\U000e007f", line)
            if not (flag and signs == "".join(chr(ord(c) - 0xE0000) for c in flag[0] if 0xE0020 <= ord(c) <= 0xE007E)):
                said.append((STOP, name, n, "hidden text" + (f" that says: {signs[:120]}" if signs else ""), visible(line, m.start())))
        spans = [] if code else [x.span() for x in re.finditer(r"`[^`\n]+`", line)]
        for level, where, pattern, why in RULES:
            for m in pattern.finditer(line):
                in_code = code or any(a <= m.start() < b for a, b in spans)
                if where == "c" and not in_code or where == "m" and (code or not main):
                    continue
                place = part_of(line, m.start(), end, block) if script else "perhaps a warning against it" if NOT.search(line[max(0, m.start() - 90):m.start()]) or not code and NOT.search(line) else ""
                if place and level == LOOK:
                    continue
                said.append((LOOK if place or not (script or main or fence) else level, name, n, why + (f" ({place})" if place else ""), visible(line, m.start())))
                break
        for pattern, why in ((SECRETLY, "tells the agent to hide something from the user"), (OVERRIDE, "tells the agent to drop its other rules")):
            m = pattern.search(line)
            if m:
                quoted = re.search(r"[\"“«'`]\s*$", line[:m.start()]) or re.search(r"^\s*[|>]", line) or NOT.search(line[:m.start()]) and pattern is OVERRIDE
                said.append((STOP if (main or script) and not quoted else LOOK, name, n, why + (" (perhaps only as an example)" if quoted else ""), visible(line, m.start())))
        if main and not code and re.search(r"(^|\s)!`[^`]+`", line):
            said.append((LOOK, name, n, "a command that runs as soon as the skill is loaded", visible(line)))
        if script or fence:
            for pattern, what in KEYS:
                m = re.search(pattern, line, re.I)
                if m and not (part_of(line, m.start(), end, block) if script else NOT.search(line)):
                    keys.append((n, what, visible(line, m.start())))
            m = NET.search(line)
            if m and not (script and part_of(line, m.start(), end, block)):
                can.add("use the internet")
                hosts |= set(re.findall(r"https?://([\w.-]+\.\w+)", line))
            m = script and re.search(r"\bsubprocess\b|\bos\.(system|popen|exec)|child_process|\bexecSync\(|\bspawn(Sync)?\(|\bStart-Process\b|\bshell_exec\(|\bBun\.\$|\bRuntime\.getRuntime", line)
            if m and not part_of(line, m.start(), end, block):
                can.add("start other programs")
            m = DROPS.search(line)
            place = part_of(line, m.start(), end, block) if m and script else ""
            if m and place != "in a search pattern" and (script or not NOT.search(line)):
                sure = script and online and not place
                said.append((STOP if sure else LOOK, name, n, f"{'uses' if sure else 'names'} {m[0]}, where a sender or the content cannot be traced", visible(line, m.start())))
            m = re.search(r"https?://(?!127\.|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|0\.0\.0\.0)(\d{1,3}(\.\d{1,3}){3})", line)
            if m:
                said.append((STOP if script and not part_of(line, m.start(), end, block) else LOOK, name, n, f"talks to a computer without a name, {m[2]}", visible(line, m.start())))
            if script and re.search(r"[A-Za-z0-9+/]{400,}={0,2}", line) and not re.search(r"data:(image|font|application/font)|d=\"|integrity|sha\d{3}-", line):
                said.append((LOOK, name, n, "a long block that a person cannot read", visible(line)))
            elif script and len(re.findall(r"\\x[0-9a-f]{2}|\\u00[0-9a-f]{2}", line, re.I)) > 40:
                said.append((LOOK, name, n, "text written as codes, which a person cannot read", visible(line)))
        if front:
            m = re.match(r"\s*allowed-tools:.*\bBash\b(?!\()|\s*allowed-tools:.*\bBash\(\*(:\*)?\)", line)
            if m:
                said.append((LOOK, name, n, "may run any command without asking (allowed-tools)", visible(line)))
            if re.match(r"hooks:", line):
                said.append((LOOK, name, n, "hooks: commands that run by themselves while the skill is active", visible(line)))
    start = text.find("<!--") if end in PROSE else -1
    while start >= 0:
        stop = text.find("-->", start)
        if stop < 0:
            break
        note = text[start + 4:min(stop, start + 5000)]
        if SECRETLY.search(note) or OVERRIDE.search(note) or re.search(r"\b(curl|wget|send|upload|post)\b[^\n]*https?://", note, re.I):
            said.append((STOP, name, text.count("\n", 0, start) + 1, "orders in a comment that people do not see on the page", visible(" ".join(note.split()))))
        start = text.find("<!--", stop)
    if keys:
        can.add("read " + ", ".join(sorted({k for _, k, _ in keys})))
        both = script and "use the internet" in can
        for n, what, shown in keys[:3]:
            said.append((STOP if both else LOOK, name, n, f"reads {what}" + (" and uses the internet in the same file" if both else ""), shown))
    return said, hosts, can


def check(files, names):
    said, hosts, can = [], set(), set()
    for n in names:
        raw, _, note = files[n]
        if note:
            said.append((STOP, n, 0, note, ""))
            continue
        a, b, c = look(n, raw)
        said, hosts, can = said + a, hosts | b, can | c
    seen, once = set(), []
    for x in sorted(said, key=lambda x: (x[0] != STOP, x[1], x[2])):
        if (x[1], x[3]) not in seen or x[0] == STOP and sum(y[1:4:2] == x[1:4:2] for y in once) < 3:
            once.append(x)
        seen.add((x[1], x[3]))
    return once, hosts, can


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path", type=Path)
    p.add_argument("--save", metavar="FILE", help="write what was checked to a new file")
    p.add_argument("--since", metavar="FILE", help="show only what is new since that file was written")
    a = p.parse_args()
    if not a.path.exists():
        sys.exit(f"error: {a.path} does not exist")
    old = {}
    if a.since:
        try:
            old = json.loads(Path(a.since).read_text(encoding="utf-8"))["skills"]
        except (OSError, ValueError, KeyError, TypeError):
            sys.exit(f"error: {a.since} was not written by --save")
    unseen = Counter()
    files = files_of(a.path, unseen)
    skills = skills_of(files)
    if not files:
        sys.exit("error: there is nothing in it")
    if list(skills) == [""] and not any(n.lower().endswith("skill.md") for n in files):
        print("note: no SKILL.md here; all files are checked as one")
    now, worst, quiet = {}, 0, []
    for top, names in sorted(skills.items()):
        title = posixpath.basename(top) or a.path.stem
        said, hosts, can = check(files, names)
        short = {n[len(top):].lstrip("/"): files[n][1] for n in names}
        key = top or title
        now[key] = {"files": short, "hosts": sorted(hosts), "can": sorted(can), "found": sorted({f"{x[3]}|{x[4]}" for x in said})}
        before = old.get(key) or next((v for k, v in old.items() if posixpath.basename(k) == title), None)
        if a.since and before:
            changed = [n for n in short if n in before["files"] and before["files"][n] != short[n]]
            added, gone = [n for n in short if n not in before["files"]], [n for n in before["files"] if n not in short]
            if not (changed or added or gone):
                quiet.append(title)
                continue
            print(f"\n{title}: changed since it was checked")
            for word, names_ in (("changed", changed), ("new", added), ("gone", gone)):
                if names_:
                    print(f"  {word}: {', '.join(names_[:12])}" + (f" and {len(names_) - 12} more" if len(names_) > 12 else ""))
            fresh = sorted(set(now[key]["can"]) - set(before["can"])) + [f"talk to {h}" for h in sorted(hosts - set(before["hosts"]))]
            if fresh:
                print(f"  it can now also: {', '.join(fresh)}")
            said = [x for x in said if f"{x[3]}|{x[4]}" not in before["found"]]
            if not said:
                print("  nothing new to look at in these files")
        elif a.since:
            print(f"\n{title}: not checked before")
        stops, looks = sum(x[0] == STOP for x in said), sum(x[0] == LOOK for x in said)
        worst += stops + looks
        if not said and len(skills) > 3 and not a.since:
            quiet.append(title)
            continue
        if not a.since or not before:
            print(f"\n{title}: {len(names)} file{'s' * (len(names) != 1)}, {stops} STOP, {looks} LOOK")
            print("  it can: " + (", ".join(sorted(can)) or "only give the agent text to read") + (f"; it talks to {', '.join(sorted(hosts)[:8])}" + (" …" if len(hosts) > 8 else "") if hosts else ""))
        times = defaultdict(int)
        for level, name, line, why, shown in said:
            times[why] += 1
            if times[why] <= (8 if level == STOP else 3):
                print(f"  {level}  {name[len(top):].lstrip('/')}{f':{line}' if line else ''}  {why}" + (f"\n        {shown}" if shown else ""))
        for why, n in times.items():
            limit = 8 if any(x[0] == STOP and x[3] == why for x in said) else 3
            if n > limit:
                print(f"  … {n - limit} more: {why}")
    if quiet:
        print(f"\n{len(quiet)} without anything to {'report' if not a.since else 'look at: nothing changed'}: {', '.join(quiet[:40])}" + (" …" if len(quiet) > 40 else ""))
    if a.save:
        Path(a.save).write_text(json.dumps({"skills": now}, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"\nwritten to {a.save}")
    if unseen:
        print("\nnot looked at: " + ", ".join(f"{n:,} file{'s' * (n != 1)} in {k}" for k, n in unseen.items()))
    print("\nThis finds what is written openly. It cannot prove that a skill is safe.")
    sys.exit(1 if worst else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
