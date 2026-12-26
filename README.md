# مهارات مُختبَرة · Tested Agent Skills

50 مهارة مجانية لـ Claude ولغيره من وكلاء الذكاء الاصطناعي. الذكاء الاصطناعي يكتب جيدًا، لكنه قد يخطئ عندما يعدّ ويحسب، لذلك تعطي كل مهارة الجزء الدقيق لبرنامج صغير.

50 free skills for Claude and other AI agents. An AI writes well, but it can slip when it has to count, so every skill hands the exact part to a small program.

[الصفحة بالعربية وحدها](README.ar.md)

- **مُختبَرة.** كل أمر في التعليمات تشغّله الاختبارات كما هو مكتوب.
- **تحفظ خصوصيتك.** البرامج لا تتصل بالإنترنت، وتكتب النتيجة في ملف جديد.
- **بسيطة.** تحتاج إلى Python 3.9 أو أحدث، والاحتياجات الإضافية مذكورة عند المهارة.

<!-- -->

- **Tested.** Every command in the instructions is run by the tests exactly as it is written.
- **Private.** The programs make no network calls and write results to new files.
- **Simple.** They need Python 3.9 or later; extra needs are named below.

## التثبيت · Install

**على موقع Claude:** نزّل ملف ZIP للمهارة، ثم افتح claude.ai/plugins واختر Add ثم Upload plugin.

**Claude on the web:** download a skill's ZIP, open [claude.ai/plugins](https://claude.ai/plugins), choose Add, then Upload plugin.

**Claude Code:**

```
/plugin marketplace add zaied11/tested-agent-skills
/plugin install tested-shop-tools@tested-agent-skills
```

**في Cursor وCodex وغيرهما من الوكلاء التي تقرأ SKILL.md:**

**Cursor, Codex and other agents that read SKILL.md:**

```
npx skills add zaied11/tested-agent-skills --skill loan-planner
```

خذ ما ستستعمله فقط، ثم اطلب بكلماتك العادية وبأي لغة.

Take only what you will use, then ask in your own words, in any language.

## المهارات الخمسون · The 50 skills

اضغط اسم القسم ليفتح شرح مهاراته.

Tap a section name to open it.

<details>
<summary><b>الحياة اليومية · Everyday life</b> (8)</summary>

All of them in Claude Code · كلها معًا: `/plugin install tested-everyday-tools@tested-agent-skills`

#### 1. تقسيم المصاريف المشتركة · Shared expenses

[`shared-expenses-settler`](plugins/everyday-life/skills/shared-expenses-settler/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/shared-expenses-settler.zip)

تعطيها ما دفعه كل شخص ومن يشارك في كل مصروف، فتحسب حصة كل واحد ومن يدفع لمن بأقل عدد من التحويلات. تناسب الرحلات والسكن المشترك والعزائم، بعملة واحدة في كل مرة.

مثال: «دفع علي 90 ألفًا للعشاء وسارة 30 ألفًا للتاكسي، ومعنا حسن أيضًا. من يدفع لمن؟»

Give it what each person paid and who shared each cost. It works out every share and who pays whom with the fewest transfers. For trips, shared flats and parties, one currency at a time.

Example: "Ali paid 90 for dinner and Sara 30 for the taxi; Hasan was there too. Who owes whom?"

#### 2. كاشف الاشتراكات المتكررة · Subscription finder

[`recurring-charges-finder`](plugins/everyday-life/skills/recurring-charges-finder/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/recurring-charges-finder.zip)

تقرأ كشف حسابك أو بطاقتك (ملف CSV لثلاثة أشهر على الأقل) وتستخرج ما يتكرر كل أسبوع أو شهر أو ربع سنة أو سنة، مع تكلفته السنوية وما ارتفع سعره. لا تلغي شيئًا، فالقرار لك.

مثال: «هذا كشف حسابي. ما الاشتراكات التي أدفعها؟»

Reads a bank or card statement (CSV, at least three months) and lists what repeats weekly, monthly, quarterly or yearly, with the yearly cost and price rises. It cancels nothing.

Example: "Here is my statement. Which subscriptions am I paying for?"

#### 3. حاسبة القروض والأقساط · Loan planner

[`loan-planner`](plugins/everyday-life/skills/loan-planner/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/loan-planner.zip)

تحسب القسط الشهري ومجموع الفائدة وأثر الدفع الإضافي، وتكشف النسبة الحقيقية خلف «الفائدة الثابتة» أو الرسوم لتقارن العروض. تفترض أقساطًا متساوية ونسبة لا تتغير، وليست نصيحة مالية.

مثال: «قرض 10 ملايين دينار بفائدة ثابتة 8% لثلاث سنوات. كم الفائدة الحقيقية؟»

Monthly payment, total interest, what paying extra saves, and the true yearly rate behind a flat rate or fees, so two offers can be compared. Fixed rate and equal payments only; not financial advice.

Example: "10,000 at 8% flat over 36 months: what does it really cost?"

#### 4. تعديل مقادير الوصفة · Recipe scaler

[`recipe-scaler`](plugins/everyday-life/skills/recipe-scaler/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/recipe-scaler.zip)

