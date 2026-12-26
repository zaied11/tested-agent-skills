# مهارات مُختبَرة لوكلاء الذكاء الاصطناعي

50 مهارة مجانية لـ Claude ولغيره من وكلاء الذكاء الاصطناعي. الذكاء الاصطناعي يكتب جيدًا، لكنه قد يخطئ عندما يعدّ
ويحسب. لذلك تعطي كل مهارة الجزء الدقيق لبرنامج صغير: كسور المبلغ في فاتورة مشتركة، وأيام العمل حول العطلة، والكتابة
الصحيحة لأحد عشر دينارًا.

[Read in English](README.md)

- **مُختبَرة.** كل أمر مكتوب في التعليمات تشغّله الاختبارات كما هو مكتوب.
- **تحفظ خصوصيتك.** البرامج تعمل دون إنترنت. تقرأ ملفاتك على جهازك وتكتب النتيجة في ملف جديد.
- **بسيطة.** تحتاج إلى Python 3.9 أو أحدث دون أي حزم. والاستثناءات القليلة مذكورة داخل المهارة.

## التثبيت

**على موقع Claude:** نزّل ملف ZIP من الجداول أدناه، ثم افتح [claude.ai/plugins](https://claude.ai/plugins) واختر Add ثم
Upload plugin، ثم اختر الملف.

**في Claude Code:** أضف المجموعة كلها، ثم ثبّت الأقسام التي تحتاج إليها.

```
/plugin marketplace add zaied11/tested-agent-skills
/plugin install tested-shop-tools@tested-agent-skills
```

تجد أمر كل قسم فوق جدوله.

**في Cursor وCodex وغيرهما من الوكلاء التي تقرأ SKILL.md:**

```
npx skills add zaied11/tested-agent-skills --skill loan-planner
```

خذ ما ستستعمله فقط، لأن كل مهارة مثبتة تضيف نصًا قصيرًا إلى كل محادثة. ثم اطلب بكلماتك العادية وبأي لغة:

- «هذا ما دفعه كل واحد في الرحلة. من يدفع لمن؟»
- «ارفع أسعار الأحذية كلها 8% وقرّبها إلى 250 دينارًا.»
- «اكتب مبلغ 1,250,000 دينار بالحروف.»

## المهارات

### الحياة اليومية

كلها معًا في Claude Code: `/plugin install tested-everyday-tools@tested-agent-skills`

| المهارة | ماذا تفعل | تنزيل |
|---|---|---|
| [shared-expenses-settler](plugins/everyday-life/skills/shared-expenses-settler/SKILL.md) | من يدفع لمن بعد رحلة أو سكن مشترك، بأقل عدد من التحويلات | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/shared-expenses-settler.zip) |
| [recurring-charges-finder](plugins/everyday-life/skills/recurring-charges-finder/SKILL.md) | الاشتراكات والدفعات المتكررة في كشف الحساب | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/recurring-charges-finder.zip) |
| [loan-planner](plugins/everyday-life/skills/loan-planner/SKILL.md) | القسط ومجموع الفائدة والنسبة الحقيقية خلف «الفائدة الثابتة» | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/loan-planner.zip) |
| [recipe-scaler](plugins/everyday-life/skills/recipe-scaler/SKILL.md) | الوصفة لعدد أكبر أو لصينية أخرى، بمقادير يمكن قياسها | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/recipe-scaler.zip) |
| [calendar-file-maker](plugins/everyday-life/skills/calendar-file-maker/SKILL.md) | يحوّل قائمة مواعيد إلى ملف يفتح في أي تقويم | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/calendar-file-maker.zip) |
| [photo-privacy-cleaner](plugins/everyday-life/skills/photo-privacy-cleaner/SKILL.md) | يزيل الموقع والبيانات المخفية من الصور | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/photo-privacy-cleaner.zip) |
| [duplicate-file-finder](plugins/everyday-life/skills/duplicate-file-finder/SKILL.md) | الملفات المتطابقة بأسماء مختلفة والمساحة التي تضيع بسببها | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/duplicate-file-finder.zip) |
| [private-data-redactor](plugins/everyday-life/skills/private-data-redactor/SKILL.md) | يخفي الأسماء والأرقام والإيميلات قبل مشاركة النص، ويعيدها بعد ذلك | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/private-data-redactor.zip) |

### المحلات الصغيرة

كلها معًا في Claude Code: `/plugin install tested-shop-tools@tested-agent-skills`

