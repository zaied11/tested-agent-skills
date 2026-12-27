#!/usr/bin/env python3
"""Keep the questions and answers of a plan in one file, so that nothing is forgotten when the conversation ends.

  python plan.py plan.md new "Open a coffee shop"
  python plan.py plan.md ask place "Where?" --advice "Near the station: 4,000 people pass every day" --why "decides rent and guests"
  python plan.py plan.md ask rent "What may the rent be?" --after place --advice "1,200 a month"
  python plan.py plan.md answer place "Market street"
  python plan.py plan.md                      what can be asked now, what is open, what does not fit together
  python plan.py plan.md page plan.html       the plan as a page to print or send

The file is plain Markdown; people can read and change it themselves.
"""
import argparse
import html
import re
import sys
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import MILS, dates, number

FIELDS = ("After", "Why", "Advice", "Answer", "Changed", "Doubt")
VAGUE = re.compile(r"\b(soon|later|maybe|perhaps|probably|some|several|many|a lot|cheap|fast|quickly|good|nice|enough|etc|and so on|asap|somehow|sometime|we will see|not sure|don't know|flexible|as needed|reasonable|user.friendly|modern|"
                   r"bald|später|vielleicht|irgendwann|irgendwie|ungefähr|günstig|schnell|genug|usw|pronto|luego|quizás?|tal vez|barato|rápido|bastante|bientôt|plus tard|peut-être|bon marché|vite|assez|em breve|talvez|depois|logo|forse|presto|dopo|abbastanza|"
                   r"скоро|потом|может быть|наверное|дёшево|быстро|достаточно|yakında|belki|sonra|ucuz|segera|nanti|mungkin|murah|cukup)\b|قريبا|لاحقا|ربما|بعدين|رخيص|بسرعة|كافي|إن شاء الله نشوف|以后|也许|可能|便宜|尽快|そのうち|たぶん|안되면|나중에|아마", re.I)