تكبّر الوصفة أو تصغّرها لعدد آخر من الأشخاص أو لصينية بحجم مختلف، بمقادير يمكن قياسها في المطبخ، وتنبهك إلى الملح والخميرة والبيض. لا تحوّل بين الوزن والحجم.

مثال: «هذه الوصفة لأربعة أشخاص. اجعلها لعشرة.»

Scales a recipe to more or fewer servings or another pan size, in amounts a kitchen can measure, and warns about salt, yeast and eggs. It does not convert between weight and volume.

Example: "This serves 4. Make it for 10."

#### 5. صانع ملفات التقويم · Calendar file maker

[`calendar-file-maker`](plugins/everyday-life/skills/calendar-file-maker/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/calendar-file-maker.zip)

تحوّل قائمة مواعيد أو جدول دوام أو محاضرات إلى ملف يفتح في تقويم Google أو Apple أو Outlook، مع المنطقة الزمنية والتكرار والتذكير. على Windows تحتاج إلى حزمة tzdata.

مثال: «محاضراتي كل أحد وثلاثاء الساعة 9 حتى 15 أيار. اجعلها في تقويمي مع تذكير.»

Turns a list of events into an .ics file for Google, Apple or Outlook calendars, with time zones, repeats and reminders. On Windows it needs the tzdata package.

Example: "My classes are Sunday and Tuesday at 9 until 15 May. Put them in my calendar with a reminder."

#### 6. تنظيف خصوصية الصور · Photo privacy cleaner

[`photo-privacy-cleaner`](plugins/everyday-life/skills/photo-privacy-cleaner/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/photo-privacy-cleaner.zip)

تعرض البيانات المخفية داخل الصورة (مكان التصوير والتاريخ ونوع الهاتف) وتزيلها من نسخة جديدة دون إعادة ضغط الصورة. تعمل مع JPEG وPNG وWebP، ولا تخفي ما يظهر في الصورة نفسها كالوجوه وأرقام البيوت.

مثال: «أزل موقع التصوير من هذه الصور قبل أن أنشرها.»

Shows and removes the hidden data in a photo (GPS location, date, phone model) in a new copy, without compressing the picture again. JPEG, PNG and WebP. It cannot hide what the picture itself shows.

Example: "Remove the location from these photos before I post them."

#### 7. كاشف الملفات المكررة · Duplicate file finder

[`duplicate-file-finder`](plugins/everyday-life/skills/duplicate-file-finder/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/duplicate-file-finder.zip)

تجد الملفات المتطابقة في محتواها ولو اختلفت أسماؤها، وتحسب المساحة الضائعة. لا تحذف شيئًا بنفسها، ولا تعدّ الصورة نفسها بحجم آخر نسخة مكررة.

مثال: «في مجلد الصور نسخ كثيرة. ما المكرر منها وكم يأخذ من المساحة؟»

Finds files with identical content, even under different names, and the space they waste. It never deletes anything itself. Only exact copies count.

Example: "What is duplicated in my photos folder, and how much space does it take?"

#### 8. إخفاء البيانات الخاصة · Private data redactor

[`private-data-redactor`](plugins/everyday-life/skills/private-data-redactor/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/private-data-redactor.zip)

تبدّل الإيميلات وأرقام الهواتف والآيبان وأرقام البطاقات والمفاتيح، والأسماء التي تحددها أنت، بعلامات قبل مشاركة النص، ويمكنها إرجاعها لاحقًا. تقلل الخطر ولا تجعل النص مجهول الهوية تمامًا.

مثال: «أخفِ الأسماء والأرقام في هذه الرسالة قبل أن أرسلها للمحاسب.»

Swaps emails, phone numbers, IBANs, card numbers, keys and the names you list for labels such as `[EMAIL_1]` before a text is shared, and can put them back. Text files only; it lowers the risk, it does not make a text anonymous.

Example: "Hide the names and numbers in this letter before I send it on."

</details>

<details>
<summary><b>المحلات الصغيرة · Small shops</b> (7)</summary>

All of them in Claude Code · كلها معًا: `/plugin install tested-shop-tools@tested-agent-skills`

#### 9. نقطة التعادل · Break-even planner

[`break-even-planner`](plugins/small-shop/skills/break-even-planner/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/break-even-planner.zip)

من سعر البيع وتكلفة القطعة والمصاريف الثابتة تحسب كم قطعة يجب أن تبيع لتغطي تكاليفك، وكم قطعة إضافية يكلفك الخصم. تعمل لمنتج واحد أو لمتوسط منتجاتك.

مثال: «أبيع القطعة بـ25 ألفًا وتكلفني 14 ألفًا، ومصاريفي الثابتة مليون و200 ألف شهريًا. كم يجب أن أبيع؟»

From price, unit cost and fixed costs it gives the units you must sell to break even, margin versus markup, and the extra sales a discount needs. One product or one average product.

Example: "I sell at 25, each costs me 14, and fixed costs are 1,200 a month. How many must I sell?"

#### 10. مدقق حساب الفواتير · Invoice math check

[`invoice-math-check`](plugins/small-shop/skills/invoice-math-check/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/invoice-math-check.zip)