| المهارة | ماذا تفعل | تنزيل |
|---|---|---|
| [break-even-planner](plugins/small-shop/skills/break-even-planner/SKILL.md) | كم يجب أن تبيع لتغطي تكاليفك، وكم يكلفك الخصم فعلًا | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/break-even-planner.zip) |
| [invoice-math-check](plugins/small-shop/skills/invoice-math-check/SKILL.md) | يحدد السطر الذي أخطأت فيه الفاتورة | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/invoice-math-check.zip) |
| [price-list-updater](plugins/small-shop/skills/price-list-updater/SKILL.md) | يعدّل قائمة أسعار كاملة بتقريب مرتب | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/price-list-updater.zip) |
| [reorder-planner](plugins/small-shop/skills/reorder-planner/SKILL.md) | ماذا تطلب من المورّد، ومتى، وكم | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/reorder-planner.zip) |
| [shift-planner](plugins/small-shop/skills/shift-planner/SKILL.md) | جدول مناوبات عادل يحترم أيام الإجازة | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/shift-planner.zip) |
| [sms-length-check](plugins/small-shop/skills/sms-length-check/SKILL.md) | كم رسالة تُحسب عليك فعلًا في كل رسالة نصية | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/sms-length-check.zip) |
| [iban-check](plugins/small-shop/skills/iban-check/SKILL.md) | يكشف أخطاء الآيبان قبل التحويل | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/iban-check.zip) |

### الدراسة والبحث

كلها معًا في Claude Code: `/plugin install tested-study-tools@tested-agent-skills`

| المهارة | ماذا تفعل | تنزيل |
|---|---|---|
| [flashcard-builder](plugins/study/skills/flashcard-builder/SKILL.md) | بطاقات حفظ جيدة وجاهزة لبرنامج Anki | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/flashcard-builder.zip) |
| [study-planner](plugins/study/skills/study-planner/SKILL.md) | خطة يومية مع مراجعات حتى موعد الامتحان | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/study-planner.zip) |
| [vocabulary-miner](plugins/study/skills/vocabulary-miner/SKILL.md) | الكلمات التي تستحق الحفظ من فيلم أو نص تحبه | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/vocabulary-miner.zip) |
| [quiz-page-builder](plugins/study/skills/quiz-page-builder/SKILL.md) | اختبار في صفحة واحدة تصحح نفسها | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/quiz-page-builder.zip) |
| [citation-checker](plugins/study/skills/citation-checker/SKILL.md) | مصادر ناقصة أو غير مستخدمة أو بسنة خاطئة | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/citation-checker.zip) |
| [pilot-size-planner](plugins/study/skills/pilot-size-planner/SKILL.md) | كم شخصًا يكفي لإثبات نسبة نجاح | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/pilot-size-planner.zip) |

### المكتب والوظائف

كلها معًا في Claude Code: `/plugin install tested-office-tools@tested-agent-skills`

| المهارة | ماذا تفعل | تنزيل |
|---|---|---|
| [meeting-time-finder](plugins/office/skills/meeting-time-finder/SKILL.md) | وقت اجتماع يناسب عدة دول | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/meeting-time-finder.zip) |
| [workday-calculator](plugins/office/skills/workday-calculator/SKILL.md) | أيام العمل مع أي عطلة أسبوعية وأي أعياد | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/workday-calculator.zip) |
| [decision-matrix](plugins/office/skills/decision-matrix/SKILL.md) | يقارن الخيارات ويبيّن مدى ثبات النتيجة | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/decision-matrix.zip) |
| [cv-job-match](plugins/office/skills/cv-job-match/SKILL.md) | ما يطلبه الإعلان ولا يظهر في سيرتك | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/cv-job-match.zip) |
| [ab-test-judge](plugins/office/skills/ab-test-judge/SKILL.md) | هل في اختبار A/B فائز حقيقي | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/ab-test-judge.zip) |

### الجداول والمستندات

كلها معًا في Claude Code: `/plugin install tested-table-tools@tested-agent-skills`

| المهارة | ماذا تفعل | تنزيل |
|---|---|---|
| [csv-doctor](plugins/tables/skills/csv-doctor/SKILL.md) | يشخّص ملفات CSV التالفة ويكتب نسخة نظيفة | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/csv-doctor.zip) |
| [csv-compare](plugins/tables/skills/csv-compare/SKILL.md) | كل تغيير بين نسختين من جدول | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/csv-compare.zip) |
| [doc-link-check](plugins/tables/skills/doc-link-check/SKILL.md) | الروابط والعناوين والصور المكسورة في ملفات Markdown | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/doc-link-check.zip) |

### الفيديو والتصميم

