#!/usr/bin/env python3
"""Read the code of a website or app and name what shuts people out, what is slow, and what looks like every other generated page.

  python design_check.py FILE_OR_FOLDER            HTML, CSS, SCSS, JSX, TSX, Vue, Svelte and Astro, with Tailwind or without
  python design_check.py FILE_OR_FOLDER --all      every place instead of the first ones
"""
import argparse
import colorsys
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

PAGES = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro", ".js", ".ts", ".php", ".erb", ".hbs", ".njk", ".liquid"}
STYLES = {".css", ".scss", ".less", ".pcss"}
LEAVE = {".git", "node_modules", "dist", "build", ".next", ".nuxt", ".svelte-kit", "vendor", "coverage", "out", ".astro", "storybook-static", "__tests__", "test", "tests"}
VOID = {"img", "input", "br", "hr", "meta", "link", "source", "track", "area", "base", "col", "embed", "param", "wbr"}
NATIVE = {"a", "button", "input", "select", "textarea", "summary", "label", "option", "details", "video", "audio", "form", "dialog", "body", "html", "area", "canvas", "svg", "iframe"}
CLICK = re.compile(r"^(on(Click|click|Press)|@click|v-on:click|on:click|\(click\))")
NAMED = {"black": "#000", "white": "#fff", "red": "#f00", "green": "#008000", "blue": "#00f", "gray": "#808080", "grey": "#808080", "silver": "#c0c0c0", "yellow": "#ff0", "orange": "#ffa500", "purple": "#800080", "navy": "#000080"}
EMOJI = re.compile("[\u2600-\u27bf\u2b50\u2b55\U0001f300-\U0001faff]\ufe0f?")
HYPE = re.compile(r"\b(seamless(?:ly)?|unlock(?:ing)? (?:the|your|new)|elevate your|supercharge|effortless(?:ly)?|next[- ]level|revolutioni[sz]\w+|game[- ]chang\w+|cutting[- ]edge|state[- ]of[- ]the[- ]art|unleash|empower(?:ing|s)? (?:you|your|teams)|say goodbye to|"
                  r"transform the way|in today's fast|all[- ]in[- ]one (?:platform|solution)|built for the future|reimagined?|nahtlos|mühelos|auf das nächste level|sin esfuerzo|al siguiente nivel|sans effort|au niveau supérieur|sem esforço|próximo nível|senza sforzo|بسلاسة|إلى المستوى التالي|无缝|轻松|赋能)\b", re.I)
UNFINISHED = re.compile(r"\blorem ipsum\b|\bdolor sit amet\b|\b(John|Jane) Doe\b|\bAcme( Inc| Corp)?\b|\bYour (text|title|company|logo|name) here\b|\bplaceholder text\b|\(?555\)?[- ]\d{3}[- ]\d{4}\b|via\.placeholder\.com|placehold\.(co|it)|(?-i:\bTODO\b|\bTBD\b)", re.I)
ICON = re.compile(r"icon|svg|^(?:Ri|Hi|Fa|Md|Bi|Io|Lu|Tb|Bs|Ai|Fi|Gr|Im|Si|Ti|Vsc|Wi|Cg)[A-Z]|^(?:Arrow|Chevrons?|Caret|X|Close|Cross|Plus|Minus|Trash|Search|Menu|Settings|Cog|Gear|Rotate|Refresh|Reload|Edit|Pencil|Pen|Copy|Clipboard|Check|Download|Upload|File|Folder|Eye|Star|Heart|Play|Pause|Stop|Square|"
                  r"Send|Share|Link|External|Info|Alert|Help|Bell|User|Users|Log|Loader|Spinner|Sun|Moon|Filter|Sort|Grid|Layout|List|More|Dots|Ellipsis|Expand|Maximize|Minimize|Zoom|Home|House|Mail|Phone|Map|Calendar|Clock|Lock|Unlock|Camera|Image|Video|Mic|Volume|Save|Undo|Redo|Bookmark|Flag|Tag|Globe|"
                  r"Code|Terminal|Panel|Sidebar|Skip|Fast|Circle|Grip|Move|Paperclip|Smile|Thumbs|Message|Shopping|Cart)(?:[A-Z0-9]\w*)?$")
PROOF = re.compile(r"\btrusted by\b[^.<\n]{0,60}|\b\d[\d,.]*\s?[kKmM]?\+\s*(?:happy |active )?(?:users|customers|teams|companies|developers|clients|downloads|reviews)\b|\b99\.9+\s?%|★{4,5}|\b(?:4|5)\.\d\s?/\s?5\b|\b#1 (?:rated|in)\b", re.I)


