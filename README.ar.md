# مهارات مُختبَرة لوكلاء الذكاء الاصطناعي

50 مهارة مجانية لـ Claude ولغيره من وكلاء الذكاء الاصطناعي. الذكاء الاصطناعي يكتب جيدًا، لكنه قد يخطئ عندما يعدّ
ويحسب. لذلك تعطي كل مهارة الجزء الدقيق لبرنامج صغير: كسور المبلغ في فاتورة مشتركة، وأيام العمل حول العطلة، والكتابة
الصحيحة لأحد عشر دينارًا.

[Read in English](README.md)

- **مُختبَرة.** كل أمر مكتوب في التعليمات تشغّله الاختبارات كما هو مكتوب.
- **تحفظ خصوصيتك.** البرامج لا تتصل بالإنترنت، وتكتب النتيجة في ملف جديد.
- **بسيطة.** تحتاج إلى Python 3.9 أو أحدث دون أي حزم. والاستثناءات القليلة مذكورة داخل المهارة.

## التثبيت

**على موقع Claude:** نزّل ملف ZIP من الأقسام أدناه، ثم افتح [claude.ai/plugins](https://claude.ai/plugins) واختر Add ثم
Upload plugin، ثم اختر الملف.

**في Claude Code:** أضف المجموعة كلها، ثم ثبّت الأقسام التي تحتاج إليها.

```
/plugin marketplace add zaied11/tested-agent-skills
/plugin install tested-shop-tools@tested-agent-skills
```

تجد أمر كل قسم في أوله.

**في Cursor وCodex وغيرهما من الوكلاء التي تقرأ SKILL.md:**

```
npx skills add zaied11/tested-agent-skills --skill loan-planner
```

خذ ما ستستعمله فقط، لأن كل مهارة مثبتة تضيف نصًا قصيرًا إلى كل محادثة. ثم اطلب بكلماتك العادية وبأي لغة:

- «هذا ما دفعه كل واحد في الرحلة. من يدفع لمن؟»
- «ارفع أسعار الأحذية كلها 8% وقرّبها إلى 250 دينارًا.»
- «اكتب مبلغ 1,250,000 دينار بالحروف.»

## المهارات

اضغط اسم القسم ليفتح شرح مهاراته.

<details>
<summary><b>الحياة اليومية</b> (8)</summary>

كلها معًا في Claude Code: `/plugin install tested-everyday-tools@tested-agent-skills`

#### 1. تقسيم المصاريف المشتركة

المهارة: [`shared-expenses-settler`](plugins/everyday-life/skills/shared-expenses-settler/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/shared-expenses-settler.zip)

تعطيها ما دفعه كل شخص ومن يشارك في كل مصروف، فتحسب حصة كل واحد ومن يدفع لمن بأقل عدد من التحويلات. تناسب الرحلات والسكن المشترك والعزائم، بعملة واحدة في كل مرة.

مثال: «دفع علي 90 ألفًا للعشاء وسارة 30 ألفًا للتاكسي، ومعنا حسن أيضًا. من يدفع لمن؟»

#### 2. كاشف الاشتراكات المتكررة

المهارة: [`recurring-charges-finder`](plugins/everyday-life/skills/recurring-charges-finder/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/recurring-charges-finder.zip)

تقرأ كشف حسابك أو بطاقتك (ملف CSV لثلاثة أشهر على الأقل) وتستخرج ما يتكرر كل أسبوع أو شهر أو ربع سنة أو سنة، مع تكلفته السنوية وما ارتفع سعره. لا تلغي شيئًا، فالقرار لك.

مثال: «هذا كشف حسابي. ما الاشتراكات التي أدفعها؟»

#### 3. حاسبة القروض والأقساط

المهارة: [`loan-planner`](plugins/everyday-life/skills/loan-planner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/loan-planner.zip)

تحسب القسط الشهري ومجموع الفائدة وأثر الدفع الإضافي، وتكشف النسبة الحقيقية خلف «الفائدة الثابتة» أو الرسوم لتقارن العروض. تفترض أقساطًا متساوية ونسبة لا تتغير، وليست نصيحة مالية.

مثال: «قرض 10 ملايين دينار بفائدة ثابتة 8% لثلاث سنوات. كم الفائدة الحقيقية؟»

#### 4. تعديل مقادير الوصفة

المهارة: [`recipe-scaler`](plugins/everyday-life/skills/recipe-scaler/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/recipe-scaler.zip)

تكبّر الوصفة أو تصغّرها لعدد آخر من الأشخاص أو لصينية بحجم مختلف، بمقادير يمكن قياسها في المطبخ، وتنبهك إلى الملح والخميرة والبيض. لا تحوّل بين الوزن والحجم.

مثال: «هذه الوصفة لأربعة أشخاص. اجعلها لعشرة.»

#### 5. صانع ملفات التقويم

المهارة: [`calendar-file-maker`](plugins/everyday-life/skills/calendar-file-maker/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/calendar-file-maker.zip)

تحوّل قائمة مواعيد أو جدول دوام أو محاضرات إلى ملف يفتح في تقويم Google أو Apple أو Outlook، مع المنطقة الزمنية والتكرار والتذكير. على Windows تحتاج إلى حزمة tzdata.

مثال: «محاضراتي كل أحد وثلاثاء الساعة 9 حتى 15 أيار. اجعلها في تقويمي مع تذكير.»

#### 6. تنظيف خصوصية الصور

المهارة: [`photo-privacy-cleaner`](plugins/everyday-life/skills/photo-privacy-cleaner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/photo-privacy-cleaner.zip)

تعرض البيانات المخفية داخل الصورة (مكان التصوير والتاريخ ونوع الهاتف) وتزيلها من نسخة جديدة دون إعادة ضغط الصورة. تعمل مع JPEG وPNG وWebP، ولا تخفي ما يظهر في الصورة نفسها كالوجوه وأرقام البيوت.

مثال: «أزل موقع التصوير من هذه الصور قبل أن أنشرها.»

#### 7. كاشف الملفات المكررة

المهارة: [`duplicate-file-finder`](plugins/everyday-life/skills/duplicate-file-finder/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/duplicate-file-finder.zip)

تجد الملفات المتطابقة في محتواها ولو اختلفت أسماؤها، وتحسب المساحة الضائعة. لا تحذف شيئًا بنفسها، ولا تعدّ الصورة نفسها بحجم آخر نسخة مكررة.

مثال: «في مجلد الصور نسخ كثيرة. ما المكرر منها وكم يأخذ من المساحة؟»

#### 8. إخفاء البيانات الخاصة

المهارة: [`private-data-redactor`](plugins/everyday-life/skills/private-data-redactor/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/private-data-redactor.zip)

تبدّل الإيميلات وأرقام الهواتف والآيبان وأرقام البطاقات والمفاتيح، والأسماء التي تحددها أنت، بعلامات قبل مشاركة النص، ويمكنها إرجاعها لاحقًا. تقلل الخطر ولا تجعل النص مجهول الهوية تمامًا.

مثال: «أخفِ الأسماء والأرقام في هذه الرسالة قبل أن أرسلها للمحاسب.»

</details>

<details>
<summary><b>المحلات الصغيرة</b> (7)</summary>

كلها معًا في Claude Code: `/plugin install tested-shop-tools@tested-agent-skills`

#### 9. نقطة التعادل

المهارة: [`break-even-planner`](plugins/small-shop/skills/break-even-planner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/break-even-planner.zip)

من سعر البيع وتكلفة القطعة والمصاريف الثابتة تحسب كم قطعة يجب أن تبيع لتغطي تكاليفك، وكم قطعة إضافية يكلفك الخصم. تعمل لمنتج واحد أو لمتوسط منتجاتك.

مثال: «أبيع القطعة بـ25 ألفًا وتكلفني 14 ألفًا، ومصاريفي الثابتة مليون و200 ألف شهريًا. كم يجب أن أبيع؟»

#### 10. مدقق حساب الفواتير

المهارة: [`invoice-math-check`](plugins/small-shop/skills/invoice-math-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/invoice-math-check.zip)

تعيد حساب الفاتورة سطرًا سطرًا (الكمية والخصم والضريبة والتقريب) وتدلك على أول رقم خطأ وسببه المرجّح. تفحص الحساب فقط، لا صحة الأسعار ولا قانون الضريبة.

مثال: «هل حساب هذه الفاتورة صحيح؟»

#### 11. تحديث قائمة الأسعار

المهارة: [`price-list-updater`](plugins/small-shop/skills/price-list-updater/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/price-list-updater.zip)

ترفع أو تخفض أسعار قائمة كاملة أو قسم منها بنسبة أو مبلغ، بتقريب مرتب مثل 250 دينارًا، وتحذرك من ربح صار قليلًا. تكتب ملفًا جديدًا وتحفظ السعر القديم.

مثال: «ارفع أسعار الأحذية 8% وقرّبها إلى 250 دينارًا.»

#### 12. مخطط إعادة الطلب

المهارة: [`reorder-planner`](plugins/small-shop/skills/reorder-planner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/reorder-planner.zip)

من سجل مبيعاتك ومخزونك ومدة التوصيل تخبرك ماذا تطلب من المورّد ومتى وكم. تحتاج إلى ملفي CSV، ومبيعات ثلاثة أشهر أو أكثر أفضل.

مثال: «هذه مبيعاتي ومخزوني، والتوصيل 7 أيام. ماذا أطلب الآن؟»

#### 13. جدول المناوبات

المهارة: [`shift-planner`](plugins/small-shop/skills/shift-planner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/shift-planner.zip)

تصنع جدول دوام عادلًا لفريق صغير يحترم أيام الإجازة وحدود كل موظف، وتبيّن المناوبات التي لا يغطيها أحد. لا تعرف قانون العمل، فراجع الجدول قبل اعتماده.

مثال: «عندي أربعة موظفين، صباحًا ومساءً، والجمعة عطلة. رتّب جدول الشهر القادم.»

#### 14. طول الرسائل النصية

المهارة: [`sms-length-check`](plugins/small-shop/skills/sms-length-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/sms-length-check.zip)

تحسب كم رسالة ستدفع ثمنها فعلًا، وتُظهر الحرف الذي يرفع التكلفة وتقترح صياغة أرخص. الرسالة العربية 70 حرفًا فقط، و67 لكل جزء إذا طالت.

مثال: «سأرسل هذا العرض إلى 2000 زبون. كم رسالة ستُحسب؟»

#### 15. فحص الآيبان

المهارة: [`iban-check`](plugins/small-shop/skills/iban-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/iban-check.zip)

تتأكد من صحة كتابة الآيبان (الدولة والطول وأرقام التحقق) لرقم واحد أو قائمة كاملة، دون إنترنت. صحة الكتابة لا تعني أن الحساب موجود، ولا تبيّن لمن هو.

مثال: «تأكد من أرقام الآيبان في هذا الملف قبل التحويل.»

</details>

<details>
<summary><b>الدراسة والبحث</b> (6)</summary>

كلها معًا في Claude Code: `/plugin install tested-study-tools@tested-agent-skills`

#### 16. صانع بطاقات الحفظ

المهارة: [`flashcard-builder`](plugins/study/skills/flashcard-builder/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/flashcard-builder.zip)

تحوّل ملاحظاتك أو فصلًا من كتاب أو قائمة كلمات إلى بطاقات حفظ جيدة، وتفحص أخطاءها الشائعة، وتكتب ملفًا يستورده برنامج Anki مباشرة.

مثال: «اصنع بطاقات حفظ من هذا الفصل.»

#### 17. مخطط الدراسة

المهارة: [`study-planner`](plugins/study/skills/study-planner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/study-planner.zip)

توزع المواضيع على الأيام حتى موعد الامتحان: الأصعب أولًا، ثم مراجعة بعد 1 و3 و7 و14 و30 يومًا، وأيام أخيرة للمراجعة العامة. وإذا لم يكفِ الوقت تقول لك ذلك بصراحة.

مثال: «امتحاني 15 شباط وأستطيع ساعتين يوميًا. رتّب هذه المواضيع.»

#### 18. مستخرج المفردات

المهارة: [`vocabulary-miner`](plugins/study/skills/vocabulary-miner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/vocabulary-miner.zip)

تأخذ ترجمة فيلم أو نصًا باللغة التي تتعلمها، وتستخرج الكلمات الجديدة الأكثر تكرارًا مع جملة مثال لكل منها، وتتجاوز ما تعرفه. جمع صيغ الكلمة الواحدة يعمل للإنجليزية فقط.

مثال: «ما أهم 15 كلمة جديدة في ترجمة هذا الفيلم؟»

#### 19. صانع الاختبارات

المهارة: [`quiz-page-builder`](plugins/study/skills/quiz-page-builder/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/quiz-page-builder.zip)

تصنع اختبار اختيار من متعدد في صفحة ويب واحدة تصحح نفسها، تعمل دون إنترنت وعلى الهاتف، وبالعربية من اليمين إلى اليسار. للتدريب لا للامتحانات الرسمية، لأن الأجوبة داخل الصفحة.

مثال: «اصنع اختبارًا من عشرة أسئلة على هذا الدرس.»

#### 20. مدقق المراجع

المهارة: [`citation-checker`](plugins/study/skills/citation-checker/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/citation-checker.zip)

تقارن الاستشهادات في متن البحث بقائمة المراجع، فتجد المصدر الناقص أو غير المستخدم أو المختلف في السنة. تقرأ ملفات Word وMarkdown والنص العادي، ولا تحكم هل المصدر يدعم الجملة.

مثال: «طابق مراجع بحثي مع المتن قبل التسليم.»

#### 21. حجم عينة التجربة

المهارة: [`pilot-size-planner`](plugins/study/skills/pilot-size-planner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/pilot-size-planner.zip)

تخبرك كم شخصًا يجب أن يجرّب تطبيقك قبل أن تقول إنه ينجح بنسبة معينة، وماذا تثبت تجربة صغيرة فعلًا: عشرة من عشرة تثبت نحو 74% لا 100%.

مثال: «نجح التطبيق مع 27 شخصًا من 29. ماذا يثبت هذا؟»

</details>

<details>
<summary><b>المكتب والوظائف</b> (5)</summary>

كلها معًا في Claude Code: `/plugin install tested-office-tools@tested-agent-skills`

#### 22. وقت الاجتماع بين الدول

المهارة: [`meeting-time-finder`](plugins/office/skills/meeting-time-finder/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/meeting-time-finder.zip)

تجد أوقاتًا تناسب أشخاصًا في مناطق زمنية مختلفة حسب ساعات عمل كل منهم وعطلته، وتنبهك إلى تغيير التوقيت الصيفي. لا تعرف العطل الرسمية.

مثال: «اجتماع 45 دقيقة بين بغداد وبرلين ونيويورك. متى يكون؟»

#### 23. حاسبة أيام العمل

المهارة: [`workday-calculator`](plugins/office/skills/workday-calculator/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/workday-calculator.zip)

تعدّ أيام العمل بين تاريخين، أو تجد التاريخ بعد عدد من أيام العمل، مع عطلة الجمعة والسبت أو غيرها، ومع الأعياد التي تحددها.

مثال: «ما التاريخ بعد 10 أيام عمل من اليوم، وعطلتنا الجمعة والسبت؟»

#### 24. مصفوفة القرار

المهارة: [`decision-matrix`](plugins/office/skills/decision-matrix/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/decision-matrix.zip)

تقارن خياراتك حسب معايير لكل منها وزن وترتبها، وتبيّن أي وزن لو تغيّر لتغيّر الفائز. القرار يبقى لك.

مثال: «عندي ثلاثة عروض عمل. قارنها حسب الراتب والمسافة وفرص التطور.»

#### 25. مطابقة السيرة مع الوظيفة

المهارة: [`cv-job-match`](plugins/office/skills/cv-job-match/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/cv-job-match.zip)

تقارن سيرتك الذاتية (ملف Word أو نص) بإعلان الوظيفة، وتبيّن ما يطلبه الإعلان ولا يظهر في سيرتك، دون أن تخترع مهارة أو خبرة. تقارن الكلمات ولا تحكم على خبرتك.

مثال: «هذه سيرتي وهذا الإعلان. ماذا ينقصني؟»

#### 26. حكم اختبار A/B

المهارة: [`ab-test-judge`](plugins/office/skills/ab-test-judge/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/ab-test-judge.zip)

تقول هل في اختبارك بين نسختين فائز حقيقي، وكم قد يكون الفرق، وكم زائرًا تحتاج قبل أن تبدأ.

مثال: «النسخة الأولى باعت 120 من 2400 زائر، والثانية 156 من 2380. هل هناك فائز؟»

</details>

<details>
<summary><b>الجداول والمستندات</b> (3)</summary>

كلها معًا في Claude Code: `/plugin install tested-table-tools@tested-agent-skills`

#### 27. طبيب ملفات CSV

المهارة: [`csv-doctor`](plugins/tables/skills/csv-doctor/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/csv-doctor.zip)

تفحص ملف الجدول التالف (الترميز والفواصل والأسطر المزاحة والتواريخ المختلطة والأصفار الضائعة) وتكتب نسخة نظيفة دون أن تخمّن قيمة أو تمس الملف الأصلي.

مثال: «هذا الملف لا يُستورد. ما مشكلته؟»

#### 28. مقارنة جدولين

المهارة: [`csv-compare`](plugins/tables/skills/csv-compare/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/csv-compare.zip)

تقارن نسختين من جدول وتُظهر بالضبط الصفوف الجديدة والمحذوفة وكل خلية تغيّرت بقيمتها القديمة والجديدة.

مثال: «ما الذي تغيّر بين قائمة أسعار الشهر الماضي وهذا الشهر؟»

#### 29. فحص روابط المستندات

المهارة: [`doc-link-check`](plugins/tables/skills/doc-link-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/doc-link-check.zip)

تجد الروابط والعناوين والصور المكسورة داخل مجلد ملفات Markdown قبل النشر. روابط الإنترنت تعدّها ولا تفتحها.

مثال: «افحص روابط ملفات التوثيق في مشروعي.»

</details>

<details>
<summary><b>الفيديو والتصميم</b> (7)</summary>

كلها معًا في Claude Code: `/plugin install tested-video-design-tools@tested-agent-skills`

#### 30. مصلح ملفات الترجمة

المهارة: [`subtitle-fixer`](plugins/video-design/skills/subtitle-fixer/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/subtitle-fixer.zip)

تصلح ملفات SRT وVTT: التداخل والأسطر الطويلة والنص السريع على القراءة والتوقيت المتقدم أو المتأخر. لا تغيّر الكلمات دون موافقتك.

مثال: «الترجمة متأخرة ثانية ونصف. أصلحها.»

#### 31. تصغير حجم الفيديو

المهارة: [`video-size-planner`](plugins/video-design/skills/video-size-planner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/video-size-planner.zip)

تجعل الفيديو تحت حجم محدد (للإيميل أو واتساب أو موقع رفع) باختيار الإعدادات المناسبة. التحويل نفسه يحتاج إلى برنامج ffmpeg، ومن دونه تعطيك الإعدادات والأوامر.

مثال: «أريد هذا الفيديو أقل من 25 ميغابايت.»

#### 32. فصول يوتيوب

المهارة: [`youtube-chapters`](plugins/video-design/skills/youtube-chapters/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/youtube-chapters.zip)

تساعد على صنع فصول الفيديو من ملف ترجمته، وتتأكد أن يوتيوب سيقبلها: تبدأ من 0:00، وثلاثة فصول على الأقل، وكل فصل 10 ثوانٍ أو أكثر.

مثال: «هذه ترجمة الفيديو. اقترح الفصول لوصفه.»

#### 33. فحص دقة الطباعة

المهارة: [`print-size-check`](plugins/video-design/skills/print-size-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/print-size-check.zip)

تخبرك هل دقة الصورة تكفي لطباعتها بحجم مثل A4 أو 10×15 سم، وكم سيُقص منها، وما أكبر حجم جيد. تقيس عدد النقاط لا وضوح اللقطة.

مثال: «هل تصلح هذه الصورة للطباعة بحجم A4؟»

#### 34. إصلاح تباين الألوان

المهارة: [`color-contrast-fixer`](plugins/video-design/skills/color-contrast-fixer/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/color-contrast-fixer.zip)

تقيس هل النص مقروء فوق لون خلفيته حسب معيار WCAG، وتقترح أقرب لون ينجح.

مثال: «هل يُقرأ النص الرمادي #8a8a8a على خلفية بيضاء؟»

#### 35. لوحة ألوان العلامة

المهارة: [`brand-palette-maker`](plugins/video-design/skills/brand-palette-maker/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/brand-palette-maker.zip)

من لون علامتك تبني تدرجًا من 11 درجة، مع ألوان للوضع الفاتح والداكن تضمن القراءة بالحساب، بصيغة CSS أو Flutter أو JSON.

مثال: «لون علامتي #0f766e. ابنِ لوحة ألوان للتطبيق.»

#### 36. فحص الصفحة لمحركات البحث

المهارة: [`page-seo-check`](plugins/video-design/skills/page-seo-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/page-seo-check.zip)

تفحص ملف HTML محفوظًا: العنوان والوصف والعناوين الفرعية ونصوص الصور واللغة وصورة المعاينة. لا تقيس السرعة ولا تعدك بترتيب في البحث.

مثال: «ماذا ينقص صفحتي لمحركات البحث؟»

</details>

<details>
<summary><b>المبرمجون</b> (8)</summary>

كلها معًا في Claude Code: `/plugin install tested-developer-tools@tested-agent-skills`

#### 37. فحص ملفات الإعدادات env

المهارة: [`env-file-check`](plugins/developers/skills/env-file-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/env-file-check.zip)

تقارن ملف env بملف المثال وبما يقرؤه الكود فعلًا: إعدادات ناقصة أو فارغة أو غير مستخدمة، وأسرار محفوظة في git. تطبع الأسماء فقط، لا القيم.

مثال: «التطبيق لا يعمل على جهاز زميلي. افحص إعدادات البيئة.»

#### 38. شرح جدولة cron

المهارة: [`cron-explainer`](plugins/developers/skills/cron-explainer/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/cron-explainer.zip)

تشرح تعبير cron وتعرض مواعيد التشغيل القادمة بأي منطقة زمنية، وتحذرك من مصائده المعروفة. على Windows تحتاج إلى حزمة tzdata.

مثال: «متى يعمل هذا التعبير فعلًا: `0 9 13 * 5`؟»

#### 39. اختبار التعابير النمطية

المهارة: [`regex-tester`](plugins/developers/skills/regex-tester/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/regex-tester.zip)

تختبر التعبير على أمثلة يجب أن تطابق وأمثلة يجب ألا تطابق، وتكشف النمط الذي قد يجمّد الخادم.

مثال: «اكتب نمطًا لشهر بصيغة 2026-12 واختبره.»

#### 40. تغييرات تكسر واجهة API

المهارة: [`openapi-breaking-changes`](plugins/developers/skills/openapi-breaking-changes/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/openapi-breaking-changes.zip)

تقارن نسختين من ملف OpenAPI وتذكر ما سيكسر التطبيقات المثبتة عند المستخدمين. ملفات YAML تحتاج إلى حزمة pyyaml.

مثال: «هل يكسر هذا التعديل تطبيق الهاتف القديم؟»

#### 41. مخاطر تعديل قاعدة البيانات

المهارة: [`migration-risk-check`](plugins/developers/skills/migration-risk-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/migration-risk-check.zip)

تقرأ تعديلات PostgreSQL قبل تنفيذها وتشير إلى ما يقفل الجداول أو يفقد البيانات، مع طريقة أسلم. لا تتصل بقاعدة البيانات.

مثال: «افحص هذا التعديل على قاعدة البيانات قبل النشر.»

#### 42. تلخيص ملفات السجل

المهارة: [`log-summary`](plugins/developers/skills/log-summary/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/log-summary.zip)

تختصر ملف سجل ضخمًا إلى رسائله المتكررة مع عددها ووقتها، وتبيّن ما ظهر جديدًا بعد وقت تحدده.

مثال: «تعطّل الخادم بعد الساعة 14:00. ما الجديد في السجل؟»

#### 43. كاشف الأحرف المخفية

المهارة: [`hidden-character-scan`](plugins/developers/skills/hidden-character-scan/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/hidden-character-scan.zip)

تكشف الأحرف غير المرئية والمتشابهة في الكود والنصوص، مثل ما يقلب ترتيب النص أو حرف من أبجدية أخرى داخل كلمة.

مثال: «الكلمتان تبدوان متطابقتين والمقارنة تفشل. لماذا؟»

#### 44. فحص العربية في Flutter

المهارة: [`flutter-rtl-check`](plugins/developers/skills/flutter-rtl-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/flutter-rtl-check.zip)

تقرأ كود Dart وتذكر الهوامش والمحاذاة المكتوبة باليسار واليمين التي ستظهر خطأ في العربية. لا تغيّر أي ملف، ولا تفحص الأيقونات وحركات السحب.

مثال: «هل في تطبيقي أماكن تنكسر عند التحويل إلى العربية؟»

</details>

<details>
<summary><b>العربية</b> (6)</summary>

كلها معًا في Claude Code: `/plugin install tested-arabic-tools@tested-agent-skills`

#### 45. تفقيط المبالغ

المهارة: [`amount-in-words`](plugins/arabic/skills/amount-in-words/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/amount-in-words.zip)

تكتب المبلغ بالحروف للصكوك والوصولات والعقود، بالعربية بقواعد العدد الصحيحة وبالإنجليزية، لـ21 عملة.

مثال: «اكتب مبلغ 1,250,000 دينار بالحروف.»

#### 46. تحويل التاريخ الهجري

المهارة: [`hijri-date-converter`](plugins/arabic/skills/hijri-date-converter/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/hijri-date-converter.zip)

تحوّل بين الهجري والميلادي حسب تقويم أم القرى (من 1945 إلى 2077)، وتعرض رمضان والعيدين وعرفة. قد يختلف التاريخ في بلدك بيوم أو يومين حسب رؤية الهلال.

مثال: «متى أول رمضان 1448؟»

#### 47. تنظيف النص العربي

المهارة: [`arabic-text-cleaner`](plugins/arabic/skills/arabic-text-cleaner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-text-cleaner.zip)

تصلح أخطاء الكتابة والنسخ دون تغيير الكلمات: الفواصل اللاتينية، والمسافات قبل الترقيم، والتطويل، والواو المنفصلة، والحروف المكسورة المنسوخة من PDF.

مثال: «نظّف هذا النص المنسوخ من ملف PDF.»

#### 48. فحص الجمع في الترجمة

المهارة: [`arabic-plural-check`](plugins/arabic/skills/arabic-plural-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-plural-check.zip)

تجد في ملفات الترجمة (arb وJSON) رسائل تقول «11 منتجات» بدل «11 منتجًا»، لأن للعربية ست صيغ للعدد. تفحص الجمع فقط.

مثال: «راجع صيغ الجمع في ملف الترجمة العربية لتطبيقي.»

#### 49. البحث العربي الذي لا يفوّت

المهارة: [`arabic-search-fold`](plugins/arabic/skills/arabic-search-fold/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-search-fold.zip)

تضيف دالة صغيرة تجعل البحث يجد «أحمد» لمن يكتب «احمد»، وتتجاهل الهمزة والفرق بين ة وه وبين ى وي، والحركات وشكل الأرقام. بلغة TypeScript أو Python.

مثال: «البحث في تطبيقي لا يجد الأسماء التي فيها همزة.»

#### 50. قارئ رمز الفاتورة السعودية

المهارة: [`zatca-qr-reader`](plugins/arabic/skills/zatca-qr-reader/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/zatca-qr-reader.zip)

تعرض ما داخل رمز QR في الفاتورة الإلكترونية السعودية: البائع والرقم الضريبي والوقت والمبالغ. تعطيها النص الذي يقرؤه أي تطبيق مسح. قراءة الرمز لا تثبت أن الفاتورة حقيقية.

مثال: «هذا النص من رمز الفاتورة. ماذا فيه؟»

</details>

## كيف فُحصت

تشغّل الاختبارات كل برنامج في مجلد فارغ، على ملفات سليمة وعلى ملفات ناقصة وفارغة وتالفة. وحيث توجد مكتبة معروفة تؤدي
العمل نفسه، تمر الحالات العشوائية على الاثنين:

| المهارة | قورنت مع | الحالات | الفروق |
|---|---|---|---|
| loan-planner | numpy-financial | 500 قرض | 0 |
| iban-check | schwifty | 3,000 رقم، سليم وتالف | 0 |
| cron-explainer | croniter | 2,000 جدولة | 0 |
| hijri-date-converter | hijridate | 48,195 يومًا | 0 |
| workday-calculator | numpy | 300 موعد نهائي | 0 |
| pilot-size-planner | scipy | 1,500 نتيجة تجربة | 0 |
| ab-test-judge | statsmodels | 1,000 اختبار | 0 |
| color-contrast-fixer | wcag-contrast-ratio | 5,000 زوج ألوان | 0 |
| amount-in-words | num2words | 5,000 مبلغ (بالإنجليزية) | 0 |
| photo-privacy-cleaner | Pillow | 48 صورة | 0 |
| calendar-file-maker | icalendar | 1,153 موعدًا في 8 مناطق زمنية | 0 |

شغّلها بنفسك: `python -m pytest` و`python tests/compare_with_libraries.py`.

قد يبقى في البرنامج خطأ، وقد يستعمله الذكاء الاصطناعي بطريقة خاطئة. راجع النتيجة بنفسك قبل أن تحوّل مالًا أو توقّع عقدًا
أو تحذف ملفات. وإذا وجدت خطأ أو احتجت إلى مهارة غير موجودة، [فاكتب لنا هنا](https://github.com/zaied11/tested-agent-skills/issues/new).

## الرخصة

رخصة MIT. جدول الآيبان مأخوذ من schwifty وجدول التاريخ الهجري من hijridate، وكلاهما برخصة MIT.

هذا عمل مستقل، ولا علاقة له بشركة Anthropic أو Google أو هيئة الزكاة والضريبة والجمارك أو أي جهة أخرى مذكورة هنا.