كلها معًا في Claude Code: `/plugin install tested-video-design-tools@tested-agent-skills`

| المهارة | ماذا تفعل | تنزيل |
|---|---|---|
| [subtitle-fixer](plugins/video-design/skills/subtitle-fixer/SKILL.md) | ترجمة متداخلة أو سريعة أو غير متزامنة | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/subtitle-fixer.zip) |
| [video-size-planner](plugins/video-design/skills/video-size-planner/SKILL.md) | يجعل الفيديو تحت حجم محدد | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/video-size-planner.zip) |
| [youtube-chapters](plugins/video-design/skills/youtube-chapters/SKILL.md) | فصول يقبلها يوتيوب | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/youtube-chapters.zip) |
| [print-size-check](plugins/video-design/skills/print-size-check/SKILL.md) | هل تكفي دقة الصورة للطباعة | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/print-size-check.zip) |
| [color-contrast-fixer](plugins/video-design/skills/color-contrast-fixer/SKILL.md) | يجعل النص مقروءًا فوق خلفيته | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/color-contrast-fixer.zip) |
| [brand-palette-maker](plugins/video-design/skills/brand-palette-maker/SKILL.md) | لوحة ألوان كاملة ومقروءة من لون واحد | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/brand-palette-maker.zip) |
| [page-seo-check](plugins/video-design/skills/page-seo-check/SKILL.md) | ما ينقص صفحتك لمحركات البحث ومعاينة الروابط | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/page-seo-check.zip) |

### المبرمجون

كلها معًا في Claude Code: `/plugin install tested-developer-tools@tested-agent-skills`

| المهارة | ماذا تفعل | تنزيل |
|---|---|---|
| [env-file-check](plugins/developers/skills/env-file-check/SKILL.md) | إعدادات ناقصة وأسرار محفوظة في git | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/env-file-check.zip) |
| [cron-explainer](plugins/developers/skills/cron-explainer/SKILL.md) | مواعيد التشغيل الحقيقية لجدولة cron ومصائدها | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/cron-explainer.zip) |
| [regex-tester](plugins/developers/skills/regex-tester/SKILL.md) | يختبر النمط ويكشف ما يجمّد الخادم | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/regex-tester.zip) |
| [openapi-breaking-changes](plugins/developers/skills/openapi-breaking-changes/SKILL.md) | تغييرات في الواجهة تكسر التطبيقات المثبتة | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/openapi-breaking-changes.zip) |
| [migration-risk-check](plugins/developers/skills/migration-risk-check/SKILL.md) | تعديلات PostgreSQL التي تقفل الجداول أو تفقد البيانات | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/migration-risk-check.zip) |
| [log-summary](plugins/developers/skills/log-summary/SKILL.md) | سجل ضخم في أسطر قليلة، وما الجديد فيه | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/log-summary.zip) |
| [hidden-character-scan](plugins/developers/skills/hidden-character-scan/SKILL.md) | أحرف مخفية ومتشابهة في الشيفرة والنص | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/hidden-character-scan.zip) |
| [flutter-rtl-check](plugins/developers/skills/flutter-rtl-check/SKILL.md) | تصاميم Flutter التي تنكسر في العربية | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/flutter-rtl-check.zip) |

### العربية

كلها معًا في Claude Code: `/plugin install tested-arabic-tools@tested-agent-skills`

| المهارة | ماذا تفعل | تنزيل |
|---|---|---|
| [amount-in-words](plugins/arabic/skills/amount-in-words/SKILL.md) | تفقيط المبالغ بالعربية والإنجليزية لـ 21 عملة | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/amount-in-words.zip) |
| [hijri-date-converter](plugins/arabic/skills/hijri-date-converter/SKILL.md) | التاريخ الهجري والميلادي ورمضان والعيد | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/hijri-date-converter.zip) |
| [arabic-text-cleaner](plugins/arabic/skills/arabic-text-cleaner/SKILL.md) | الفواصل والمسافات والحروف الممدودة والمكسورة | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-text-cleaner.zip) |
| [arabic-plural-check](plugins/arabic/skills/arabic-plural-check/SKILL.md) | ترجمات تطبيقات تقول «11 منتجات» | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-plural-check.zip) |
| [arabic-search-fold](plugins/arabic/skills/arabic-search-fold/SKILL.md) | بحث يجد «أحمد» عندما يكتب الناس «احمد» | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-search-fold.zip) |
| [zatca-qr-reader](plugins/arabic/skills/zatca-qr-reader/SKILL.md) | ما بداخل رمز الفاتورة السعودية | [ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/zatca-qr-reader.zip) |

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