تعيد حساب الفاتورة سطرًا سطرًا (الكمية والخصم والضريبة والتقريب) وتدلك على أول رقم خطأ وسببه المرجّح. تفحص الحساب فقط، لا صحة الأسعار ولا قانون الضريبة.

مثال: «هل حساب هذه الفاتورة صحيح؟»

Recalculates an invoice line by line (quantity, discount, tax, rounding) and names the first wrong number and its likely reason. It checks arithmetic, not prices or tax law.

Example: "Is this invoice added up correctly?"

#### 11. تحديث قائمة الأسعار · Price list updater

[`price-list-updater`](plugins/small-shop/skills/price-list-updater/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/price-list-updater.zip)

ترفع أو تخفض أسعار قائمة كاملة أو قسم منها بنسبة أو مبلغ، بتقريب مرتب مثل 250 دينارًا، وتحذرك من ربح صار قليلًا. تكتب ملفًا جديدًا وتحفظ السعر القديم.

مثال: «ارفع أسعار الأحذية 8% وقرّبها إلى 250 دينارًا.»

Changes a whole price list or part of it by a percentage or amount, with clean rounding (such as to 250), warns when a margin gets too small, and keeps the old price in a new file.

Example: "Raise all shoe prices by 8% and round them to 250."

#### 12. مخطط إعادة الطلب · Reorder planner

[`reorder-planner`](plugins/small-shop/skills/reorder-planner/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/reorder-planner.zip)

من سجل مبيعاتك ومخزونك ومدة التوصيل تخبرك ماذا تطلب من المورّد ومتى وكم. تحتاج إلى ملفي CSV، ومبيعات ثلاثة أشهر أو أكثر أفضل.

مثال: «هذه مبيعاتي ومخزوني، والتوصيل 7 أيام. ماذا أطلب الآن؟»

From your sales history, current stock and delivery time it tells you what to reorder, when and how much. It needs two CSV files; three months of sales or more is best.

Example: "Here are my sales and stock; delivery takes 7 days. What should I order now?"

#### 13. جدول المناوبات · Shift planner

[`shift-planner`](plugins/small-shop/skills/shift-planner/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/shift-planner.zip)

تصنع جدول دوام عادلًا لفريق صغير يحترم أيام الإجازة وحدود كل موظف، وتبيّن المناوبات التي لا يغطيها أحد. لا تعرف قانون العمل، فراجع الجدول قبل اعتماده.

مثال: «عندي أربعة موظفين، صباحًا ومساءً، والجمعة عطلة. رتّب جدول الشهر القادم.»

A fair rota for a small team that respects days off and limits, avoids a first shift right after a last one, and shows the gaps nobody can fill. It does not know labor law.

Example: "Four staff, morning and evening shifts, closed on Friday. Plan next month."

#### 14. طول الرسائل النصية · SMS length check

[`sms-length-check`](plugins/small-shop/skills/sms-length-check/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/sms-length-check.zip)

تحسب كم رسالة ستدفع ثمنها فعلًا، وتُظهر الحرف الذي يرفع التكلفة وتقترح صياغة أرخص. الرسالة العربية 70 حرفًا فقط، و67 لكل جزء إذا طالت.

مثال: «سأرسل هذا العرض إلى 2000 زبون. كم رسالة ستُحسب؟»

Counts how many SMS parts a text really costs, shows the character that makes it expensive and a cheaper wording. Arabic and emoji allow 70 characters, or 67 per part in longer texts.

Example: "I am sending this offer to 2,000 customers. How many parts will I pay for?"

#### 15. فحص الآيبان · IBAN check

[`iban-check`](plugins/small-shop/skills/iban-check/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/iban-check.zip)

تتأكد من صحة كتابة الآيبان (الدولة والطول وأرقام التحقق) لرقم واحد أو قائمة كاملة، دون إنترنت. صحة الكتابة لا تعني أن الحساب موجود، ولا تبيّن لمن هو.

مثال: «تأكد من أرقام الآيبان في هذا الملف قبل التحويل.»

Checks that an IBAN is well formed (country, length, check digits), for one number or a whole list, offline. Well formed does not prove the account exists or whose it is.

Example: "Check the IBANs in this file before I pay."

</details>

<details>
<summary><b>الدراسة والبحث · Study and research</b> (6)</summary>

All of them in Claude Code · كلها معًا: `/plugin install tested-study-tools@tested-agent-skills`

#### 16. صانع بطاقات الحفظ · Flashcard builder

[`flashcard-builder`](plugins/study/skills/flashcard-builder/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/flashcard-builder.zip)

تحوّل ملاحظاتك أو فصلًا من كتاب أو قائمة كلمات إلى بطاقات حفظ جيدة، وتفحص أخطاءها الشائعة، وتكتب ملفًا يستورده برنامج Anki مباشرة.

مثال: «اصنع بطاقات حفظ من هذا الفصل.»

Turns notes, a chapter or a word list into good flashcards, checks them for common mistakes and writes a file Anki imports directly.

Example: "Make flashcards from this chapter."

#### 17. مخطط الدراسة · Study planner

[`study-planner`](plugins/study/skills/study-planner/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/study-planner.zip)

