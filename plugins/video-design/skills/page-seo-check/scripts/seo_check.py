#!/usr/bin/env python3
"""Check a saved web page for what search engines and link previews need.

  python seo_check.py page.html
"""
import argparse
import json
import re
import sys
from collections import Counter
from html.parser import HTMLParser

sys.stdout.reconfigure(encoding="utf-8")
RTL = {"ar", "he", "fa", "ur", "ckb", "ps", "yi", "sd", "ug"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta, self.links, self.heads, self.images, self.ids, self.data, self.anchors = {}, {}, [], [], [], [], []
        self.lang = self.dir = self.title = None
        self.words, self.hold, self.skip, self.titles, self.svg = [], [], 0, 0, 0

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if a.get("id"):
            self.ids.append(a["id"])
        if tag == "html":
            self.lang, self.dir = a.get("lang"), a.get("dir")
        elif tag == "meta":
            name = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if name:
                self.meta.setdefault(name, a.get("content", "").strip())
        elif tag == "link":
            for r in a.get("rel", "").lower().split():
                self.links.setdefault(r, []).append(a.get("href", ""))
        elif tag == "img":
            self.images.append((a.get("src", ""), a.get("alt")))
            for h in self.hold:
                h[1].append(a.get("alt") or "")
        elif tag == "svg":
            self.svg += 1
        elif tag in ("script", "style", "noscript", "template"):
            self.skip += 1
            if a.get("type", "").lower() == "application/ld+json":
                self.hold.append(["ld", []])
        if re.fullmatch(r"h[1-6]|a|title", tag) and not self.svg:
            self.hold.append([tag, [a.get("aria-label", "")] if tag == "a" else [], a])

    def handle_endtag(self, tag):
        if tag == "svg":
            self.svg = max(self.svg - 1, 0)
        if tag in ("script", "style", "noscript", "template"):
            self.skip = max(self.skip - 1, 0)
            tag = "ld" if self.hold and self.hold[-1][0] == "ld" else tag
        for i in range(len(self.hold) - 1, -1, -1):
            if self.hold[i][0] == tag:
                item = self.hold.pop(i)
                text = " ".join("".join(item[1]).split()) if tag != "ld" else "".join(item[1])
                if tag == "title":
                    self.titles += 1
                    self.title = self.title or text
                elif tag == "ld":
                    self.data.append(text)
                elif tag == "a":
                    self.anchors.append((text, item[2]))
                else:
                    self.heads.append((int(tag[1]), text))
                break

    def handle_data(self, text):
        for h in self.hold:
            if h[0] != "ld" or h is self.hold[-1]:
                h[1].append(text)
        if not self.skip and not any(h[0] == "title" for h in self.hold):
            self.words += text.split()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    a = p.parse_args()
    page = Page()
    page.feed(open(a.file, encoding="utf-8-sig", errors="replace").read())
    bad, tips, m = [], [], page.meta
    if not page.title:
        bad.append("there is no title")
    elif not 15 <= len(page.title) <= 65:
        tips.append(f"the title has {len(page.title)} characters; 15 to 65 are usually shown in full")
    if page.titles > 1:
        tips.append(f"{page.titles} title tags; only the first counts")
    d = m.get("description")
    if not d:
        bad.append("there is no meta description")
    elif not 50 <= len(d) <= 165:
        tips.append(f"the description has {len(d)} characters; 50 to 165 work best")
    if "noindex" in m.get("robots", "").lower() + m.get("googlebot", "").lower():
        bad.append("noindex: search engines are told to leave this page out")
    ones = [t for n, t in page.heads if n == 1]
    if len(ones) != 1:
        bad.append("there is no main heading (h1)" if not ones else f"{len(ones)} main headings (h1); use one")
    for (x, _), (y, t) in zip(page.heads, page.heads[1:]):
        if y > x + 1:
            tips.append(f"heading levels jump from h{x} to h{y} at '{t[:50]}'")
            break
    if any(not t for _, t in page.heads):
        tips.append("there is an empty heading")
    lost = [s for s, alt in page.images if alt is None]
    if lost:
        bad.append(f"{len(lost)} of {len(page.images)} images have no alt text, such as {lost[0][:60] or '(no src)'}")
    lang = (page.lang or "").lower().split("-")[0]
    if not lang:
        bad.append("the page does not name its language (html lang)")
    elif lang in RTL and (page.dir or "").lower() != "rtl":
        bad.append(f"the language is {lang}, but html has no dir=\"rtl\"")
    if "viewport" not in m:
        bad.append("no viewport tag, so phones show a tiny page")
    canonical = page.links.get("canonical", [])
    if len(canonical) > 1:
        bad.append(f"{len(canonical)} canonical links; only one is allowed")
    elif not canonical:
        tips.append("no canonical link; add one if the page can be reached under several addresses")
    elif not canonical[0].startswith("http"):
        tips.append("the canonical link should be a full address starting with https://")
    missing = [x for x in ("og:title", "og:description", "og:image") if not m.get(x)]
    if missing:
        tips.append(f"link previews in chats lack {', '.join(missing)}")
    elif not m["og:image"].startswith("http"):
        bad.append("og:image must be a full address, or the preview picture stays empty")
    for text in page.data:
        try:
            json.loads(text)
        except ValueError as e:
            bad.append(f"structured data is not valid JSON: {e}")
    empty = [x for t, x in page.anchors if not t.strip() and x.get("href")]
    if empty:
        bad.append(f"{len(empty)} links have no text, such as the one to {empty[0]['href'][:60]}")
    vague = Counter(t.lower() for t, _ in page.anchors if re.fullmatch(r"(click )?here|read more|more|link|اضغط هنا|هنا|المزيد|hier|mehr", t.strip(), re.I))
    if vague:
        tips.append("links that say nothing on their own: " + ", ".join(f"'{t}' ({n})" for t, n in vague.most_common(3)))
    twice = [i for i, n in Counter(page.ids).items() if n > 1]
    if twice:
        tips.append(f"ids used twice: {', '.join(twice[:5])}")
    if len(page.words) < 100:
        tips.append(f"only {len(page.words)} words of text in the HTML" + ("; JavaScript may add the rest too late" if len(page.words) < 30 else ""))
    print(f"title: {page.title or '-'}\n{len(page.words)} words, {len(page.heads)} headings, {len(page.images)} images, {len(page.anchors)} links\n")
    print("\n".join([f"PROBLEM  {x}" for x in bad] + [f"tip      {x}" for x in tips]) or "Nothing missing.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