class Plan:
    def __init__(self, path):
        self.path, self.title, self.head, self.items = Path(path), "", [], {}
        if self.path.exists():
            raw = self.path.read_bytes()
            try:
                self.load(raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"))
            except UnicodeDecodeError:
                sys.exit(f"error: {path} is not a text file in UTF-8; open it in an editor and save it as UTF-8")

    def load(self, text):
        now = None
        for n, line in enumerate(text.splitlines(), 1):
            m = re.match(r"##\s+(.*?)\s*\{#([\w.-]+)\}\s*$", line)
            if line.startswith("# ") and not self.title:
                self.title = line[2:].strip()
            elif m:
                if m[2] in self.items:
                    sys.exit(f"error: line {n}: the name {m[2]} is used twice")
                now = self.items[m[2]] = {"Question": m[1], "At": n}
                last = None
            elif line.startswith("## "):
                sys.exit(f"error: line {n}: this question has no name; write it like this: ## Where? {{#place}}")
            elif now is not None:
                f = re.match(r"-\s+\*\*(\w+):\*\*\s*(.*)$", line)
                if f and f[1] in FIELDS:
                    now[f[1]], last = f[2].strip(), f[1]
                elif line.strip() and last:
                    now[last] += "\n" + line.strip()
            elif line.strip():
                self.head.append(line)
        for name, q in self.items.items():
            for other in self.after(name):
                if other not in self.items:
                    sys.exit(f"error: {name} comes after {other}, which is not in the plan")
        for name in self.items:
            self.circle(name)

    def after(self, name):
        return [x for x in re.split(r"[,\s]+", self.items[name].get("After", "")) if x]

    def circle(self, name):
        seen, queue = set(), self.after(name)
        while queue:
            x = queue.pop()
            if x == name:
                sys.exit(f"error: {name} waits for itself; correct the lines \"After\"")
            if x not in seen:
                seen.add(x)
                queue += self.after(x)

    def below(self, name):
        """Every question that depends on this one, directly or not."""
        out, queue = [], [name]
        while queue:
            x = queue.pop(0)
            for other in self.items:
                if x in self.after(other) and other not in out:
                    out.append(other)
                    queue.append(other)
        return out

    def answered(self, name):
        return bool(self.items[name].get("Answer")) and not self.items[name].get("Doubt")

    def ready(self):
        """Questions that can be asked now: everything they depend on is settled. Those that decide most come first."""
        return sorted((n for n in self.items if not self.answered(n) and all(map(self.answered, self.after(n)))), key=lambda n: -len(self.below(n)))

    def save(self):
        out = [f"# {self.title or 'Plan'}", ""] + (self.head + [""] if self.head else [])
        for name, q in self.items.items():
            out.append(f"## {q['Question']} {{#{name}}}")
            out += [f"- **{f}:** " + q[f].replace("\n", "\n  ") for f in FIELDS if q.get(f)] + [""]
        self.path.write_text("\n".join(out), encoding="utf-8")


def amounts(text):
    """{unit: [(value, as written)]} of the numbers in an answer that carry a unit or currency."""
    out = {}
    for m in re.finditer(r"([$€£¥₹₺₽₩]|\b[A-Z]{3}\s)?\s?(\d[\d.,'’ \u00a0\u202f٬٫]*\d|\d|[٠-٩۰-۹][٠-٩۰-۹٬٫]*)\s?([^\W\d_]{1,12}|[$€£¥₹₺₽₩%])?", text):
        unit = (m[1] or m[3] or "").strip().casefold()
        try:
            whole = re.fullmatch(r"\d{1,3}(?:[.,٬]\d{3})+", m[2]) and not MILS.search(unit)  # 9.500 of anything is 9500 here, except in countries with three decimals
            value = number(re.sub(r"[.,٬]", "", m[2]) if whole else m[2])
        except (ValueError, ArithmeticError):
            continue
        if unit and value is not None:
            out.setdefault({"€": "eur", "$": "usd", "£": "gbp", "euros": "eur", "euro": "eur", "dollars": "usd"}.get(unit, unit), []).append((value, m[0].strip()))
    return out


def day(text):
    m = re.search(r"\d{4}-\d{1,2}-\d{1,2}|\d{1,2}[./]\d{1,2}[./]\d{4}|\d{1,2}\.?\s+[^\W\d_]{3,}\.?\s+\d{4}|[^\W\d_]{3,}\s+\d{1,2},?\s+\d{4}", text)
    return dates([m[0]])[0][0] if m else None


def doubts(plan):
    """What does not fit together: open doubts, vague answers, a sum above its limit, a day that is over."""
    out = []
    for name, q in plan.items.items():
        a = q.get("Answer", "")
        if q.get("Doubt"):
            out.append(f"{name}: answered before {q['Doubt']} changed; ask again whether \"{a[:70]}\" still holds")
        elif a and VAGUE.search(a) and not re.search(r"\d", a):
            out.append(f"{name}: \"{VAGUE.search(a)[0]}\" cannot be checked; ask for a number, a name or a date")
    limits = [(n, u, max(v for v, _ in vs), next(t for _, t in vs)) for n, q in plan.items.items() if re.search(r"\b(budget|limit|maximum|max|at most|total|höchstens|gesamt|presupuesto|máximo|orçamento|plafond|maximum|totale?|бюджет|максимум|bütçe|anggaran)\b|ميزانية|الحد الأقصى|المبلغ الكلي|预算|予算|예산", q["Question"] + " " + name, re.I)
              for u, vs in amounts(q.get("Answer", "")).items()]
    for n, unit, limit, text in limits:
        parts = [(m, sum(v for v, _ in amounts(q.get("Answer", "")).get(unit, []))) for m, q in plan.items.items() if m != n and n in plan.after(m)]
        parts = [(m, v) for m, v in parts if v]
        total = sum(v for _, v in parts)
        if len(parts) > 1 and total > limit:
            out.append(f"{n}: the parts ({', '.join(m for m, _ in parts)}) add up to {total:,} {unit}, more than {text}")
        elif len(parts) == 1 and total > limit:
            out.append(f"{parts[0][0]}: {total:,} {unit} is more than {text} in {n}")
    when = {n: day(q.get("Answer", "")) for n, q in plan.items.items()}
    for n in plan.items:
        if when[n] and when[n] < date.today() and not re.search(r"\b(since|was|began|seit|desde|depuis)\b", plan.items[n].get("Answer", ""), re.I):
            out.append(f"{n}: {when[n]} is in the past")
    return out


def status(plan):
    ready, all_ = plan.ready(), len(plan.items)
    done = sum(map(plan.answered, plan.items))
    print(f"{plan.title or 'Plan'}: {done} of {all_} questions settled")
    if ready:
        print("\nask now:")
        for i, n in enumerate(ready, 1):
            q = plan.items[n]
            below = plan.below(n)
            print(f"  {i}. {q['Question']}  [{n}]" + (f"  ({len(below)} more depend on it)" if below else ""))
            for f in ("Why", "Advice"):
                if q.get(f):
                    print(f"     {f.lower()}: {q[f]}")
            if q.get("Doubt"):
                print(f"     answer so far: {q['Answer']}")
    waiting = [n for n in plan.items if not plan.answered(n) and n not in ready]
    if waiting:
        print("\nlater: " + ", ".join(f"{n} (waits for {', '.join(x for x in plan.after(n) if not plan.answered(x))})" for n in waiting))
    found = doubts(plan)
    if found:
        print("\ndoes not fit:")
        for x in found:
            print(f"  - {x}")
    if all_ and done == all_ and not found:
        print("\nEverything is settled. Show the page to the user before anything is done.")
    return 1 if ready or waiting or found else 0


def page(plan, target):
    esc = lambda t: html.escape(t).replace("\n", "<br>")
    open_ = [n for n in plan.items if not plan.answered(n)]
    rows = "".join(f'<section><h2 dir="auto">{esc(q["Question"])}</h2><p dir="auto" class="{"" if plan.answered(n) else "open"}">{esc(q.get("Answer") or "…")}</p>' + (f'<p dir="auto" class="why">{esc(q["Why"])}</p>' if q.get("Why") else "")
                   + (f'<p dir="auto" class="why">{esc(q["Changed"])}</p>' if q.get("Changed") else "") + "</section>" for n, q in plan.items.items())
    problems = doubts(plan)
    target.write_text(f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(plan.title)}</title><style>body{{font:17px/1.6 system-ui,sans-serif;max-width:44rem;margin:2rem auto;padding:0 1rem;color:#1b1b1b;background:#fff}}'
                      "h1{font-size:1.8rem;line-height:1.25}h2{font-size:1rem;margin:0;color:#555;font-weight:600}section{border-top:1px solid #ddd;padding:.8rem 0;break-inside:avoid}p{margin:.2rem 0;font-size:1.1rem}.why{font-size:.9rem;color:#555}.open{color:#a33}aside{background:#fff3cd;padding:.6rem 1rem;margin:1rem 0}"
                      f'</style></head><body><h1 dir="auto">{esc(plan.title)}</h1><p class="why">{date.today().isoformat()} · {len(plan.items) - len(open_)}/{len(plan.items)}</p>' + (f'<aside dir="auto">{"<br>".join(map(esc, problems))}</aside>' if problems else "") + rows + "</body></html>", encoding="utf-8")
    print(f"written to {target}: {len(plan.items) - len(open_)} answers, {len(open_)} open")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("plan", help="the file with the plan, such as plan.md")
    s = p.add_subparsers(dest="what")
    q = s.add_parser("new", help="begin a plan")
    q.add_argument("title")
    q = s.add_parser("ask", help="add or change a question")
    q.add_argument("name", help="a short name for the question, such as rent")
    q.add_argument("question")
    q.add_argument("--after", nargs="+", default=[], metavar="NAME", help="questions that have to be settled first")
    q.add_argument("--advice", default="", help="what you would answer, and why")
    q.add_argument("--why", default="", help="what depends on it")
    q = s.add_parser("answer", help="write down or change an answer")
    q.add_argument("name")
    q.add_argument("answer")
    q = s.add_parser("drop", help="take a question out")
    q.add_argument("name")
    q = s.add_parser("page", help="write a page to print or send")
    q.add_argument("target")
    a = p.parse_args()
    plan = Plan(a.plan)
    if a.what == "new":
        if plan.items:
            sys.exit(f"error: {a.plan} already holds a plan; choose another name")
        plan.title = a.title
        plan.save()
        return print(f"began {a.plan}")
    if not Path(a.plan).exists():
        sys.exit(f"error: {a.plan} does not exist; begin with: new \"title\"")
    if a.what in ("answer", "drop") and a.name not in plan.items:
        sys.exit(f"error: there is no question {a.name}; there are: {', '.join(plan.items) or 'none'}")
    if a.what == "ask":
        if not re.fullmatch(r"[\w.-]+", a.name):
            sys.exit("error: the name of a question is one word, such as rent or opening-day")
        after = [x for y in a.after for x in y.split(",") if x]
        missing = [x for x in after if x not in plan.items]
        if missing:
            sys.exit(f"error: there is no question {', '.join(missing)}")
        q = plan.items.setdefault(a.name, {})
        q["Question"] = " ".join(a.question.split())
        q.update({k: v for k, v in (("After", ", ".join(after)), ("Why", a.why), ("Advice", a.advice)) if v})
        plan.circle(a.name)
        plan.save()
        print(f"{a.name}: " + ("can be asked now" if a.name in plan.ready() else "waits for " + ", ".join(x for x in after if not plan.answered(x)) if not plan.answered(a.name) else "changed"))
    elif a.what == "answer":
        q = plan.items[a.name]
        old = q.get("Answer")
        q["Answer"] = a.answer.strip()
        q.pop("Doubt", None)
        again = []
        if old and old != q["Answer"]:
            q["Changed"] = f"{date.today().isoformat()}, before: {old}"
            for n in plan.below(a.name):
                if plan.items[n].get("Answer") and not plan.items[n].get("Doubt"):
                    plan.items[n]["Doubt"] = a.name
                    again.append(n)
        plan.save()
        print(f"{a.name}: written down" + (f". It was \"{old}\" before, so ask again about: {', '.join(again)}" if again else ""))
        for x in doubts(plan):
            if x.startswith(f"{a.name}:") or f"({a.name}" in x or f"in {a.name}" in x:
                print(f"  {x}")
    elif a.what == "drop":
        used = [n for n in plan.items if a.name in plan.after(n)]
        if used:
            sys.exit(f"error: {', '.join(used)} depend{'s' * (len(used) == 1)} on {a.name}; change that first")
        del plan.items[a.name]
        plan.save()
        print(f"{a.name}: taken out")
    elif a.what == "page":
        page(plan, Path(a.target))
    else:
        sys.exit(status(plan))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