توزع المواضيع على الأيام حتى موعد الامتحان: الأصعب أولًا، ثم مراجعة بعد 1 و3 و7 و14 و30 يومًا، وأيام أخيرة للمراجعة العامة. وإذا لم يكفِ الوقت تقول لك ذلك بصراحة.

مثال: «امتحاني 15 شباط وأستطيع ساعتين يوميًا. رتّب هذه المواضيع.»

A day-by-day plan up to the exam: hard topics first, reviews after 1, 3, 7, 14 and 30 days, and the last days for mixed practice. It says so when the time is not enough.

Example: "My exam is on 15 February and I have two hours a day. Plan these topics."

#### 18. مستخرج المفردات · Vocabulary miner

[`vocabulary-miner`](plugins/study/skills/vocabulary-miner/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/vocabulary-miner.zip)

تأخذ ترجمة فيلم أو نصًا باللغة التي تتعلمها، وتستخرج الكلمات الجديدة الأكثر تكرارًا مع جملة مثال لكل منها، وتتجاوز ما تعرفه. جمع صيغ الكلمة الواحدة يعمل للإنجليزية فقط.

مثال: «ما أهم 15 كلمة جديدة في ترجمة هذا الفيلم؟»

Takes a subtitle or text file in the language you are learning and lists the new words by frequency, each with an example sentence, skipping those you know. Word forms are joined for English only.

Example: "What are the 15 most useful new words in this film's subtitles?"

#### 19. صانع الاختبارات · Quiz page builder

[`quiz-page-builder`](plugins/study/skills/quiz-page-builder/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/quiz-page-builder.zip)

تصنع اختبار اختيار من متعدد في صفحة ويب واحدة تصحح نفسها، تعمل دون إنترنت وعلى الهاتف، وبالعربية من اليمين إلى اليسار. للتدريب لا للامتحانات الرسمية، لأن الأجوبة داخل الصفحة.

مثال: «اصنع اختبارًا من عشرة أسئلة على هذا الدرس.»

Builds a multiple-choice quiz as one web page that marks itself, works offline and on phones, also right to left. For practice, not graded exams: the answers are inside the page.

Example: "Make a ten-question quiz on this lesson."

#### 20. مدقق المراجع · Citation checker

[`citation-checker`](plugins/study/skills/citation-checker/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/citation-checker.zip)

تقارن الاستشهادات في متن البحث بقائمة المراجع، فتجد المصدر الناقص أو غير المستخدم أو المختلف في السنة. تقرأ ملفات Word وMarkdown والنص العادي، ولا تحكم هل المصدر يدعم الجملة.

مثال: «طابق مراجع بحثي مع المتن قبل التسليم.»

Compares the citations in a paper with its reference list and finds sources that are missing, unused or have a different year. It cannot tell whether a source supports the sentence.

Example: "Match my references with the text before I submit."

#### 21. حجم عينة التجربة · Pilot size planner

[`pilot-size-planner`](plugins/study/skills/pilot-size-planner/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/pilot-size-planner.zip)

تخبرك كم شخصًا يجب أن يجرّب تطبيقك قبل أن تقول إنه ينجح بنسبة معينة، وماذا تثبت تجربة صغيرة فعلًا: عشرة من عشرة تثبت نحو 74% لا 100%.

مثال: «نجح التطبيق مع 27 شخصًا من 29. ماذا يثبت هذا؟»

How many people must try your app before you can claim a success rate, and what a small test really proves: 10 out of 10 shows about 74%, not 100%.

Example: "It worked for 27 of 29 people. What does that prove?"

</details>

<details>
<summary><b>المكتب والوظائف · Office and jobs</b> (5)</summary>

All of them in Claude Code · كلها معًا: `/plugin install tested-office-tools@tested-agent-skills`

#### 22. وقت الاجتماع بين الدول · Meeting time finder

[`meeting-time-finder`](plugins/office/skills/meeting-time-finder/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/meeting-time-finder.zip)

تجد أوقاتًا تناسب أشخاصًا في مناطق زمنية مختلفة حسب ساعات عمل كل منهم وعطلته، وتنبهك إلى تغيير التوقيت الصيفي. لا تعرف العطل الرسمية.

مثال: «اجتماع 45 دقيقة بين بغداد وبرلين ونيويورك. متى يكون؟»

Finds meeting times across time zones with each person's hours and weekend, and warns about clock changes. It does not know public holidays.

Example: "A 45-minute call between Baghdad, Berlin and New York: when?"

#### 23. حاسبة أيام العمل · Workday calculator

[`workday-calculator`](plugins/office/skills/workday-calculator/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/workday-calculator.zip)

تعدّ أيام العمل بين تاريخين، أو تجد التاريخ بعد عدد من أيام العمل، مع عطلة الجمعة والسبت أو غيرها، ومع الأعياد التي تحددها.

مثال: «ما التاريخ بعد 10 أيام عمل من اليوم، وعطلتنا الجمعة والسبت؟»

Counts working days between two dates, or finds the date N working days later, with any weekend (Friday and Saturday too) and your holiday list.

Example: "What is the date 10 working days from today with a Friday and Saturday weekend?"

#### 24. مصفوفة القرار · Decision matrix

[`decision-matrix`](plugins/office/skills/decision-matrix/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/decision-matrix.zip)

