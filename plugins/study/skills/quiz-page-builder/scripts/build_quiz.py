#!/usr/bin/env python3
"""Build a self-marking multiple-choice quiz as one HTML file.

  python build_quiz.py quiz.csv -o quiz.html --title "Chapter 3" --lang en
  python build_quiz.py quiz.csv --lang cy --words "Gwirio|Eto|yn gywir|Ateb cywir:|Atebwch bob cwestiwn yn gyntaf."      any other language

Columns: question, correct, wrong1, wrong2, wrong3 (more are allowed), explanation
"""
import argparse
import csv
import html
import io
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
WORDS = {
    "en": ["Check answers", "Try again", "right", "Right answer:", "Answer every question first."],
    "ar": ["تحقق من الإجابات", "حاول مرة أخرى", "صحيحة", "الإجابة الصحيحة:", "أجب عن كل الأسئلة أولًا."],
    "bn": ["উত্তর যাচাই করুন", "আবার চেষ্টা করুন", "সঠিক", "সঠিক উত্তর:", "আগে সব প্রশ্নের উত্তর দিন।"],
    "cs": ["Zkontrolovat odpovědi", "Zkusit znovu", "správně", "Správná odpověď:", "Nejdřív odpovězte na všechny otázky."],
    "da": ["Tjek svarene", "Prøv igen", "rigtige", "Rigtigt svar:", "Svar på alle spørgsmål først."],
    "de": ["Antworten prüfen", "Noch einmal", "richtig", "Richtige Antwort:", "Beantworte zuerst alle Fragen."],
    "el": ["Έλεγχος απαντήσεων", "Ξανά", "σωστές", "Σωστή απάντηση:", "Απαντήστε πρώτα σε όλες τις ερωτήσεις."],
    "es": ["Comprobar", "Otra vez", "correctas", "Respuesta correcta:", "Responde primero a todas las preguntas."],
    "fa": ["بررسی پاسخ‌ها", "دوباره", "درست", "پاسخ درست:", "اول به همهٔ پرسش‌ها پاسخ دهید."],
    "fi": ["Tarkista vastaukset", "Yritä uudelleen", "oikein", "Oikea vastaus:", "Vastaa ensin kaikkiin kysymyksiin."],
    "fil": ["Suriin ang mga sagot", "Subukan muli", "tama", "Tamang sagot:", "Sagutin muna ang lahat ng tanong."],
    "fr": ["Vérifier", "Recommencer", "bonnes réponses", "Bonne réponse :", "Réponds d'abord à toutes les questions."],
    "he": ["בדיקת התשובות", "לנסות שוב", "נכונות", "התשובה הנכונה:", "יש לענות קודם על כל השאלות."],
    "hi": ["उत्तर जाँचें", "फिर से कोशिश करें", "सही", "सही उत्तर:", "पहले सभी प्रश्नों के उत्तर दें।"],
    "hu": ["Válaszok ellenőrzése", "Újra", "helyes", "Helyes válasz:", "Előbb válaszolj minden kérdésre."],
    "id": ["Periksa jawaban", "Coba lagi", "benar", "Jawaban yang benar:", "Jawab semua pertanyaan dulu."],
    "it": ["Controlla le risposte", "Riprova", "corrette", "Risposta corretta:", "Rispondi prima a tutte le domande."],
    "ja": ["答え合わせ", "もう一度", "問正解", "正解：", "先にすべての問題に答えてください。"],
    "ko": ["정답 확인", "다시 풀기", "정답", "정답:", "먼저 모든 문제에 답하세요."],
    "ms": ["Semak jawapan", "Cuba lagi", "betul", "Jawapan yang betul:", "Jawab semua soalan dahulu."],
    "nl": ["Antwoorden controleren", "Opnieuw", "goed", "Juiste antwoord:", "Beantwoord eerst alle vragen."],
    "no": ["Sjekk svarene", "Prøv igjen", "riktige", "Riktig svar:", "Svar på alle spørsmålene først."],
    "pl": ["Sprawdź odpowiedzi", "Jeszcze raz", "poprawnych", "Poprawna odpowiedź:", "Najpierw odpowiedz na wszystkie pytania."],
    "pt": ["Verificar respostas", "Tentar de novo", "certas", "Resposta certa:", "Responda primeiro a todas as perguntas."],
    "ro": ["Verifică răspunsurile", "Încearcă din nou", "corecte", "Răspuns corect:", "Răspunde mai întâi la toate întrebările."],
    "ru": ["Проверить ответы", "Ещё раз", "правильно", "Правильный ответ:", "Сначала ответьте на все вопросы."],
    "sv": ["Rätta svaren", "Försök igen", "rätt", "Rätt svar:", "Svara på alla frågor först."],
    "sw": ["Angalia majibu", "Jaribu tena", "sahihi", "Jibu sahihi:", "Jibu maswali yote kwanza."],
    "th": ["ตรวจคำตอบ", "ลองอีกครั้ง", "ข้อถูก", "คำตอบที่ถูก:", "กรุณาตอบทุกข้อก่อน"],
    "tr": ["Cevapları kontrol et", "Tekrar dene", "doğru", "Doğru cevap:", "Önce bütün soruları cevaplayın."],
    "uk": ["Перевірити відповіді", "Ще раз", "правильно", "Правильна відповідь:", "Спочатку дайте відповідь на всі запитання."],
    "ur": ["جوابات چیک کریں", "دوبارہ کوشش کریں", "درست", "درست جواب:", "پہلے تمام سوالوں کے جواب دیں۔"],
    "vi": ["Kiểm tra đáp án", "Làm lại", "đúng", "Đáp án đúng:", "Hãy trả lời tất cả các câu hỏi trước."],
    "zh": ["检查答案", "再试一次", "题正确", "正确答案：", "请先回答所有问题。"],
    "zh-Hant": ["檢查答案", "再試一次", "題正確", "正確答案：", "請先回答所有問題。"],
}
RTL = {"ar", "he", "fa", "ur", "ps", "sd", "ug", "yi", "ckb", "dv"}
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
    p.add_argument("--lang", default="en", help="language of the buttons, such as " + ", ".join(WORDS))
    p.add_argument("--words", help="for any other language: the five English texts above, translated and joined with |")
    a = p.parse_args()
    words = [w.strip() for w in a.words.split("|")] if a.words else WORDS.get("zh-Hant" if re.match("zh-(Hant|TW|HK|MO)", a.lang) else a.lang) or WORDS.get(a.lang.split("-")[0])
    if not re.fullmatch(r"[a-z]{2,3}(-[A-Za-z0-9]{2,8})*", a.lang) or not words or len(words) != 5 or not all(words):
        sys.exit("error: this language needs --lang CODE and --words with five texts joined by |: " + " | ".join(WORDS["en"]))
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
    for k, v in (("@LANG@", a.lang), ("@DIR@", "rtl" if a.lang.split("-")[0] in RTL else "ltr"), ("@TITLE@", html.escape(a.title)), ("@WORDS@", safe(words)), ("@DATA@", safe(items))):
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