def color(text):
    """(r, g, b) of #hex, rgb() and hsl() without transparency, else None."""
    t = NAMED.get(text.strip().lower(), text.strip().lower())
    m = re.fullmatch(r"#([0-9a-f]{3,8})", t)
    if m and len(m[1]) in (3, 6):
        h = m[1] if len(m[1]) == 6 else "".join(c * 2 for c in m[1])
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.fullmatch(r"rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)\s*(?:[,/]\s*(1|1\.0+|100%)\s*)?\)", t)
    if m:
        return tuple(min(255, int(x)) for x in m.groups()[:3])
    m = re.fullmatch(r"hsla?\(\s*([\d.]+)(?:deg)?[\s,]+([\d.]+)%[\s,]+([\d.]+)%\s*(?:[,/]\s*(1|1\.0+|100%)\s*)?\)", t)
    if m:
        return tuple(round(255 * x) for x in colorsys.hls_to_rgb(float(m[1]) % 360 / 360, float(m[3]) / 100, float(m[2]) / 100))


def light(c):
    parts = [x / 255 / 12.92 if x / 255 <= 0.04045 else ((x / 255 + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


def contrast(a, b):
    a, b = sorted((light(a), light(b)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def purple(c):
    h, l, s = colorsys.rgb_to_hls(*(x / 255 for x in c))
    return 0.66 < h < 0.86 and s > 0.35 and 0.25 < l < 0.85


def size(text):
    """A length in pixels, or None."""
    m = re.fullmatch(r"([\d.]+)(px|rem|em|pt)", text.strip())
    return float(m[1]) * {"px": 1, "rem": 16, "em": 16, "pt": 4 / 3}[m[2]] if m else None


class Tag:
    def __init__(self, name, attrs, line, up):
        self.name, self.attrs, self.line, self.up, self.inside, self.text = name, attrs, line, up, [], ""

    def get(self, *names):
        return next((self.attrs[n] for n in names if n in self.attrs), None)

    @property
    def classes(self):
        v = self.get("class", "className", ":class", "class:list")
        return re.sub(r"[{}`'\"$]", " ", v if isinstance(v, str) else "")

    def all(self):
        for x in self.inside:
            yield x
            yield from x.all()

    def words(self):
        return " ".join([self.text, *(x.text for x in self.all())])

    def above(self):
        t = self.up
        while t:
            yield t
            t = t.up


def closing(s, i, first="{", last="}"):
    depth, quote = 0, ""
    while i < len(s):
        c = s[i]
        if quote:
            if c == "\\":
                i += 1
            elif c == quote:
                quote = ""
        elif c in "\"'`":
            quote = c
        elif c == first:
            depth += 1
        elif c == last:
            depth -= 1
            if not depth:
                return i
        i += 1
    return len(s) - 1


def attributes(s, i):
    """({name: value or True}, position after the tag, whether it closes itself)"""
    out = {}
    while i < len(s):
        m = re.compile(r"\s+|/(?!>)").match(s, i)
        if m:
            i = m.end()
            continue
        if s.startswith("/>", i):
            return out, i + 2, True
        if s[i] == ">":
            return out, i + 1, False
        if s[i] == "{":  # {...props}
            j = closing(s, i)
            out["{...}"], i = s[i + 1:j], j + 1
            continue
        m = re.compile(r"[^\s=>/{}\"']+").match(s, i)
        if not m:
            i += 1
            continue
        name, i = m[0], m.end()
        name = re.sub(r"^\[(?:attr\.)?([\w-]+)\]$|^(?:v-bind:|bind:)([\w-]+)$", lambda q: ":" + (q[1] or q[2]), name)  # Angular and Vue
        m = re.compile(r"\s*=\s*").match(s, i)
        if not m:
            out[name] = True
            continue
        i = m.end()
        if s[i:i + 1] in "\"'" and s[i:i + 1]:
            j = s.find(s[i], i + 1)
            j = len(s) if j < 0 else j
            out[name], i = s[i + 1:j], j + 1
        elif s[i:i + 1] == "{":
            j = closing(s, i)
            out[name], i = "{" + s[i + 1:j].strip() + "}", j + 1
        else:
            m = re.compile(r"[^\s>]+").match(s, i)
            out[name], i = (m[0], m.end()) if m else ("", i + 1)
    return out, i, False


def tags(text, code):
    """The tags of a page or component as a tree with one root. code: JavaScript stands around them."""
    root = Tag("", {}, 0, None)
    now, i, line, seen = root, 0, 1, 0
    find = re.compile(r"<!--.*?-->|<(script|style)\b[^>]*>.*?</\1\s*>|</\s*([A-Za-z][\w.:-]*)?\s*>|<([A-Za-z][\w.:-]*)(?=[\s/>])|<>", re.S)
    while True:
        m = find.search(text, i)
        if not m:
            break
        if m.start() > i and now is not root:
            now.text += " " + text[i:m.start()]
        line += text.count("\n", seen, m.start())
        seen = m.start()
        i = m.end()
        if m[3]:
            before = text[max(0, m.start() - 40):m.start()].rstrip()
            if code and (re.search(r"[\w)\]]$", before) and not re.search(r"\b(return|default|case|yield)$", before) and now is root or re.match(r"<[A-Z]\w*(,\s*\w+)*>\s*\(", text[m.start():m.start() + 60])):
                continue  # a < b, or Array<string>
            attrs, i, alone = attributes(text, m.end())
            t = Tag(m[3], attrs, line, now)
            now.inside.append(t)
            if not alone and m[3].lower() not in VOID:
                now = t
        elif m[0].startswith("</"):
            t = now
            while t and t is not root and t.name != (m[2] or ""):
                t = t.up
            if t and t is not root:
                now = t.up
        elif m[0] == "<>":
            t = Tag("", {}, line, now)
            now.inside.append(t)
            now = t
    return root


def rules(css, first=1):
    """(selector, {property: value}, line, enclosing @ rules) of a style sheet, also of nested ones."""
    css = re.sub(r"/\*.*?\*/|(?<![:\w\"'(])//[^\n]*", lambda m: re.sub(r"[^\n]", " ", m[0]), css, flags=re.S)
    out, stack, start, i = [], [], 0, 0
    while i < len(css):
        c = css[i]
        if c in "\"'":
            j = css.find(c, i + 1)
            i = len(css) if j < 0 else j
        elif c == "(":
            i = closing(css, i, "(", ")")
        elif c in "{;}":
            part = css[start:i].strip()
            at = start + len(css[start:i]) - len(css[start:i].lstrip())
            if c == "{":
                stack.append([part, {}, first + css.count("\n", 0, at)])
            else:
                m = re.match(r"([\w-]+|--[\w-]+|\$[\w-]+)\s*:\s*(.+)", part, re.S)
                if m and stack:
                    stack[-1][1][m[1].lower()] = " ".join(m[2].split())
                elif part.startswith("@") and not stack:
                    out.append((part, {}, first + css.count("\n", 0, at), ""))
                if c == "}" and stack:
                    sel, props, line = stack.pop()
                    outer = [s[0] for s in stack]
                    here = [s for s in outer if not s.startswith("@")] + ([] if sel.startswith("@") else [sel])
                    name = ""
                    for s in here:
                        name = s.replace("&", name) if "&" in s else f"{name} {s}".strip()
                    if props:
                        out.append((name or sel, props, line, " ".join(s for s in [*outer, sel] if s.startswith("@"))))
            start = i + 1
        i += 1
    return out


class Report:
    def __init__(self):
        self.found = defaultdict(list)
        self.text = {}

    def say(self, group, kind, where, message, detail=""):
        self.text[kind] = (group, message)
        if (where, detail) not in self.found[kind]:
            self.found[kind].append((where, detail))


SHUT, SLOW, SAME, ASK = "shuts people out", "slow or jumpy", "looks like a template", "ask the user"


def markup(root, name, text, r, whole):
    """What the tags of one file show. whole: a complete page, not a component."""
    everything = list(root.all())
    script = name.endswith((".jsx", ".tsx", ".js", ".ts"))
    fors = {t.get("for", "htmlFor") for t in everything if t.name in ("label", "Label")}
    at = lambda t: f"{name}:{t.line}"
    levels, eyebrows, arrows, numbers, cards = [], [], [], [], Counter()
    for t in everything:
        low, c, spread = t.name.lower(), t.classes, "{...}" in t.attrs or any(k.startswith("v-bind") and k == "v-bind" for k in t.attrs)
        click = next((k for k in t.attrs if CLICK.match(k)), None)
        if click and t.name == low and low not in NATIVE and not (t.get("role") and t.get("tabindex", "tabIndex", ":tabindex")) and t.get("aria-hidden") not in (True, "true") and not spread and "stopPropagation" not in str(t.attrs[click]):
            r.say(SHUT, "click", at(t), f"clickable, but no button: the keyboard and screen readers cannot reach it. Use <button>, or <a href> for another page", f"<{t.name} {click}>")
        if low == "img" or t.name in ("Image", "NextImage", "NuxtImg"):
            if t.get("alt", ":alt", "v-bind:alt") is None and not spread and t.get("aria-hidden") not in (True, "true", "{true}"):
                r.say(SHUT, "alt", at(t), "picture without alt; describe it, or write alt=\"\" when it is only decoration", str(t.get("src", ":src") or "")[:60])
            if low == "img" and t.name == "img" and not (t.get("width", ":width") and t.get("height", ":height")) and "aspect-ratio" not in str(t.get("style")) + c and "aspect-" not in c and not re.search(r"\bh-\S+", c) and not spread and not str(t.get("src")).startswith("data:"):
                r.say(SLOW, "imgsize", at(t), "picture without width and height: the page jumps while it loads", str(t.get("src", ":src") or "")[:60])
            if str(t.get("src") or "").lower().endswith(".gif"):
                r.say(SLOW, "gif", at(t), "an animated GIF is many times larger than the same film as MP4 or WebM, and cannot be stopped", str(t.get("src"))[:60])
        if t.name in ("input", "select", "textarea") and str(t.get("type")).strip("{}\"'") not in ("hidden", "submit", "button", "reset", "image") and not re.search(r"(?<![\w:-])(hidden|sr-only|visually-hidden)\b|display:\s*['\"]?none", c + str(t.get("style"))) and t.get("hidden") is None:
            inside = any(x.name in ("label", "Label") for x in t.above())
            if not inside and not spread and t.get("aria-label", "aria-labelledby", "title", ":aria-label", "label") is None and (t.get("id", ":id") is None or t.get("id", ":id") not in fors):
                r.say(SHUT, "label", at(t), "field without a label; a placeholder disappears as soon as somebody types", str(t.get("name", "placeholder", "type") or t.name)[:50])
            if re.search(r"\btext-(xs|sm)\b|\btext-\[1[0-5]px\]", c) and "md:text" not in c:
                r.say(SHUT, "zoom16", at(t), "text in a field is smaller than 16px: iPhones zoom into the page when it is touched", "")
        if t.name in ("button", "a") or t.name == "Button":
            words = re.sub(r"\{/\*.*?\*/\}", "", t.words())
            named = re.search(r"[^\W_]", re.sub(EMOJI, "", words)) or any(x.get("alt", ":alt") not in (None, "") or x.get("aria-label") for x in t.all()) or any("sr-only" in x.classes or x.name in ("VisuallyHidden", "slot", "Slot", "Trans", "T") for x in t.all())
            full = t.inside or EMOJI.search(words)
            if full and not named and not spread and t.get("aria-label", "aria-labelledby", "title", ":aria-label", "v-html", "v-text", "dangerouslySetInnerHTML", "set:html", ":title") is None and not any(x.name[:1].isupper() and not ICON.search(x.name.split(".")[-1]) and not re.search("icon", x.name, re.I) for x in t.all()):
                r.say(SHUT, "icon", at(t), "button or link with only an icon and no name; add aria-label", " ".join(x.name for x in t.all())[:50])
            if t.name == "a" and not spread and t.get("href", ":href", "routerLink", "to") in (None, "#", "javascript:void(0)", "javascript:;") and (click or t.get("href") is None and t.get("id", "name", "role") is None):
                r.say(SHUT, "nolink", at(t), "<a> that leads nowhere; use <button> for an action", " ".join(words.split())[:50])
            if re.search(r"\b(h|size)-[1-5]\b", c) and re.search(r"\b(w|size)-[1-5]\b", c) and not re.search(r"\bp[xy]?-\d", c):
                r.say(SHUT, "small", at(t), "less than 24px high and wide: hard to hit with a finger", "")
            if re.search(r"(→|->|➜|›|&rarr;)\s*$", " ".join(words.split())):
                arrows.append((at(t), " ".join(words.split())[-40:]))
        for k, v in t.attrs.items():
            if k.lower() in ("tabindex", ":tabindex") and re.fullmatch(r"\{?\s*[1-9]\d*\s*\}?", str(v)):
                r.say(SHUT, "tabindex", at(t), "tabindex above 0 makes the Tab key jump around; use 0 and the right order in the code", f"tabindex={v}")
            if k.lower() in ("onpaste", "@paste") and re.search(r"preventDefault|return false", str(v)) and not re.search(r"clipboardData|files|insert", str(v)):
                r.say(SHUT, "paste", at(t), "pasting is blocked; that keeps password managers out", "")
            if k in ("autoplay", "autoPlay") and low == "video" and "false" not in str(v) and not t.get("muted", ":muted"):
                r.say(SHUT, "sound", at(t), "a film that starts by itself with sound", "")
        if low == "meta" and str(t.get("name")).lower() == "viewport" and re.search(r"user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0)?\b", str(t.get("content")), re.I):
            r.say(SHUT, "noscale", at(t), "nobody can enlarge the page; remove user-scalable and maximum-scale", "")
        if low == "html" and whole and not t.get("lang", ":lang") and not spread and (not script or re.search(r"layout|root|document|app\.", name, re.I)):
            r.say(SHUT, "lang", at(t), "<html> without lang: screen readers use the wrong voice and browsers offer no translation", "")
        if low == "iframe" and not t.get("title", ":title") and not spread:
            r.say(SHUT, "frame", at(t), "embedded page without a title", str(t.get("src"))[:50])
        if low == "table" and t.inside and not any(x.name.lower() == "th" for x in t.all()) and t.get("role") != "presentation" and t.name == "table" and any(x.name == "td" for x in t.all()):
            r.say(SHUT, "th", at(t), "table without header cells (<th>)", "")
        if re.fullmatch(r"h[1-6]", low):
            levels.append((int(low[1]), t))
            if EMOJI.match(t.words().strip()):
                r.say(SAME, "emoji", at(t), "emoji used as icons; they look different on every device and are read aloud", t.words().strip()[:40])
        # Tailwind
        if re.search(r"(?<!:)\b(outline-none|focus:outline-none|outline-hidden)\b", c) and not re.search(r"focus(-visible|-within)?:(ring|border|shadow|bg|underline|outline-(?!none|hidden)|inset)|data-\[focus|ring-", c) and (t.name in ("a", "button", "input", "select", "textarea", "summary") or re.search(r"(input|textarea|button|trigger|link|select|field)$", t.name, re.I)):
            r.say(SHUT, "outline", at(t), "the focus ring is switched off and nothing replaces it: people with a keyboard do not see where they are", "outline-none")
        if re.search(r"\btransition-all\b", c):
            r.say(SLOW, "transall", at(t), "transition: all animates everything, also what makes the page jump; name the properties", "transition-all")
        if re.search(r"(?<![\w-])(h-screen|min-h-screen|h-\[100vh\])\b", c):
            r.say(SLOW, "vh", at(t), "100vh is higher than the screen of a phone while the address bar shows; use 100dvh or 100svh", "h-screen")
        m = re.search(r"\btext-\[(\d+(?:\.\d+)?)px\]", c)
        if m and 3 < float(m[1]) < 12:
            r.say(SHUT, "tiny", at(t), "text smaller than 12px", f"{m[1]}px")
        if re.search(r"\b(from|via|to)-(purple|violet|indigo|fuchsia)-\d", c):
            r.say(SAME, "purple", at(t), "purple gradient, the color of most generated pages", re.search(r"\b(?:from|via|to)-\w+-\d+", c)[0])
        if "bg-clip-text" in c and "text-transparent" in c:
            r.say(SAME, "gradtext", at(t), "text filled with a gradient; often unreadable, and lost when printed", "")
        if re.search(r"\buppercase\b", c) and re.search(r"\btracking-", c) and len(t.words().split()) < 8:
            eyebrows.append((at(t), " ".join(t.words().split())[:40]))
        if re.search(r"\b(group-)?hover:(scale-1\d\d|-translate-y-)", c):
            r.say(SAME, "hoverlift", at(t), "cards that jump up under the mouse; the movement says nothing, and phones have no mouse", "")
        if re.search(r"\bbackdrop-blur", c):
            r.say(SAME, "glass", at(t), "glass effect; it costs battery and makes text hard to read", "")
        if t.get("data-aos") or re.search(r"\banimate-(fade|slide)", c) or re.search(r"opacity:\s*0", str(t.get("initial"))) and t.get("whileInView"):
            r.say(SAME, "fadeup", at(t), "sections that fade in while scrolling; people wait for text that is already there", "")
        if re.search(r"\brounded", c) and re.search(r"\b(shadow|border)\b|\bshadow-|\bborder-", c) and re.search(r"\bp[xy]?-\d", c) and not t.name.lower() in ("button", "input", "a", "select", "textarea"):
            cards[" ".join(sorted(c.split()))] += 1
        own = t.text.strip()
        if re.fullmatch(r"0\d\.?", own):
            numbers.append((at(t), own))
        if own and EMOJI.fullmatch(own.replace("\ufe0f", "")) and len(own) < 4 and low not in ("button",):
            r.say(SAME, "emoji", at(t), "emoji used as icons; they look different on every device and are read aloud", own)
        if own and "{" not in own:
            m = HYPE.search(own)
            if m:
                r.say(SAME, "hype", at(t), "words that fit every product; say what it does, for whom, in numbers or examples", m[0])
        if own or t.get("placeholder", "src"):
            m = UNFINISHED.search(("" if "{" in own and script else own) + " " + str(t.get("src") or ""))
            if m:
                r.say(SHUT, "unfinished", at(t), "unfinished or invented content", m[0])
            m = PROOF.search(own)
            if m:
                r.say(ASK, "proof", at(t), "a claim about numbers, ratings or customers: is it true, and can you show it? Invented proof is forbidden in many countries", " ".join(m[0].split())[:70])
    if whole or any(t.name in ("main", "body") for t in everything):
        ones = [t for n, t in levels if n == 1]
        if len(ones) > 1:
            r.say(SHUT, "h1", at(ones[1]), f"more than one main heading (h1)", "")
        for (a, _), (b, t) in zip(levels, levels[1:]):
            if b > a + 1:
                r.say(SHUT, "jump", at(t), "a heading level is left out; screen readers use the levels as a table of contents", f"h{a} → h{b}")
    for kind, places, least, message in (("eyebrow", eyebrows, 3, "small label in spaced capitals above the headings"), ("arrow", arrows, 3, "an arrow after every link"), ("numbers", numbers, 3, "01, 02, 03 before things that are no sequence")):
        if len(places) >= least:
            for p in places:
                r.say(SAME, kind, p[0], message, p[1])
    if sum(n for n in cards.values() if n >= 3) >= 6 or any(n >= 6 for n in cards.values()):
        r.say(SAME, "cards", name, "everything stands in the same rounded box; the page has no order of importance", f"{sum(n for n in cards.values() if n >= 3)} equal boxes")
    return levels


def style(found, name, r, project):
    """What the rules of one style sheet show."""
    variables = {k: v for sel, props, *_ in found for k, v in props.items() if k.startswith("--") and not re.search(r"dark|prefers", sel + _[1])}
    project["variables"].update({k: v for k, v in variables.items() if k not in project["variables"]})

    def real(v):
        for _ in range(4):
            v = re.sub(r"var\(\s*(--[\w-]+)\s*(?:,\s*([^()]*))?\)", lambda m: variables.get(m[1]) or project["variables"].get(m[1]) or m[2] or m[0], v)
        return v

    focus = " ".join(sel for sel, props, *_ in found if ":focus" in sel and any(k.split("-")[0] in ("outline", "box", "border", "background", "text") and str(v) not in ("none", "0") for k, v in props.items()))
    for sel, props, line, around in found:
        at = f"{name}:{line}"
        if sel.startswith("@import") and "fonts.googleapis" in sel:
            r.say(SLOW, "fontimport", at, "a font loaded with @import holds back the whole page; use <link> with preconnect, or keep the font with the site", "")
        for k, v in props.items():
            v = real(v)
            for m in re.finditer(r"#[0-9a-fA-F]{3,8}\b|(?:rgb|hsl)a?\([^()]*\)", v):
                c = color(m[0])
                if c:
                    project["colors"][c] += 1
            if k in ("outline", "outline-style", "outline-width") and re.match(r"(none|0)\b", v):
                base = re.sub(r":focus(-visible|-within)?|:not\([^)]*\)", "", sel).split(",")[0].strip()
                if not any(q.split("-")[0] in ("box", "border", "background") for q in props) and not (base and base in focus or re.search(r"\*?:focus-visible", focus) and ":focus-visible" not in sel):
                    r.say(SHUT, "outline", at, "the focus ring is switched off and nothing replaces it: people with a keyboard do not see where they are", sel[:60])
            if k in ("transition", "transition-property"):
                if re.search(r"\ball\b", v):
                    r.say(SLOW, "transall", at, "transition: all animates everything, also what makes the page jump; name the properties", sel[:60])
                elif re.search(r"(?<![\w-])(width|height|top|left|right|bottom|margin[\w-]*|padding[\w-]*|max-height|font-size)\b", v):
                    r.say(SLOW, "layout", at, "animates size or position, which the browser has to work out for the whole page; use transform and opacity", f"{sel[:40]}: {re.search(r'(width|height|top|left|right|bottom|margin[a-z-]*|padding[a-z-]*|max-height|font-size)', v)[0]}")
            if k in ("transition", "animation", "transition-duration", "animation-duration") or k == "scroll-behavior" and "smooth" in v:
                project["motion"].append(at)
            if k in ("height", "min-height") and re.search(r"\b100vh\b", v) and not any("dvh" in str(x) or "svh" in str(x) for x in props.values()):
                r.say(SLOW, "vh", at, "100vh is higher than the screen of a phone while the address bar shows; use 100dvh or 100svh", sel[:60])
            if k == "font-size" and size(v):
                project["sizes"][round(size(v), 1)] += 1
                if 3 < size(v) < 12 and not re.search(r"\b(sup|sub)\b", sel) and v.endswith(("px", "rem", "pt")):
                    r.say(SHUT, "tiny", at, "text smaller than 12px", f"{sel[:40]}: {v}")
                elif size(v) < 16 and re.search(r"(^|[\s,>])(input|select|textarea)\b", sel) and not re.search(r"checkbox|radio|min-width", sel + around):
                    r.say(SHUT, "zoom16", at, "text in a field is smaller than 16px: iPhones zoom into the page when it is touched", f"{sel[:40]}: {v}")
            if k == "border-radius":
                project["radii"][v] += 1
            if k == "box-shadow" and v != "none":
                project["shadows"][v] += 1
            if k == "line-height" and re.fullmatch(r"[\d.]+", v) and float(v) < 1.3 and re.search(r"(^|[\s,])(body|p|li|article|main|\.(text|copy|prose|content)[\w-]*)$", sel):
                r.say(SHUT, "leading", at, "lines of running text stand too close; 1.5 is easy to read, Arabic, Hindi and Thai need more", f"{sel[:40]}: {v}")
            if k in ("font-family", "font") and "var(" not in v:
                project["fonts"].update(x.strip("\"' ") for x in v.split(",")[:1] if x.strip("\"' ").lower() not in ("inherit", "monospace", "initial"))
            if "gradient" in v and any(purple(c) for m in re.finditer(r"#[0-9a-fA-F]{3,6}\b|(?:rgb|hsl)\([^()]*\)", v) for c in [color(m[0])] if c):
                r.say(SAME, "purple", at, "purple gradient, the color of most generated pages", sel[:60])
            if k in ("background-clip", "-webkit-background-clip") and v == "text":
                r.say(SAME, "gradtext", at, "text filled with a gradient; often unreadable, and lost when printed", sel[:60])
            if k in ("backdrop-filter", "-webkit-backdrop-filter") and "blur" in v:
                r.say(SAME, "glass", at, "glass effect; it costs battery and makes text hard to read", sel[:60])
            if re.match(r"border-(left|right|inline-start)$", k) and re.match(r"[3-8]px\s+solid", v) and "border-radius" in props:
                r.say(SAME, "stripe", at, "a colored stripe on one side of a rounded box", sel[:60])
            if re.fullmatch(r"(margin|padding|border)-(left|right)|left|right|float", k) and v not in ("0", "auto", "none", "0px") or k == "text-align" and v in ("left", "right"):
                project["sides"].append((at, f"{sel[:40]}: {k}"))
            if k == "letter-spacing" and size(v) and re.search(r"\[(lang|dir)[^\]]*(ar|fa|ur|rtl|he)|:lang\((ar|fa|ur)", sel):
                r.say(SHUT, "joined", at, "letter-spacing tears joined Arabic letters apart; set it to 0 for these languages", sel[:60])
        if ":hover" in sel and re.search(r"translateY\(-|scale\(1\.", str(props.get("transform"))):
            r.say(SAME, "hoverlift", at, "cards that jump up under the mouse; the movement says nothing, and phones have no mouse", sel[:60])
        if props.get("text-transform") == "uppercase" and "letter-spacing" in props and (size(props.get("font-size", "")) or 99) < 15:
            r.say(SAME, "eyebrow", at, "small label in spaced capitals above the headings", sel[:60])
        if "@keyframes" in around and any(q in props for q in ("width", "height", "top", "left", "right", "bottom", "margin", "margin-top", "margin-left")):
            r.say(SLOW, "layout", at, "animates size or position, which the browser has to work out for the whole page; use transform and opacity", around[:60])
        if "@font-face" in (sel + around) and "font-display" not in props and "src" in props:
            r.say(SLOW, "fontface", at, "text stays invisible until this font has loaded; add font-display: swap", str(props.get("font-family"))[:40])
        text, back = color(real(props.get("color", ""))), color(real(props.get("background-color", props.get("background", ""))))
        if text and back and not re.search(r":disabled|\[disabled|::", sel):
            big = (size(real(props.get("font-size", ""))) or 16) >= 24
            v = contrast(text, back)
            if v < (3 if big else 4.5):
                r.say(SHUT, "contrast", at, f"text and background are too alike; {'3' if big else '4.5'} is the least", f"{sel[:40]}: {v:.1f}")
    return found


def files_of(path):
    if path.is_file():
        return [path]
    return sorted(f for f in path.rglob("*") if f.is_file() and f.suffix.lower() in PAGES | STYLES and not LEAVE & set(f.relative_to(path).parts[:-1]) and ".min." not in f.name and ".test." not in f.name and ".spec." not in f.name and f.stat().st_size < 1_500_000)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path", type=Path)
    p.add_argument("--all", action="store_true", help="show every place")
    a = p.parse_args()
    if not a.path.exists():
        sys.exit(f"error: {a.path} does not exist")
    r = Report()
    project = {"variables": {}, "colors": Counter(), "sizes": Counter(), "radii": Counter(), "shadows": Counter(), "fonts": Counter(), "motion": [], "sides": []}
    files, all_text, seen, rtl = files_of(a.path), [], 0, False
    sheets = []
    for f in files:
        name = f.relative_to(a.path).as_posix() if a.path.is_dir() else f.name
        text = f.read_text(encoding="utf-8", errors="replace")
        end = f.suffix.lower()
        code = end in (".jsx", ".tsx", ".js", ".ts")
        if code and not re.search(r"<[A-Za-z][\w.]*[\s/>]", text) or end in (".js", ".ts") and not re.search(r"return\s*\(?\s*<[a-zA-Z]|=>\s*\(?\s*<[a-zA-Z]", text):
            all_text.append(text)
            continue
        seen += 1
        all_text.append(text)
        rtl |= bool(re.search(r"\bdir\s*=\s*[\"']?rtl|\blang\s*=\s*[\"']?(ar|he|fa|ur)\b|\[dir=.?rtl|:lang\((ar|he|fa|ur)", text))
        if end in STYLES:
            sheets.append((rules(text), name))
            continue
        whole = bool(re.search(r"<html\b|<!doctype", text, re.I))
        for m in re.finditer(r"<style\b[^>]*>(.*?)</style\s*>", text, re.S | re.I):
            sheets.append((rules(m[1], text.count("\n", 0, m.start(1)) + 1), name))
        root = tags(re.sub(r"\{/\*.*?\*/\}|^---\n.*?\n---\n", lambda m: re.sub(r"[^\n]", " ", m[0]), text, flags=re.S) if end != ".html" else text, code)
        markup(root, name, text, r, whole)
        for t in root.all():
            s = t.get("style")
            if isinstance(s, str) and not s.startswith("{"):
                sheets.append(([(f"<{t.name}>", {k.strip().lower(): v.strip() for k, _, v in (x.partition(":") for x in s.split(";")) if v}, t.line, "")], name))
    if not seen:
        sys.exit("error: no page, component or style sheet found there")
    for found, name in sheets:  # variables first, wherever they stand
        project["variables"].update({k: v for sel, props, _, around in found for k, v in props.items() if k.startswith("--") and not re.search(r"dark|prefers", sel + around)})
    for found, name in sheets:
        style(found, name, r, project)
    whole = "\n".join(all_text)
    if (project["motion"] or re.search(r"\banimate-(?!none|spin)|framer-motion|motion/react|\bgsap\b", whole)) and not re.search(r"prefers-reduced-motion|motion-(reduce|safe):|useReducedMotion|MotionConfig|reducedMotion", whole):
        r.say(SHUT, "motion", project["motion"][0] if project["motion"] else "whole project", "things move, and nobody can switch it off; honor prefers-reduced-motion, because movement makes some people ill", "")
    if rtl and project["sides"]:
        for x in project["sides"]:
            r.say(SHUT, "sides", x[0], "left and right are fixed, so it stands on the wrong side in Arabic, Hebrew, Persian or Urdu; use margin-inline-start, inset-inline-end and text-align: start", x[1])
    fonts = [f for f in project["fonts"] if f]
    common = {"inter", "roboto", "poppins", "space grotesk", "arial", "helvetica", "system-ui", "-apple-system", "open sans", "montserrat", "lato", "geist", "dm sans", "plus jakarta sans"}
    if fonts and all(f.lower() in common for f in fonts):
        r.say(SAME, "font", "whole project", "only fonts that everybody uses", ", ".join(sorted(fonts)[:4]))
    least = {"eyebrow": 3, "hoverlift": 3, "glass": 3, "fadeup": 4, "emoji": 3, "hype": 2, "stripe": 2, "purple": 1, "gradtext": 1}
    count = Counter()
    for group in (SHUT, SLOW, SAME, ASK):
        kinds = [k for k, places in r.found.items() if r.text[k][0] == group and len(places) >= least.get(k, 1)]
        if not kinds:
            continue
        print(f"\n== {group} ==" + ("  (none of these is wrong by itself; together they say: nobody decided anything)" if group == SAME else ""))
        for k in sorted(kinds, key=lambda k: -len(r.found[k])):
            places = r.found[k]
            count[group] += len(places) if group != SAME else 1
            print(f"{r.text[k][1]}" + (f"  ({len(places)} places)" if len(places) > 1 else ""))
            for where, detail in places if a.all else places[:4]:
                print(f"    {where}" + (f"  {detail}" if detail else ""))
            if len(places) > 4 and not a.all:
                print(f"    … {len(places) - 4} more")
    near, colors = [], sorted(project["colors"])
    for i, x in enumerate(colors[:400]):
        for y in colors[i + 1:400]:
            if sum((p - q) ** 2 for p, q in zip(x, y)) ** 0.5 < 9:
                near.append((x, y))
    hexed = lambda c: "#%02x%02x%02x" % c
    loose = []
    if len(colors) > 14 or near:
        loose.append(f"{len(colors)} colors" + (f"; {len(near)} pairs can hardly be told apart, such as {hexed(near[0][0])} and {hexed(near[0][1])}" if near else ""))
    if len(project["sizes"]) > 8:
        loose.append(f"{len(project['sizes'])} font sizes: {', '.join(f'{s:g}' for s in sorted(project['sizes']))} px")
    if len(project["radii"]) > 5:
        loose.append(f"{len(project['radii'])} different corner sizes")
    if len(project["shadows"]) > 5:
        loose.append(f"{len(project['shadows'])} different shadows")
    if loose:
        print("\n== no system ==\n" + "\n".join(loose))
    print(f"\n{seen} file{'s' * (seen != 1)}: {count[SHUT]} places shut people out, {count[SLOW]} are slow or jumpy, {count[SAME]} signs of a template" + (f", {count[ASK]} claims to prove" if count[ASK] else ""))
    sys.exit(1 if count[SHUT] + count[SLOW] else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