تقارن خياراتك حسب معايير لكل منها وزن وترتبها، وتبيّن أي وزن لو تغيّر لتغيّر الفائز. القرار يبقى لك.

مثال: «عندي ثلاثة عروض عمل. قارنها حسب الراتب والمسافة وفرص التطور.»

Ranks options on weighted criteria and shows how solid the winner is, naming the weight that would change it. The decision stays yours.

Example: "I have three job offers. Compare them on pay, distance and growth."

#### 25. مطابقة السيرة مع الوظيفة · CV and job match

[`cv-job-match`](plugins/office/skills/cv-job-match/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/cv-job-match.zip)

تقارن سيرتك الذاتية (ملف Word أو نص) بإعلان الوظيفة، وتبيّن ما يطلبه الإعلان ولا يظهر في سيرتك، دون أن تخترع مهارة أو خبرة. تقارن الكلمات ولا تحكم على خبرتك.

مثال: «هذه سيرتي وهذا الإعلان. ماذا ينقصني؟»

Compares a CV (Word or text) with a job ad and lists what the ad asks for that the CV does not show yet, without inventing anything. It compares words, not experience.

Example: "Here is my CV and the ad. What is missing?"

#### 26. حكم اختبار A/B · A/B test judge

[`ab-test-judge`](plugins/office/skills/ab-test-judge/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/ab-test-judge.zip)

تقول هل في اختبارك بين نسختين فائز حقيقي، وكم قد يكون الفرق، وكم زائرًا تحتاج قبل أن تبدأ.

مثال: «النسخة الأولى باعت 120 من 2400 زائر، والثانية 156 من 2380. هل هناك فائز؟»

Says whether an A/B test really has a winner, how big the difference may be, and how many visitors a test needs before it starts.

Example: "A sold 120 of 2,400 visitors, B sold 156 of 2,380. Is there a winner?"

</details>

<details>
<summary><b>الجداول والمستندات · Tables and documents</b> (3)</summary>

All of them in Claude Code · كلها معًا: `/plugin install tested-table-tools@tested-agent-skills`

#### 27. طبيب ملفات CSV · CSV doctor

[`csv-doctor`](plugins/tables/skills/csv-doctor/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/csv-doctor.zip)

تفحص ملف الجدول التالف (الترميز والفواصل والأسطر المزاحة والتواريخ المختلطة والأصفار الضائعة) وتكتب نسخة نظيفة دون أن تخمّن قيمة أو تمس الملف الأصلي.

مثال: «هذا الملف لا يُستورد. ما مشكلته؟»

Finds what is broken in a CSV (encoding, separator, shifted rows, mixed dates, lost zeros) and writes a clean copy without guessing values or touching the original.

Example: "This file will not import. What is wrong with it?"

#### 28. مقارنة جدولين · CSV compare

[`csv-compare`](plugins/tables/skills/csv-compare/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/csv-compare.zip)

تقارن نسختين من جدول وتُظهر بالضبط الصفوف الجديدة والمحذوفة وكل خلية تغيّرت بقيمتها القديمة والجديدة.

مثال: «ما الذي تغيّر بين قائمة أسعار الشهر الماضي وهذا الشهر؟»

Shows exactly what changed between two versions of a table: new rows, removed rows and every changed cell with its old and new value.

Example: "What changed between last month's price list and this one?"

#### 29. فحص روابط المستندات · Doc link check

[`doc-link-check`](plugins/tables/skills/doc-link-check/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/doc-link-check.zip)

تجد الروابط والعناوين والصور المكسورة داخل مجلد ملفات Markdown قبل النشر. روابط الإنترنت تعدّها ولا تفتحها.

مثال: «افحص روابط ملفات التوثيق في مشروعي.»

Finds broken links, headings and images inside a folder of Markdown files before you publish. Web addresses are counted, not opened.

Example: "Check the links in my project's docs."

</details>

<details>
<summary><b>الفيديو والتصميم · Video and design</b> (7)</summary>

All of them in Claude Code · كلها معًا: `/plugin install tested-video-design-tools@tested-agent-skills`

#### 30. مصلح ملفات الترجمة · Subtitle fixer

[`subtitle-fixer`](plugins/video-design/skills/subtitle-fixer/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/subtitle-fixer.zip)

تصلح ملفات SRT وVTT: التداخل والأسطر الطويلة والنص السريع على القراءة والتوقيت المتقدم أو المتأخر. لا تغيّر الكلمات دون موافقتك.

مثال: «الترجمة متأخرة ثانية ونصف. أصلحها.»

Repairs SRT and VTT files: overlaps, long lines, text that is too fast to read, and timing that is early, late or drifting. It does not change words without your approval.

Example: "The subtitles are 1.5 seconds late. Fix them."

#### 31. تصغير حجم الفيديو · Video size planner

[`video-size-planner`](plugins/video-design/skills/video-size-planner/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/video-size-planner.zip)

تجعل الفيديو تحت حجم محدد (للإيميل أو واتساب أو موقع رفع) باختيار الإعدادات المناسبة. التحويل نفسه يحتاج إلى برنامج ffmpeg، ومن دونه تعطيك الإعدادات والأوامر.

