#!/usr/bin/env python3
"""Build a self-marking multiple-choice quiz as one HTML file.

  python build_quiz.py quiz.csv -o quiz.html --title "Chapter 3" --lang en

Columns: question, correct, wrong1, wrong2, wrong3 (more are allowed), explanation
"""
import argparse
import csv
import html
import io
import json
import sys

sys.stdout.reconfigure(encoding="utf-8")
WORDS = {
    "en": ["Check answers", "Try again", "right", "Right answer:", "Answer every question first."],
    "ar": ["تحقق من الإجابات", "حاول مرة أخرى", "صحيحة", "الإجابة الصحيحة:", "أجب عن كل الأسئلة أولًا."],
    "de": ["Antworten prüfen", "Noch einmal", "richtig", "Richtige Antwort:", "Beantworte zuerst alle Fragen."],
    "fr": ["Vérifier", "Recommencer", "bonnes réponses", "Bonne réponse :", "Réponds d'abord à toutes les questions."],
    "es": ["Comprobar", "Otra vez", "correctas", "Respuesta correcta:", "Responde primero a todas las preguntas."],
}
PAGE = """<!DOCTYPE html>
<html lang="@LANG@" dir="@DIR@">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@TITLE@</title>
<style>
:root{--ink:#1c2430;--soft:#5b6675;--paper:#f6f7f9;--card:#fff;--line:#d5dae1;--main:#1f5fbf;--good:#17713a;--bad:#b3261e}
@media(prefers-color-scheme:dark){:root{--ink:#e8ebf0;--soft:#a5afbd;--paper:#14181e;--card:#1d232b;--line:#39424e;--main:#8db8ff;--good:#7dd89b;--bad:#ff9d94}}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:1.05rem/1.6 system-ui,"Segoe UI",Tahoma,sans-serif}
main{max-width:42rem;margin:auto;padding:1.5rem 1rem 4rem}
h1{font-size:1.6rem;line-height:1.3}
fieldset{background:var(--card);border:1px solid var(--line);border-radius:12px;margin:0 0 1rem;padding:1rem;min-width:0}
legend{font-weight:600;padding:0 .3rem}
label{display:flex;gap:.7rem;align-items:flex-start;padding:.6rem .5rem;border-radius:8px;cursor:pointer}
label:hover{background:var(--paper)}
input{margin:.35rem 0 0;flex:none;width:1.1rem;height:1.1rem;accent-color:var(--main)}
.note{margin:.6rem .5rem 0;padding-inline-start:.8rem;border-inline-start:3px solid var(--line)}
.good{border-color:var(--good)}.bad{border-color:var(--bad)}
.good strong{color:var(--good)}.bad strong{color:var(--bad)}
button{font:inherit;font-weight:600;padding:.7rem 1.4rem;border-radius:10px;border:2px solid var(--main);background:var(--main);color:var(--card);cursor:pointer}
button:focus-visible,input:focus-visible{outline:3px solid var(--main);outline-offset:3px}
#result{font-size:1.2rem;font-weight:600;min-height:2rem;margin:1rem 0}
</style>
</head>
<body>
<main>
<h1>@TITLE@</h1>
<form id="quiz"></form>
<p id="result" role="status"></p>
<button id="go" type="button"></button>
</main>
<script>
const items = @DATA@, words = @WORDS@;
const form = document.getElementById("quiz"), result = document.getElementById("result"), go = document.getElementById("go");
const el = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };
const mix = list => { const a = [...list]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
let done = false;
function start() {
  done = false; form.replaceChildren(); result.textContent = ""; go.textContent = words[0];
  mix(items).forEach((q, n) => {
    const box = el("fieldset"); box.item = q;
    box.append(el("legend", (n + 1) + ". " + q.q));
    mix([q.a, ...q.w]).forEach(text => {
      const label = el("label"), input = el("input");
      input.type = "radio"; input.name = "q" + n; input.value = text;
      label.append(input, el("span", text)); box.append(label);
    });
    form.append(box);
  });
}
go.onclick = () => {
  if (done) { start(); scrollTo(0, 0); return; }
  const boxes = [...form.children], open = boxes.find(b => !b.querySelector(":checked"));
  if (open) { result.textContent = words[4]; open.querySelector("input").focus(); return; }
  let right = 0;
  boxes.forEach(b => {
    const ok = b.querySelector(":checked").value === b.item.a; right += ok;
    const note = el("p", "", "note " + (ok ? "good" : "bad"));
    note.append(el("strong", ok ? "✓ " : "✗ " + words[3] + " " + b.item.a), ...(ok ? [] : [el("br")]), b.item.e);
    b.append(note); b.querySelectorAll("input").forEach(i => i.disabled = true);
  });
  done = true; result.textContent = right + " / " + items.length + " " + words[2]; go.textContent = words[1];
};
start();
</script>
</body>
</html>
"""


def table(f):
    """Rows of a CSV file. Semicolons and tabs work too, and a short row gets empty cells."""
    text = f.read()
    return csv.DictReader(io.StringIO(text, newline=""), delimiter=max(",;\t", key=text.split("\n", 1)[0].count), restval="")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("-o", "--out", default="quiz.html")
    p.add_argument("--title", default="Quiz")
    p.add_argument("--lang", choices=WORDS, default="en")
    a = p.parse_args()
    with open(a.file, encoding="utf-8-sig", newline="") as f:
        rows = list(table(f))
    if not rows or not {"question", "correct"} <= set(rows[0]):
        sys.exit("error: the file needs the columns question, correct, wrong1, wrong2 and explanation")
    items, errors, longest, seen = [], [], 0, set()
    for n, r in enumerate(rows, 2):
        q, right = (r["question"] or "").strip(), (r["correct"] or "").strip()
        wrong = [v.strip() for k, v in r.items() if k and k.startswith("wrong") and v and v.strip()]
        texts = [x.lower() for x in (right, *wrong)]
        if not q or not right or not wrong:
            errors.append(f"line {n}: needs a question, a correct answer and at least one wrong answer")
        elif len(set(texts)) != len(texts):
            errors.append(f"line {n}: two answers are the same")
        elif q.lower() in seen:
            errors.append(f"line {n}: this question appears twice")
        seen.add(q.lower())
        longest += bool(wrong) and len(right) > 1.15 * max(map(len, wrong), default=0)
        items.append({"q": q, "a": right, "w": wrong, "e": (r.get("explanation") or "").strip()})
    if errors:
        sys.exit("not written, please fix:\n  " + "\n  ".join(errors))
    safe = lambda v: json.dumps(v, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028")
    page = PAGE
    for k, v in (("@LANG@", a.lang), ("@DIR@", "rtl" if a.lang == "ar" else "ltr"), ("@TITLE@", html.escape(a.title)), ("@WORDS@", safe(WORDS[a.lang])), ("@DATA@", safe(items))):
        page = page.replace(k, v)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"{len(items)} questions written to {a.out}")
    if len(items) >= 4 and longest > len(items) / 2:
        print(f"warning: in {longest} of {len(items)} questions the right answer is clearly the longest, so it can be guessed")
    missing = sum(not i["e"] for i in items)
    if missing:
        print(f"note: {missing} questions have no explanation")


if __name__ == "__main__":
    try:
        main()
    except (UnicodeDecodeError, csv.Error):
        sys.exit("error: the file is not UTF-8 text. Save it again as UTF-8 (in Excel: CSV UTF-8)")
    except OSError as e:
        sys.exit(f"error: {e.strerror or e}: {e.filename or ''}")
