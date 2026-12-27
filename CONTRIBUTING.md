# Helping · المساعدة

**You found a mistake, or something does not work in your country or language?**
[Open an issue](https://github.com/zaied11/tested-agent-skills/issues/new/choose), in any language. An invented example that shows the same mistake helps
most. Issues are public, so leave out names, account numbers and passwords. For a security problem write only that you found one, and you will get
a private way to send the details.

**You want to change a skill or add one?** Send a pull request. This is what the tests look for:

1. A skill is a folder with a `SKILL.md`: a name, a description of 80 to 260 characters that says when to use it, and steps in plain English.
2. The exact part is done by a small program in `scripts/`: Python 3.9 or later, no packages, no network, and results go to a new file. Tables and
   documents are read and written with the files in `shared/`, so that Excel, Word and old encodings work everywhere.
3. It works for people everywhere: other alphabets and digits, 1.234,50 and 1,234.50, day or month first, any currency. Where it knows only some
   languages, it says so.
4. Every command in the instructions works as it is written.
5. A new test shows the case that was wrong before.

```
python -m pip install pytest babel==2.19.0 tzdata==2026.6 jdatetime openpyxl
python -m pytest
python make_zips.py
python make_world_tables.py
python make_check_tables.py
```

Every skill has to work alone, so `make_zips.py` copies what a program needs from `shared/` beside it and rebuilds the downloads. Change `shared/`, never the
copies, and run it after every change. `make_world_tables.py` and `make_check_tables.py` write the
tables of the text editions in `directory/world` and `directory/checks`. What you send is published under the
[MIT license](LICENSE).

## بالعربية

**وجدت خطأ، أو لم يعمل شيء بلغتك أو في بلدك؟** [اكتب لنا هنا](https://github.com/zaied11/tested-agent-skills/issues/new/choose) بأي لغة. أفضل ما يساعدنا
مثال مخترع يظهر الخطأ نفسه. الصفحة عامة، فلا تكتب أسماء ولا أرقام حسابات ولا كلمات مرور. وإذا وجدت ثغرة أمنية فاكتب أنك وجدتها دون تفاصيل، ونعطيك
طريقة خاصة لإرسالها.

**تريد تعديل مهارة أو إضافة مهارة؟** أرسل Pull request. تنظر الاختبارات في خمسة أمور: وصف واضح يقول متى تُستعمل المهارة، وبرنامج صغير بلا حزم ولا
اتصال بالإنترنت، وأن تعمل بكل لغات العالم وأرقامه وعملاته، وأن يعمل كل أمر كما هو مكتوب، واختبار جديد للحالة التي كانت خاطئة.