مثال: «أريد هذا الفيديو أقل من 25 ميغابايت.»

Makes a video fit a size limit by working out bitrate and resolution. Converting needs ffmpeg; without it you get the settings and commands.

Example: "Get this video under 25 MB."

#### 32. فصول يوتيوب · YouTube chapters

[`youtube-chapters`](plugins/video-design/skills/youtube-chapters/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/youtube-chapters.zip)

تساعد على صنع فصول الفيديو من ملف ترجمته، وتتأكد أن يوتيوب سيقبلها: تبدأ من 0:00، وثلاثة فصول على الأقل، وكل فصل 10 ثوانٍ أو أكثر.

مثال: «هذه ترجمة الفيديو. اقترح الفصول لوصفه.»

Builds chapter timestamps from a video's subtitles and checks that YouTube will accept them: start at 0:00, three or more, at least ten seconds each.

Example: "Here are the subtitles. Suggest chapters for the description."

#### 33. فحص دقة الطباعة · Print size check

[`print-size-check`](plugins/video-design/skills/print-size-check/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/print-size-check.zip)

تخبرك هل دقة الصورة تكفي لطباعتها بحجم مثل A4 أو 10×15 سم، وكم سيُقص منها، وما أكبر حجم جيد. تقيس عدد النقاط لا وضوح اللقطة.

مثال: «هل تصلح هذه الصورة للطباعة بحجم A4؟»

Tells whether a picture is sharp enough for a print size such as A4 or 10×15 cm, how much gets cropped, and the largest good size. It measures pixels, not blur.

Example: "Is this photo good enough to print at A4?"

#### 34. إصلاح تباين الألوان · Color contrast fixer

[`color-contrast-fixer`](plugins/video-design/skills/color-contrast-fixer/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/color-contrast-fixer.zip)

تقيس هل النص مقروء فوق لون خلفيته حسب معيار WCAG، وتقترح أقرب لون ينجح.

مثال: «هل يُقرأ النص الرمادي #8a8a8a على خلفية بيضاء؟»

Measures text contrast by the WCAG rules and suggests the closest color that passes.

Example: "Is #8a8a8a text readable on white?"

#### 35. لوحة ألوان العلامة · Brand palette maker

[`brand-palette-maker`](plugins/video-design/skills/brand-palette-maker/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/brand-palette-maker.zip)

من لون علامتك تبني تدرجًا من 11 درجة، مع ألوان للوضع الفاتح والداكن تضمن القراءة بالحساب، بصيغة CSS أو Flutter أو JSON.

مثال: «لون علامتي #0f766e. ابنِ لوحة ألوان للتطبيق.»

Builds eleven shades from one brand color, with readable light and dark theme roles, as CSS variables, Flutter code or JSON.

Example: "My brand color is #0f766e. Build a palette for my app."

#### 36. فحص الصفحة لمحركات البحث · Page SEO check

[`page-seo-check`](plugins/video-design/skills/page-seo-check/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/page-seo-check.zip)

تفحص ملف HTML محفوظًا: العنوان والوصف والعناوين الفرعية ونصوص الصور واللغة وصورة المعاينة. لا تقيس السرعة ولا تعدك بترتيب في البحث.

مثال: «ماذا ينقص صفحتي لمحركات البحث؟»

Checks a saved HTML page for title, description, headings, image texts, language and preview picture. It does not measure speed or promise a ranking.

Example: "What is my page missing for search engines?"

</details>

<details>
<summary><b>المبرمجون · Developers</b> (8)</summary>

All of them in Claude Code · كلها معًا: `/plugin install tested-developer-tools@tested-agent-skills`

#### 37. فحص ملفات الإعدادات env · Env file check

[`env-file-check`](plugins/developers/skills/env-file-check/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/env-file-check.zip)

تقارن ملف env بملف المثال وبما يقرؤه الكود فعلًا: إعدادات ناقصة أو فارغة أو غير مستخدمة، وأسرار محفوظة في git. تطبع الأسماء فقط، لا القيم.

مثال: «التطبيق لا يعمل على جهاز زميلي. افحص إعدادات البيئة.»

Compares .env with .env.example and with what the code really reads: missing, empty or unused settings and secrets tracked by git. It prints names only, never values.

Example: "The app fails on another machine. Check the environment settings."

#### 38. شرح جدولة cron · Cron explainer

[`cron-explainer`](plugins/developers/skills/cron-explainer/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/cron-explainer.zip)

تشرح تعبير cron وتعرض مواعيد التشغيل القادمة بأي منطقة زمنية، وتحذرك من مصائده المعروفة. على Windows تحتاج إلى حزمة tzdata.

مثال: «متى يعمل هذا التعبير فعلًا: `0 9 13 * 5`؟»

Explains a cron expression, lists its next runs in any time zone and warns about classic traps. On Windows it needs the tzdata package.

Example: "When does `0 9 13 * 5` really run?"

#### 39. اختبار التعابير النمطية · Regex tester

[`regex-tester`](plugins/developers/skills/regex-tester/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/regex-tester.zip)

تختبر التعبير على أمثلة يجب أن تطابق وأمثلة يجب ألا تطابق، وتكشف النمط الذي قد يجمّد الخادم.

مثال: «اكتب نمطًا لشهر بصيغة 2026-12 واختبره.»

Tests a pattern against examples that must and must not match, and finds patterns that can freeze a server.

Example: "Write a pattern for a month such as 2026-12 and test it."

#### 40. تغييرات تكسر واجهة API · OpenAPI breaking changes

[`openapi-breaking-changes`](plugins/developers/skills/openapi-breaking-changes/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/openapi-breaking-changes.zip)

تقارن نسختين من ملف OpenAPI وتذكر ما سيكسر التطبيقات المثبتة عند المستخدمين. ملفات YAML تحتاج إلى حزمة pyyaml.

مثال: «هل يكسر هذا التعديل تطبيق الهاتف القديم؟»

Compares two versions of an OpenAPI file and lists what would break installed apps. YAML files need the pyyaml package.

Example: "Will this API change break the old mobile app?"

#### 41. مخاطر تعديل قاعدة البيانات · Migration risk check

[`migration-risk-check`](plugins/developers/skills/migration-risk-check/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/migration-risk-check.zip)

تقرأ تعديلات PostgreSQL قبل تنفيذها وتشير إلى ما يقفل الجداول أو يفقد البيانات، مع طريقة أسلم. لا تتصل بقاعدة البيانات.

مثال: «افحص هذا التعديل على قاعدة البيانات قبل النشر.»

Reads PostgreSQL migrations before they run and points at statements that lock tables or lose data, with a safer way. It never connects to a database.

Example: "Check this migration before I deploy."

#### 42. تلخيص ملفات السجل · Log summary

[`log-summary`](plugins/developers/skills/log-summary/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/log-summary.zip)

تختصر ملف سجل ضخمًا إلى رسائله المتكررة مع عددها ووقتها، وتبيّن ما ظهر جديدًا بعد وقت تحدده.

مثال: «تعطّل الخادم بعد الساعة 14:00. ما الجديد في السجل؟»

Condenses a huge log file into its repeating messages with counts and times, and marks what is new since a given moment.

Example: "The server broke after 14:00. What is new in the log?"

#### 43. كاشف الأحرف المخفية · Hidden character scan

[`hidden-character-scan`](plugins/developers/skills/hidden-character-scan/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/hidden-character-scan.zip)

تكشف الأحرف غير المرئية والمتشابهة في الكود والنصوص، مثل ما يقلب ترتيب النص أو حرف من أبجدية أخرى داخل كلمة.

مثال: «الكلمتان تبدوان متطابقتين والمقارنة تفشل. لماذا؟»

Finds invisible and look-alike characters in code and text, such as direction controls or a letter from another alphabet inside a word.

Example: "Two strings look the same but do not match. Why?"

#### 44. فحص العربية في Flutter · Flutter RTL check

[`flutter-rtl-check`](plugins/developers/skills/flutter-rtl-check/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/flutter-rtl-check.zip)

تقرأ كود Dart وتذكر الهوامش والمحاذاة المكتوبة باليسار واليمين التي ستظهر خطأ في العربية. لا تغيّر أي ملف، ولا تفحص الأيقونات وحركات السحب.

مثال: «هل في تطبيقي أماكن تنكسر عند التحويل إلى العربية؟»

Lists left/right padding, margins, alignment and text alignment that will be wrong in Arabic or Hebrew. It changes no file and does not check icons or swipes.

Example: "What in my app breaks when it runs in Arabic?"

</details>

<details>
<summary><b>العربية · Arabic</b> (6)</summary>

All of them in Claude Code · كلها معًا: `/plugin install tested-arabic-tools@tested-agent-skills`

#### 45. تفقيط المبالغ · Amount in words

[`amount-in-words`](plugins/arabic/skills/amount-in-words/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/amount-in-words.zip)

تكتب المبلغ بالحروف للصكوك والوصولات والعقود، بالعربية بقواعد العدد الصحيحة وبالإنجليزية، لـ21 عملة.

مثال: «اكتب مبلغ 1,250,000 دينار بالحروف.»

Writes amounts in words for cheques, receipts and contracts, in grammatical Arabic and in English, for 21 currencies.

Example: "Write 1,250.500 Iraqi dinars in words."

#### 46. تحويل التاريخ الهجري · Hijri date converter

[`hijri-date-converter`](plugins/arabic/skills/hijri-date-converter/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/hijri-date-converter.zip)

تحوّل بين الهجري والميلادي حسب تقويم أم القرى (من 1945 إلى 2077)، وتعرض رمضان والعيدين وعرفة. قد يختلف التاريخ في بلدك بيوم أو يومين حسب رؤية الهلال.

مثال: «متى أول رمضان 1448؟»

Converts between Hijri and Gregorian dates with the Umm al-Qura table (1945 to 2077) and lists Ramadan, Eid and Arafah. Local moon sighting can differ by a day or two.

Example: "When does Ramadan 1448 begin?"

#### 47. تنظيف النص العربي · Arabic text cleaner

[`arabic-text-cleaner`](plugins/arabic/skills/arabic-text-cleaner/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-text-cleaner.zip)

تصلح أخطاء الكتابة والنسخ دون تغيير الكلمات: الفواصل اللاتينية، والمسافات قبل الترقيم، والتطويل، والواو المنفصلة، والحروف المكسورة المنسوخة من PDF.

مثال: «نظّف هذا النص المنسوخ من ملف PDF.»

Fixes typing and copying faults without changing words: Latin commas, spaces before punctuation, stretched letters, a detached و and broken letters copied from PDFs.

Example: "Clean up this text I copied from a PDF."

#### 48. فحص الجمع في الترجمة · Arabic plural check

[`arabic-plural-check`](plugins/arabic/skills/arabic-plural-check/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-plural-check.zip)

تجد في ملفات الترجمة (arb وJSON) رسائل تقول «11 منتجات» بدل «11 منتجًا»، لأن للعربية ست صيغ للعدد. تفحص الجمع فقط.

مثال: «راجع صيغ الجمع في ملف الترجمة العربية لتطبيقي.»

Finds translation messages in .arb and JSON files that say things like "11 منتجات", because Arabic has six plural forms. Plurals only.

Example: "Review the plurals in my app's Arabic file."

#### 49. البحث العربي الذي لا يفوّت · Arabic search

[`arabic-search-fold`](plugins/arabic/skills/arabic-search-fold/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-search-fold.zip)

تضيف دالة صغيرة تجعل البحث يجد «أحمد» لمن يكتب «احمد»، وتتجاهل الهمزة والفرق بين ة وه وبين ى وي، والحركات وشكل الأرقام. بلغة TypeScript أو Python.

مثال: «البحث في تطبيقي لا يجد الأسماء التي فيها همزة.»

Adds a small function, in TypeScript or Python, so that searching احمد finds أحمد: hamza, ة/ه, ى/ي, vowel marks and digit style are ignored.

Example: "My search does not find names with a hamza."

#### 50. قارئ رمز الفاتورة السعودية · Saudi invoice QR reader

[`zatca-qr-reader`](plugins/arabic/skills/zatca-qr-reader/SKILL.md) · [ZIP تنزيل](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/zatca-qr-reader.zip)

تعرض ما داخل رمز QR في الفاتورة الإلكترونية السعودية: البائع والرقم الضريبي والوقت والمبالغ. تعطيها النص الذي يقرؤه أي تطبيق مسح. قراءة الرمز لا تثبت أن الفاتورة حقيقية.

مثال: «هذا النص من رمز الفاتورة. ماذا فيه؟»

Shows what is inside the QR code of a Saudi e-invoice: seller, VAT number, time and totals. Paste the text that any QR scanner reads. A readable code does not prove the invoice is genuine.

Example: "Here is the text from the invoice code. What is in it?"

</details>

## كيف فُحصت · How they were checked

تشغّل الاختبارات البرامج على ملفات سليمة وناقصة وفارغة وتالفة، وحيث توجد مكتبة معروفة تؤدي العمل نفسه تمر الحالات العشوائية على الاثنين.

The tests run the programs on normal, missing, empty and damaged files. Where a well-known library does the same job, random cases go through both.

| المهارة · Skill | قورنت مع · Compared with | الحالات · Cases | الفروق · Differences |
|---|---|---|---|
| loan-planner | numpy-financial | 500 loans | 0 |\n| iban-check | schwifty | 3,000 numbers, right and damaged | 0 |\n| cron-explainer | croniter | 2,000 schedules | 0 |\n| hijri-date-converter | hijridate | 48,195 days | 0 |\n| workday-calculator | numpy | 300 deadlines | 0 |\n| pilot-size-planner | scipy | 1,500 test results | 0 |\n| ab-test-judge | statsmodels | 1,000 tests | 0 |\n| color-contrast-fixer | wcag-contrast-ratio | 5,000 color pairs | 0 |\n| amount-in-words | num2words (English) | 5,000 amounts | 0 |\n| photo-privacy-cleaner | Pillow | 48 photos | 0 |\n| calendar-file-maker | icalendar | 1,153 appointments in 8 time zones | 0 |

`python -m pytest` · `python tests/compare_with_libraries.py`

قد يبقى في البرنامج خطأ، وقد يستعمله الذكاء الاصطناعي بطريقة خاطئة. راجع النتيجة بنفسك قبل أن تحوّل مالًا أو توقّع عقدًا أو تحذف ملفات. وإذا وجدت خطأ أو احتجت إلى مهارة غير موجودة، [فاكتب لنا هنا](https://github.com/zaied11/tested-agent-skills/issues/new).

A program can still have a mistake, and an AI can still use it in the wrong way. Look at the result yourself before you send money, sign something or delete files. If you find a mistake or miss a skill, please [open an issue](https://github.com/zaied11/tested-agent-skills/issues/new).

## الرخصة · License

رخصة MIT. جدول الآيبان من schwifty وجدول التاريخ الهجري من hijridate، وكلاهما برخصة MIT. هذا عمل مستقل، ولا علاقة له بأي شركة أو جهة مذكورة هنا.

MIT. The IBAN table comes from schwifty and the Hijri table from hijridate, both under the MIT license. This is independent work. It is not affiliated with Anthropic, Google, ZATCA or any other company named here.
