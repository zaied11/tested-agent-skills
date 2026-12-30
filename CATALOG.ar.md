# مهارات مُختبَرة لوكلاء الذكاء الاصطناعي

[![tests](https://github.com/zaied11/tested-agent-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/zaied11/tested-agent-skills/actions/workflows/tests.yml)

65 مهارة مجانية لـ Claude ولغيره من وكلاء الذكاء الاصطناعي. الذكاء الاصطناعي يكتب جيدًا، لكنه قد يخطئ عندما يعدّ
ويحسب. لذلك تعطي كل مهارة الجزء الدقيق لبرنامج صغير: كسور المبلغ في فاتورة مشتركة، وأيام العمل حول العطلة، والكتابة
الصحيحة لأحد عشر دينارًا. 60 منها مصنوعة لكل بلد ولغة وعملة، وإذا كانت المهارة تعرف لغات محددة ذكرت ذلك. و5 للعربية.

[الصفحة الأولى](README.ar.md) · [Read in English](CATALOG.md)

- **ملفاتك كما هي.** Excel وOpenDocument وWord وصفحات الويب والكتب الإلكترونية وPDF وCSV بترميزات قديمة، بتواريخ وأرقام
  مكتوبة بطريقة بلدك. وعندما تعدّل مهارة ملف Word تبقى خطوطه وجداوله، وتبقى قائمة الأسعار في Excel بألوانها ومعادلاتها.
- **مُختبَرة.** كل أمر مكتوب في التعليمات تشغّله الاختبارات كما هو مكتوب.
- **تحفظ خصوصيتك.** البرامج لا تتصل بالإنترنت، وتكتب النتيجة في ملف جديد. وحده `command-guard` يعدّل ملف إعدادات، عندما تطلب ذلك، ويحتفظ بالقديم.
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
- «هذه قائمة الأعضاء وهذا كشف الحساب. من لم يدفع بعد؟»
- «وجدت رمز QR على عداد الموقف. ماذا فيه قبل أن أدفع؟»
- «اكتب مبلغ 1,250,000 دينار بالحروف.»

**بلا برامج:** لكل مهارة نسخة أخرى كلها نص: جداول وخطوات مكتوبة وأمثلة محلولة. 56 صفحة في سبع إضافات، وخمس [بجانبها](more-pages/README.md)، وخمس صفحات أخرى
[للعربية](directory/arabic/README.md). وتعمل أيضًا حيث لا يستطيع Claude تشغيل برنامج. نزّل ملف ZIP وارفعه بالطريقة نفسها. [أي صفحة تقابل أي برنامج](directory/README.md)

- إضافة [Country by Country](directory/world/README.md): التوقيت، والأرقام والتواريخ، ومقادير الوصفات، ومقاسات الورق والصور، والبيانات البنكية، وأطوال ترجمة الأفلام، مع جداول لكل البلدان. [ملف ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/country-by-country.zip)
- إضافة [Second Look](directory/checks/README.md): ست نظرات ثانية على عمل أنجزه الذكاء الاصطناعي: المصادر، والخطط، وتعديلات الكود، والاختبارات، والأخطاء، وصفحات الويب. [ملف ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/second-look.zip)
- إضافة [Calm Deploys](directory/deploy/README.md): قبل نشر البرنامج: جدولة cron، وملفات .env، وتعديلات قاعدة البيانات، وتغييرات الواجهة البرمجية، والسجلات، وأنماط البحث، والحروف الخفية، وFlutter بالعربية. [ملف ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/calm-deploys.zip)
- إضافة [Shop Counter](directory/shop/README.md): للمحل الصغير: نقطة التعادل، والفواتير بـ35 لغة، وفحص الفواتير، والأسعار، والمخزون، والمناوبات، وطول الرسائل القصيرة، والرسائل الجماعية. [ملف ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/shop-counter.zip)
- إضافة [Home Ledger](directory/home/README.md): للبيت: المصاريف، والاشتراكات المنسية، والتكاليف المشتركة، والقروض، وملفات التقويم، وما تكشفه الصور، والبيانات الخاصة، والملفات المكررة. [ملف ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/home-ledger.zip)
- إضافة [Desk Lamp](directory/desk/README.md): للعمل والدراسة: ساعات العمل وأيامه، والمفاضلة بين الخيارات، ومقارنة نسختين، والسيرة الذاتية، والمراجع، وبطاقات الحفظ، والأسئلة، وخطة المذاكرة، والكلمات، وحجم العينة. [ملف ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/desk-lamp.zip)
- إضافة [Tidy Pages](directory/pages/README.md): للجداول والصفحات والفيديو: مقارنة القوائم، والجداول التالفة، والأسماء، والروابط، والألوان، والظهور في البحث، وحجم الفيديو وفصوله. [ملف ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/tidy-pages.zip)

## إلى جانب المهارات الأكثر تثبيتًا

أكثر المهارات تثبيتًا هي في الغالب نصائح جيدة مكتوبة، وقد يقرأ الوكيل النصيحة الجيدة ويخطئ مع ذلك. هذه المهارات العشر تقوم بالجزء الذي
يمكن فحصه، وتعمل إلى جانب تلك المهارات أو وحدها. وبين القوسين عدد مرات تثبيت المهارة المشهورة.

- **فحص أمان المهارات** [`skill-safety-check`](plugins/ai-agents/skills/skill-safety-check/SKILL.md) إلى جانب find-skills (4.9 مليون). ينظر داخل كل ملف في المهارة، لا إلى عدد التنزيلات والنجوم فقط. في 320 مهارة عامة أطلق أعلى إنذار مرتين، وفي المرتين كان السبب برنامجًا يُنزَّل ويعمل دون أن يراه أحد.
- **مقابلة الخطة** [`plan-interview`](plugins/ai-agents/skills/plan-interview/SKILL.md) إلى جانب grill-me (1.8 مليون) وgrill-with-docs (1.5 مليون). تبقى الأجوبة في ملف. وإذا تغيّر جواب حدّد الأجوبة اللاحقة التي تحتاج إلى مراجعة، وينبه إذا زادت التكاليف على الميزانية.
- **قوة الاختبارات** [`test-strength-check`](plugins/developers/skills/test-strength-check/SKILL.md) إلى جانب tdd (1.4 مليون). يضع أخطاء في نسخة من الشيفرة ويبيّن أيها لا تلاحظه الاختبارات.
- **فحص تصميم الصفحة** [`page-design-check`](plugins/video-design/skills/page-design-check/SKILL.md) إلى جانب frontend-design (1.3 مليون) وweb-design-guidelines (1.0 مليون). يقرأ الشيفرة الجاهزة ويحدد الملف والسطر، بدل قائمة قواعد على الوكيل أن يتذكرها. وجد الأخطاء الـ34 كلها التي وضعناها في صفحة.
- **حصر الخطأ** [`bug-shrinker`](plugins/developers/skills/bug-shrinker/SKILL.md) إلى جانب diagnosing-bugs (1.1 مليون). يصغّر الملف الذي يسبب الخطأ بنفسه: قيمة خاطئة واحدة بين 2,000 سطر احتاجت إلى 26 تشغيلًا.
- **فحص التعديل** [`change-check`](plugins/developers/skills/change-check/SKILL.md) إلى جانب code-review (1.0 مليون). يجد التغييرات الصامتة نفسها في كل مرة، مثل اختبار صار أضعف. وفي 260 تعديلًا من أربعة مشاريع عامة لم يصف شيفرة سليمة بأنها معطلة.
- **تتبّع المصادر** [`source-tracer`](plugins/ai-agents/skills/source-tracer/SKILL.md) إلى جانب research (948 ألف). يبحث بعد الكتابة عن كل رقم واقتباس. من 534 رقمًا غيّرناها عمدًا كشف 95%، ووجد كل ما كان صحيحًا وعدده 1,204.
- **فحص ملاحظات الوكيل** [`agent-notes-check`](plugins/ai-agents/skills/agent-notes-check/SKILL.md) إلى جانب writing-for-agents (704 ألف). يقارن الملاحظات بالمشروع. في 28 مشروعًا عامًا حدّد 11 موضعًا قديمًا، وكان 10 منها كذلك فعلًا.
- **حارس الأوامر** [`command-guard`](plugins/ai-agents/skills/command-guard/SKILL.md) إلى جانب git-guardrails-claude-code (651 ألف). يحلل الأمر كما يفعل الجهاز، ويشمل الملفات وقواعد البيانات والخدمات السحابية إلى جانب git، ويقترح الطريقة الآمنة.
- **طبيب المهارات** [`skill-doctor`](plugins/ai-agents/skills/skill-doctor/SKILL.md) إلى جانب skill-creator (475 ألف). ينظر أيضًا إلى الملفات والخيارات ومتى تبدأ المهارة. وجد الأخطاء الـ34 كلها التي وضعناها، ووجد فاحص skill-creator، الذي ينظر إلى الأسطر الأولى فقط، 12 منها.

أعداد التثبيت كما يعرضها موقع skills.sh يوم 27 ديسمبر 2026. تلك المهارات ملك لأصحابها، ولم يُنسخ منها شيء. والأرقام الأخرى من
اختباراتنا، و[هذا البرنامج](tests/check_public_projects.py) يعيد ما كان منها على مشاريع عامة.

## المهارات

اضغط اسم القسم ليفتح شرح مهاراته.

<details>
<summary><b>العمل مع وكلاء الذكاء الاصطناعي</b> (6)</summary>

كلها معًا في Claude Code: `/plugin install tested-agent-tools@tested-agent-skills`

#### 1. فحص أمان المهارات

المهارة: [`skill-safety-check`](plugins/ai-agents/skills/skill-safety-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/skill-safety-check.zip)

تقرأ كل ملفات المهارة قبل تثبيتها دون أن تشغّل شيئًا، وتقول ما تستطيع فعله: هل تتصل بالإنترنت، وهل تقرأ مفاتيحك وكلمات مرورك، وهل فيها نص مخفي أو أمر بإخفاء شيء عنك، وهل تنزّل برنامجًا وتشغّله. وبعد كل تحديث تعرض الجديد فقط. لا يستطيع أي فحص أن يثبت أن المهارة آمنة، لذلك تقول ما رأته ولا تعطي ختمًا.

مثال: «وجدت هذه المهارة على GitHub. ماذا تستطيع أن تفعل بجهازي قبل أن أثبّتها؟»

#### 2. حارس الأوامر

المهارة: [`command-guard`](plugins/ai-agents/skills/command-guard/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/command-guard.zip)

يقف بين وكيل الذكاء الاصطناعي وسطر الأوامر في Claude Code. يوقف الأوامر التي تحذف الملفات أو تمحو عملًا لم يُحفظ أو تفرّغ قاعدة بيانات أو ترسل كلمات المرور، ويقترح الطريقة الآمنة، ويسألك قبل النشر. يفهم الأمر كما يفهمه الجهاز، فلا يوقف جملة تذكر الأمر فقط. لا يُثبَّت إلا بطلبك، ويُزال بأمر واحد.

مثال: «أريد أن أترك Claude يعمل وحده. امنعه من حذف عملي أو النشر دون سؤالي.»

#### 3. تتبّع المصادر

المهارة: [`source-tracer`](plugins/ai-agents/skills/source-tracer/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/source-tracer.zip)

تعطيها تقريرًا أو جوابًا من الذكاء الاصطناعي ومعه المصادر، فتبحث عن كل رقم وتاريخ واقتباس فيها: ما الموجود، وما لا يوجد في أي مصدر، وأين تغيّرت كلمات الاقتباس، وأي رقم نُقل من موضوع آخر. تعرف الأرقام المقرّبة والنسب المحسوبة، وتكتب صفحة ملوّنة تفتحها على هاتفك. تعمل بكل اللغات ومع Word وPDF وExcel.

مثال: «كتبت هذا التقرير من هذه الملفات الثلاثة. هل كل الأرقام والاقتباسات فيه صحيحة؟»

#### 4. مقابلة الخطة

المهارة: [`plan-interview`](plugins/ai-agents/skills/plan-interview/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/plan-interview.zip)

تسألك عما لم تقرره بعد في خطتك، سؤالين إلى أربعة في كل مرة، ومع كل سؤال نصيحة وسببها. تحفظ الأجوبة في ملف واحد تكمل منه في محادثة أخرى، وإذا غيّرت جوابًا قالت لك أي الأجوبة بعده يجب أن تراجعها، وتنبهك إذا زاد مجموع التكاليف على ميزانيتك. فيها قوائم بما ينساه الناس عند فتح محل أو إقامة حفل أو سفر أو تطبيق أو بحث أو انتقال من بيت.

مثال: «أريد فتح مقهى صغير. اسألني عن كل ما يجب أن أقرره قبل أن أبدأ.»

#### 5. فحص ملاحظات الوكيل

المهارة: [`agent-notes-check`](plugins/ai-agents/skills/agent-notes-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/agent-notes-check.zip)

تقارن ملفات التعليمات التي يقرؤها الوكيل، مثل CLAUDE.md وAGENTS.md، بالمشروع نفسه: ملفات لم تعد موجودة وأين صارت، وأوامر لا وجود لها، وإصدارات قديمة، وقواعد مكررة أو متعارضة، ونصائح لا تغيّر شيئًا، وكم تأخذ من كل محادثة.

مثال: «Claude يتجاهل ملف CLAUDE.md عندي. هل فيه شيء لم يعد صحيحًا؟»

#### 6. طبيب المهارات

المهارة: [`skill-doctor`](plugins/ai-agents/skills/skill-doctor/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/skill-doctor.zip)

لمن يكتب مهارات بنفسه. تبيّن لماذا لا تُحمَّل المهارة أو لا تبدأ أبدًا: خطأ في الأسطر الأولى، ووصف لا يقول متى تُستعمل، وملفات مذكورة غير موجودة، وخيارات لا يعرفها البرنامج، ومهارتان تتنافسان على الطلب نفسه.

مثال: «كتبت مهارة لكن Claude لا يستعملها أبدًا. ما السبب؟»

</details>

<details>
<summary><b>الحياة اليومية</b> (10)</summary>

كلها معًا في Claude Code: `/plugin install tested-everyday-tools@tested-agent-skills`

#### 7. تقسيم المصاريف المشتركة

المهارة: [`shared-expenses-settler`](plugins/everyday-life/skills/shared-expenses-settler/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/shared-expenses-settler.zip)

تعطيها ما دفعه كل شخص ومن يشارك في كل مصروف، من جدول Excel أو من رسائلكم، فتحسب حصة كل واحد ومن يدفع لمن بأقل عدد من التحويلات. تناسب الرحلات والسكن المشترك والحفلات، وتجمع أكثر من عملة إذا أعطيتها سعر الصرف.

مثال: «دفعت آنا 90 للعشاء وبن 30 للتاكسي، وكانت مي معنا. من يدفع لمن؟»

#### 8. ملخص المصاريف

المهارة: [`spending-summary`](plugins/everyday-life/skills/spending-summary/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/spending-summary.zip)

تجمع كشف حسابك أو بطاقتك حسب الفئة والشهر: كم ذهب إلى الطعام والمواصلات والاشتراكات، وتقارنه بميزانية تحددها. أنت وClaude تحددان فئة كل متجر، والبرنامج يجمع دون أن يضيع سطر. تعمل مع كشوف نحو 50 دولة، وليست نصيحة مالية.

مثال: «هذا كشف حسابي لستة أشهر. أين يذهب مالي؟»

#### 9. كاشف الاشتراكات المتكررة

المهارة: [`recurring-charges-finder`](plugins/everyday-life/skills/recurring-charges-finder/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/recurring-charges-finder.zip)

تقرأ كشف الحساب أو البطاقة (CSV أو Excel، ثلاثة أشهر على الأقل، ويمكن إعطاؤها عدة ملفات معًا) وتستخرج ما يتكرر كل أسبوع أو شهر أو ربع سنة أو سنة، مع تكلفته السنوية وما ارتفع سعره. تفهم أشكال التواريخ والأرقام وأسماء الأعمدة في كشوف نحو 50 دولة. لا تلغي شيئًا، فالقرار لك.

مثال: «هذا كشف حسابي. ما الاشتراكات التي أدفعها؟»

#### 10. شرح رمز QR

المهارة: [`qr-code-explainer`](plugins/everyday-life/skills/qr-code-explainer/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/qr-code-explainer.zip)

تشرح ما بداخل رمز QR قبل أن تفتح رابطًا أو تدفع: روابط وشبكات Wi-Fi وبطاقات اتصال وتذاكر، ورموز دفع وفواتير من دول كثيرة. تنبهك إلى العنوان المزيف والرمز التالف والرمز الذي يسلّم حسابك لغيرك. لا تفتح شيئًا، وغياب التحذير لا يعني أن الرمز آمن. قراءة الصورة نفسها تحتاج إلى حزمة opencv.

مثال: «وجدت هذا الرمز على عداد موقف السيارات. ماذا فيه قبل أن أدفع؟»

#### 11. حاسبة القروض والأقساط

المهارة: [`loan-planner`](plugins/everyday-life/skills/loan-planner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/loan-planner.zip)

تحسب القسط الشهري ومجموع الفائدة وأثر الدفع الإضافي، وتجيب أيضًا: كم أستطيع أن أقترض إذا دفعت 300 شهريًا، وكم شهرًا يستغرق ذلك؟ وتكشف النسبة الحقيقية خلف «الفائدة الثابتة» أو الرسوم لتقارن العروض. تفترض أقساطًا متساوية ونسبة لا تتغير، وليست نصيحة مالية.

مثال: «قرض 10,000 بفائدة ثابتة 8% لمدة 36 شهرًا. كم يكلفني فعلًا؟»

#### 12. تعديل مقادير الوصفة

المهارة: [`recipe-scaler`](plugins/everyday-life/skills/recipe-scaler/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/recipe-scaler.zip)

تكبّر الوصفة أو تصغّرها لعدد آخر من الأشخاص أو لصينية بحجم مختلف، بمقادير يمكن قياسها في المطبخ، وتنبهك إلى الملح والخميرة والبيض. تقرأ وصفات بنحو 30 لغة، وتحوّل الأكواب والأونصات ودرجات فهرنهايت في الوصفات الأمريكية إلى مللتر وغرام ومئوية.

مثال: «هذه الوصفة لأربعة أشخاص. اجعلها لعشرة.»

#### 13. صانع ملفات التقويم

المهارة: [`calendar-file-maker`](plugins/everyday-life/skills/calendar-file-maker/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/calendar-file-maker.zip)

تحوّل قائمة مواعيد أو جدول دوام أو محاضرات من Excel أو من كلامك إلى ملف يفتح في تقويم Google أو Apple أو Outlook، بأي منطقة زمنية، مع التكرار والتذكير وأيام العطل التي تُتخطى والرحلات بين منطقتين. على Windows تحتاج إلى حزمة tzdata.

مثال: «محاضراتي كل ثلاثاء وخميس الساعة 9 حتى نهاية مايو. ضعها في تقويمي مع تذكير.»

#### 14. تنظيف خصوصية الصور

المهارة: [`photo-privacy-cleaner`](plugins/everyday-life/skills/photo-privacy-cleaner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/photo-privacy-cleaner.zip)

تعرض البيانات المخفية داخل الصورة (مكان التصوير والتاريخ ونوع الهاتف) وتزيلها من نسخة جديدة دون إعادة ضغط الصورة. تعمل مع JPEG وPNG وWebP، ولا تخفي ما يظهر في الصورة نفسها كالوجوه وأرقام البيوت.

مثال: «أزل موقع التصوير من هذه الصور قبل أن أنشرها.»

#### 15. كاشف الملفات المكررة

المهارة: [`duplicate-file-finder`](plugins/everyday-life/skills/duplicate-file-finder/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/duplicate-file-finder.zip)

تجد الملفات المتطابقة في محتواها ولو اختلفت أسماؤها، وتحسب المساحة الضائعة. لا تحذف شيئًا، وإذا وافقت تنقل النسخ الزائدة إلى مجلد آخر، ويمكنها إرجاعها كما كانت. الصورة نفسها بحجم آخر لا تُعدّ مكررة.

مثال: «في مجلد الصور نسخ كثيرة. ما المكرر منها وكم يأخذ من المساحة؟»

#### 16. إخفاء البيانات الخاصة

المهارة: [`private-data-redactor`](plugins/everyday-life/skills/private-data-redactor/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/private-data-redactor.zip)

تبدّل الإيميلات وأرقام الهواتف والحسابات والبطاقات والهويات والمفاتيح، والأسماء التي تحددها أنت، بعلامات قبل المشاركة، ويمكنها إرجاعها لاحقًا. ملف Word يبقى بشكله وتُنظَّف تعليقاته وأسماء كتّابه، وفي الجداول تُخفى أعمدة كاملة. تعمل بأي لغة. تقلل الخطر ولا تجعل النص مجهول الهوية تمامًا.

مثال: «أخفِ الأسماء والأرقام في هذا العقد قبل أن أرسله للمحاسب.»

</details>

<details>
<summary><b>المحلات الصغيرة</b> (8)</summary>

كلها معًا في Claude Code: `/plugin install tested-shop-tools@tested-agent-skills`

#### 17. صانع الفواتير

المهارة: [`invoice-maker`](plugins/small-shop/skills/invoice-maker/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/invoice-maker.zip)

تصنع فاتورة أو عرض سعر أو إيصالًا في صفحة مرتبة للطباعة أو الحفظ PDF، بمجاميع مضبوطة وخصم وضريبة أو ضريبتين، بـ35 لغة وأي عملة، ولزبون واحد أو لعشرات من جدول واحد. لا تعرف قانون بلدك، والفاتورة الإلكترونية الرسمية شيء آخر.

مثال: «اصنع فاتورة لشركة Acme: تصميم شعار 450 وموقع 12 ساعة بـ60، والضريبة 19%.»

#### 18. نقطة التعادل

المهارة: [`break-even-planner`](plugins/small-shop/skills/break-even-planner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/break-even-planner.zip)

من سعر البيع وتكلفة القطعة والمصاريف الثابتة تحسب كم قطعة يجب أن تبيع لتغطي تكاليفك، وكم قطعة إضافية يكلفك الخصم، بأي عملة. تعمل لمنتج واحد أو لمتوسط منتجاتك.

مثال: «أبيع القطعة بـ25 وتكلفني 14، ومصاريفي الثابتة 1,200 شهريًا. كم يجب أن أبيع؟»

#### 19. مدقق حساب الفواتير

المهارة: [`invoice-math-check`](plugins/small-shop/skills/invoice-math-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/invoice-math-check.zip)

تعيد حساب الفاتورة سطرًا سطرًا (الكمية والخصم وضريبة أو ضريبتان والتقريب)، من ملف Excel كما وصلك أو من أرقام تنسخها، وتدلك على أول رقم خطأ وسببه المرجّح. تفحص الحساب فقط، لا صحة الأسعار ولا قانون الضريبة في بلدك.

مثال: «هل حساب هذه الفاتورة صحيح؟»

#### 20. تحديث قائمة الأسعار

المهارة: [`price-list-updater`](plugins/small-shop/skills/price-list-updater/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/price-list-updater.zip)

ترفع أو تخفض أسعار قائمة كاملة أو قسم منها بنسبة أو مبلغ، بتقريب مرتب، وتحذرك من ربح صار قليلًا. ملف Excel يبقى بألوانه ومعادلاته وبقية أوراقه، وتبقى العملة وشكل الأرقام كما هي، ومعها السعر القديم.

مثال: «ارفع أسعار الأحذية 8% وقرّبها إلى 0.05.»

#### 21. مخطط إعادة الطلب

المهارة: [`reorder-planner`](plugins/small-shop/skills/reorder-planner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/reorder-planner.zip)

من سجل مبيعاتك ومخزونك (ملفان أو ورقتان في ملف Excel واحد) ومدة التوصيل تخبرك ماذا تطلب من المورّد ومتى وكم، وتكتب قائمة الطلب. مبيعات ثلاثة أشهر أو أكثر أفضل.

مثال: «هذه مبيعاتي ومخزوني، والتوصيل 7 أيام. ماذا أطلب الآن؟»

#### 22. جدول المناوبات

المهارة: [`shift-planner`](plugins/small-shop/skills/shift-planner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/shift-planner.zip)

تصنع جدول دوام عادلًا لفريق صغير يحترم أيام الإجازة وحدود كل موظف في الأسبوع، بأي عطلة أسبوعية وبعدد أكبر في الأيام المزدحمة، وتبيّن المناوبات التي لا يغطيها أحد. لا تعرف قانون العمل، فراجع الجدول قبل اعتماده.

مثال: «عندي أربعة موظفين، صباحًا ومساءً، ونغلق يوم الأحد. رتّب جدول الشهر القادم.»

#### 23. طول الرسائل النصية

المهارة: [`sms-length-check`](plugins/small-shop/skills/sms-length-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/sms-length-check.zip)

تحسب كم رسالة ستدفع ثمنها فعلًا، وتُظهر الحرف الذي يرفع التكلفة وتقترح صياغة أرخص. بالحروف اللاتينية تتسع الرسالة لـ160 حرفًا، وبالعربية والروسية والهندية والصينية أو مع رمز تعبيري لـ70 حرفًا فقط. ومع جدول زبائنك تكتب رسالة باسم كل واحد وتحسب تكلفتها كلها.

مثال: «سأرسل هذا العرض إلى 2000 زبون. كم رسالة ستُحسب؟»

#### 24. فحص الآيبان وأرقام الحسابات

المهارة: [`iban-check`](plugins/small-shop/skills/iban-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/iban-check.zip)

تتأكد من صحة كتابة رقم الحساب دون إنترنت: الآيبان في كل دولة، ورقم التوجيه الأمريكي، وCLABE المكسيكي، وCBU الأرجنتيني، وشكل رمزي IFSC الهندي وBIC. لرقم واحد أو لقائمة Excel كاملة تعود إليك والنتيجة في كل سطر. صحة الكتابة لا تعني أن الحساب موجود، ولا تبيّن لمن هو.

مثال: «تأكد من أرقام الآيبان في هذا الملف قبل التحويل.»

</details>

<details>
<summary><b>الدراسة والبحث</b> (6)</summary>

كلها معًا في Claude Code: `/plugin install tested-study-tools@tested-agent-skills`

#### 25. صانع بطاقات الحفظ

المهارة: [`flashcard-builder`](plugins/study/skills/flashcard-builder/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/flashcard-builder.zip)

تحوّل ملاحظاتك أو فصلًا من كتاب أو قائمة كلمات، بأي لغة، إلى بطاقات حفظ جيدة، وتفحص أخطاءها الشائعة. تكتب ملفًا لبرنامج Anki، أو صفحة واحدة تتدرب بها على الهاتف دون إنترنت ودون تطبيق، أو جدولًا لتطبيقات أخرى.

مثال: «اصنع بطاقات حفظ من هذا الفصل.»

#### 26. مخطط الدراسة

المهارة: [`study-planner`](plugins/study/skills/study-planner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/study-planner.zip)

توزع المواضيع على الأيام حتى امتحان واحد أو عدة امتحانات: الأقرب والأصعب أولًا، ثم مراجعة بعد 1 و3 و7 و14 و30 يومًا، وأيام أخيرة للمراجعة العامة، بساعات مختلفة لعطلة الأسبوع. وإذا لم يكفِ الوقت تقول لك ذلك بصراحة.

مثال: «عندي ثلاثة امتحانات في فبراير وأستطيع ساعتين يوميًا. رتّب هذه المواضيع.»

#### 27. مستخرج المفردات

المهارة: [`vocabulary-miner`](plugins/study/skills/vocabulary-miner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/vocabulary-miner.zip)

تأخذ ترجمة فيلم أو كتابًا إلكترونيًا أو أي نص باللغة التي تتعلمها، من نحو 50 لغة، وتستخرج الكلمات الجديدة الأكثر تكرارًا مع جملة مثال لكل منها، وتتجاوز الشائع جدًا وما تعرفه. الصينية واليابانية والتايلاندية تحتاج إلى حزمة تفصل الكلمات، وجمع صيغ الكلمة الواحدة يعمل للإنجليزية فقط.

مثال: «ما أهم 15 كلمة جديدة في ترجمة هذا الفيلم؟»

#### 28. صانع الاختبارات

المهارة: [`quiz-page-builder`](plugins/study/skills/quiz-page-builder/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/quiz-page-builder.zip)

تصنع اختبار اختيار من متعدد في صفحة ويب واحدة تصحح نفسها، تعمل دون إنترنت وعلى الهاتف، ومعها ورقة للطباعة وصفحة بالأجوبة. أزرارها جاهزة بـ35 لغة، ويمكنك ترجمتها إلى غيرها. للتدريب لا للامتحانات الرسمية، لأن الأجوبة داخل الصفحة.

مثال: «اصنع اختبارًا من عشرة أسئلة على هذا الدرس.»

#### 29. مدقق المراجع

المهارة: [`citation-checker`](plugins/study/skills/citation-checker/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/citation-checker.zip)

تقارن الاستشهادات في متن البحث وحواشيه بقائمة المراجع، بنحو 40 لغة، فتجد المصدر الناقص أو غير المستخدم أو المختلف في السنة. تقرأ Word وOpenDocument وPDF وMarkdown والنص العادي، ولا تحكم هل المصدر يدعم الجملة.

مثال: «طابق مراجع بحثي مع المتن قبل التسليم.»

#### 30. حجم عينة التجربة

المهارة: [`pilot-size-planner`](plugins/study/skills/pilot-size-planner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/pilot-size-planner.zip)

تخبرك كم شخصًا يجب أن يجرّب تطبيقك أو جهازك قبل أن تقول إنه ينجح بنسبة معينة، وماذا تثبت تجربة صغيرة فعلًا: عشرة من عشرة تثبت نحو 74% لا 100%.

مثال: «نجح التطبيق مع 27 شخصًا من 29. ماذا يثبت هذا؟»

</details>

<details>
<summary><b>المكتب والوظائف</b> (7)</summary>

كلها معًا في Claude Code: `/plugin install tested-office-tools@tested-agent-skills`

#### 31. دمج المراسلات

المهارة: [`mail-merge`](plugins/office/skills/mail-merge/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/mail-merge.zip)

تملأ رسالة أو عقدًا أو شهادة في Word لكل سطر من جدول، ويبقى الخط والشكل كما هو: ملف لكل شخص أو ملف واحد للطباعة. تكتب التاريخ والمبلغ بالشكل الذي تريده، وتنبهك إلى الخانات الفارغة قبل البدء. لا ترسل شيئًا بنفسها.

مثال: «اصنع شهادة لكل طالب في هذه القائمة من نموذج Word هذا.»

#### 32. حاسبة ساعات العمل

المهارة: [`timesheet-calculator`](plugins/office/skills/timesheet-calculator/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/timesheet-calculator.zip)

تجمع ساعات عملك بالدقيقة: الاستراحات، والدوام الذي يمتد بعد منتصف الليل، والساعات الإضافية في اليوم أو الأسبوع، والليل والعطلة، ورصيد الساعات، والأجر. تقرأ الوقت كيفما كُتب، وتنبهك إلى نهاية ناقصة أو دوامين متداخلين. لا تعرف قانون العمل ولا عقدك.

مثال: «هذه ساعات دوامي في يناير، والإضافي بعد 8 ساعات. كم ساعة وكم الأجر؟»

#### 33. وقت الاجتماع بين الدول

المهارة: [`meeting-time-finder`](plugins/office/skills/meeting-time-finder/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/meeting-time-finder.zip)

تجد أوقاتًا تناسب أشخاصًا في مدن مختلفة حسب ساعات عمل كل منهم وعطلته، وتنبهك إلى تغيير التوقيت الصيفي. وتنبهك أيضًا إذا كانت بيانات التوقيت في الجهاز أقدم من قواعد 2026 الجديدة في المغرب وكوبا وكندا. تعرف نحو 690 مدينة ودولة، ولا تعرف العطل الرسمية.

مثال: «اجتماع 45 دقيقة بين ساو باولو ومومباي ونيويورك. متى يكون؟»

#### 34. حاسبة أيام العمل

المهارة: [`workday-calculator`](plugins/office/skills/workday-calculator/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/workday-calculator.zip)

تعدّ أيام العمل بين تاريخين أو لكل سطر في جدول إجازات، أو تجد التاريخ بعد عدد من أيام العمل أو الأسابيع أو الأشهر، مع عطلة أي بلد وأعياده التي تحددها، وأنصاف الأيام، وأيام العطلة التي يُعمل فيها تعويضًا.

مثال: «ما التاريخ بعد 10 أيام عمل من 4 يناير في بلدي، مع العطل الرسمية؟»

#### 35. مصفوفة القرار

المهارة: [`decision-matrix`](plugins/office/skills/decision-matrix/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/decision-matrix.zip)

تقارن خياراتك حسب معايير لكل منها وزن وترتبها، وتبيّن أي وزن لو تغيّر لتغيّر الفائز. القرار يبقى لك.

مثال: «عندي ثلاثة عروض عمل. قارنها حسب الراتب والمسافة وفرص التطور.»

#### 36. مطابقة السيرة مع الوظيفة

المهارة: [`cv-job-match`](plugins/office/skills/cv-job-match/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/cv-job-match.zip)

تقارن سيرتك الذاتية (Word أو PDF أو نص) بإعلان الوظيفة باللغة نفسها، من نحو 50 لغة، وتبيّن ما يطلبه الإعلان ولا يظهر في سيرتك، دون أن تخترع مهارة أو خبرة. وتنبهك إلى ما تفقده برامج الشركات عادة، مثل رقم الهاتف في رأس الصفحة. تقارن الكلمات ولا تحكم على خبرتك.

مثال: «هذه سيرتي وهذا الإعلان. ماذا ينقصني؟»

#### 37. حكم اختبار A/B

المهارة: [`ab-test-judge`](plugins/office/skills/ab-test-judge/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/ab-test-judge.zip)

تقول هل في اختبارك بين نسختين فائز حقيقي، وكم قد يكون الفرق، وكم زائرًا تحتاج قبل أن تبدأ.

مثال: «النسخة الأولى باعت 120 من 2400 زائر، والثانية 156 من 2380. هل هناك فائز؟»

</details>

<details>
<summary><b>الجداول والمستندات</b> (4)</summary>

كلها معًا في Claude Code: `/plugin install tested-table-tools@tested-agent-skills`

#### 38. طبيب الجداول

المهارة: [`csv-doctor`](plugins/tables/skills/csv-doctor/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/csv-doctor.zip)

تفحص جدولًا تالفًا من أي بلد، CSV أو Excel (الترميز القديم والفواصل والأسطر المزاحة والتواريخ المختلطة والأصفار الضائعة) وتكتب نسخة نظيفة، وإذا أردت بتواريخ وأرقام حقيقية في Excel. لا تخمّن قيمة ولا تمس الملف الأصلي.

مثال: «الحروف في هذا الملف تظهر رموزًا غريبة. ما مشكلته؟»

#### 39. مقارنة نسختين من جدول

المهارة: [`csv-compare`](plugins/tables/skills/csv-compare/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/csv-compare.zip)

تقارن نسختين من جدول، Excel أو CSV أو واحدًا من كل نوع، وتُظهر بالضبط الصفوف الجديدة والمحذوفة وكل خلية تغيّرت بقيمتها القديمة والجديدة. تجد العمود الذي يميّز الصفوف بنفسها، ولا تعدّ اختلاف كتابة الرقم أو التاريخ تغييرًا.

مثال: «ما الذي تغيّر بين قائمة أسعار الشهر الماضي وهذا الشهر؟»

#### 40. مطابقة قائمتين

المهارة: [`list-matcher`](plugins/tables/skills/list-matcher/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/list-matcher.zip)

تجمع بين قائمتين كُتبت الأسماء فيهما بشكل مختلف: من في القائمتين، ومن ناقص، ومن لم يدفع. تتجاوز الحروف الكبيرة والتشكيل وترتيب الاسم والأخطاء المطبعية، وتجد الاسم داخل سطر كشف الحساب وتجمع ما دفعه كل واحد. ما تشك فيه تعرضه عليك لتقرر.

مثال: «هذه قائمة الأعضاء وهذا كشف الحساب. من لم يدفع الاشتراك بعد؟»

#### 41. فحص روابط المستندات

المهارة: [`doc-link-check`](plugins/tables/skills/doc-link-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/doc-link-check.zip)

تجد الروابط والعناوين والصور المكسورة داخل مجلد ملفات Markdown قبل النشر، بأي لغة. روابط الإنترنت تعدّها ولا تفتحها.

مثال: «افحص روابط ملفات التوثيق في مشروعي.»

</details>

<details>
<summary><b>الفيديو والتصميم</b> (8)</summary>

كلها معًا في Claude Code: `/plugin install tested-video-design-tools@tested-agent-skills`

#### 42. مصلح ملفات الترجمة

المهارة: [`subtitle-fixer`](plugins/video-design/skills/subtitle-fixer/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/subtitle-fixer.zip)

تصلح ملفات الترجمة (SRT وVTT وASS) بأي لغة وترميز قديم: التداخل والأسطر الطويلة والنص السريع على القراءة والتوقيت المتقدم أو المتأخر. وعند ترجمتها إلى لغة أخرى تحفظ التوقيت وتتأكد ألا يضيع سطر. لا تغيّر الكلمات دون موافقتك.

مثال: «الترجمة متأخرة ثانية ونصف. أصلحها.»

#### 43. تصغير حجم الفيديو

المهارة: [`video-size-planner`](plugins/video-design/skills/video-size-planner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/video-size-planner.zip)

تجعل الفيديو تحت حجم محدد (للإيميل أو تطبيق مراسلة أو موقع رفع) باختيار الإعدادات المناسبة. التحويل نفسه يحتاج إلى برنامج ffmpeg، ومن دونه تعطيك الإعدادات والأوامر.

مثال: «أريد هذا الفيديو أقل من 25 ميغابايت.»

#### 44. فصول يوتيوب

المهارة: [`youtube-chapters`](plugins/video-design/skills/youtube-chapters/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/youtube-chapters.zip)

تساعد على صنع فصول الفيديو من ملف ترجمته أو من النص المنسوخ من صفحة الفيديو، بأي لغة، وتتأكد أن يوتيوب سيقبلها: تبدأ من 0:00، وثلاثة فصول على الأقل، وكل فصل 10 ثوانٍ أو أكثر.

مثال: «هذه ترجمة الفيديو. اقترح الفصول لوصفه.»

#### 45. فحص دقة الطباعة

المهارة: [`print-size-check`](plugins/video-design/skills/print-size-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/print-size-check.zip)

تخبرك هل دقة الصورة تكفي لطباعتها بحجم مثل A4 أو Letter أو 10×15 سم أو 4×6 بوصات أو صورة جواز، وكم سيُقص منها، وما أكبر حجم جيد. تقيس عدد النقاط لا وضوح اللقطة.

مثال: «هل تصلح هذه الصورة للطباعة بحجم A4؟»

#### 46. إصلاح تباين الألوان

المهارة: [`color-contrast-fixer`](plugins/video-design/skills/color-contrast-fixer/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/color-contrast-fixer.zip)

تقيس هل النص مقروء فوق لون خلفيته حسب معيار WCAG، وتقترح أقرب لون ينجح. تفحص زوجًا واحدًا، أو ملف CSS كاملًا بوضعيه الفاتح والداكن.

مثال: «هل يُقرأ النص الرمادي #8a8a8a على خلفية بيضاء؟»

#### 47. لوحة ألوان العلامة

المهارة: [`brand-palette-maker`](plugins/video-design/skills/brand-palette-maker/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/brand-palette-maker.zip)

من لون علامتك تبني تدرجًا من 11 درجة، مع ألوان للوضع الفاتح والداكن تضمن القراءة بالحساب، بصيغة CSS أو Flutter أو JSON.

مثال: «لون علامتي #0f766e. ابنِ لوحة ألوان للتطبيق.»

#### 48. فحص الصفحة لمحركات البحث

المهارة: [`page-seo-check`](plugins/video-design/skills/page-seo-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/page-seo-check.zip)

تفحص ملف HTML محفوظًا بأي لغة: العنوان والوصف والعناوين الفرعية ونصوص الصور واللغة وصورة المعاينة. لا تقيس السرعة ولا تعدك بترتيب في البحث.

مثال: «ماذا ينقص صفحتي لمحركات البحث؟»

#### 49. فحص تصميم الصفحة

المهارة: [`page-design-check`](plugins/video-design/skills/page-design-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/page-design-check.zip)

تقرأ شيفرة صفحتك أو تطبيقك وتحدد بالملف والسطر ما يمنع الناس من استعمالها، مثل زر لا تصل إليه لوحة المفاتيح ونص باهت وحقل بلا اسم، وما يجعلها بطيئة أو تقفز، وعلامات القالب الجاهز مثل التدرج البنفسجي والكلمات التي تصلح لكل منتج. وتنبه إلى ما ينقلب خطأ في العربية والعبرية والفارسية والأردية.

مثال: «صممت هذه الصفحة بالذكاء الاصطناعي. هل يستطيع الجميع استعمالها، وهل تبدو مثل كل الصفحات؟»

</details>

<details>
<summary><b>المبرمجون</b> (11)</summary>

كلها معًا في Claude Code: `/plugin install tested-developer-tools@tested-agent-skills`

#### 50. فحص ملفات الإعدادات env

المهارة: [`env-file-check`](plugins/developers/skills/env-file-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/env-file-check.zip)

تقارن ملف env بملف المثال وبما يقرؤه الكود فعلًا: إعدادات ناقصة أو فارغة أو غير مستخدمة، وأسرار محفوظة في git. تطبع الأسماء فقط، لا القيم.

مثال: «التطبيق لا يعمل على جهاز زميلي. افحص إعدادات البيئة.»

#### 51. شرح جدولة cron

المهارة: [`cron-explainer`](plugins/developers/skills/cron-explainer/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/cron-explainer.zip)

تشرح تعبير cron وتعرض مواعيد التشغيل القادمة بأي منطقة زمنية، وتحذرك من مصائده المعروفة. على Windows تحتاج إلى حزمة tzdata.

مثال: «متى يعمل هذا التعبير فعلًا: `0 9 13 * 5`؟»

#### 52. اختبار التعابير النمطية

المهارة: [`regex-tester`](plugins/developers/skills/regex-tester/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/regex-tester.zip)

تختبر التعبير على أمثلة يجب أن تطابق وأمثلة يجب ألا تطابق، وتكشف النمط الذي قد يجمّد الخادم.

مثال: «اكتب نمطًا لشهر بصيغة 2026-12 واختبره.»

#### 53. تغييرات تكسر واجهة API

المهارة: [`openapi-breaking-changes`](plugins/developers/skills/openapi-breaking-changes/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/openapi-breaking-changes.zip)

تقارن نسختين من ملف OpenAPI وتذكر ما سيكسر التطبيقات المثبتة عند المستخدمين. ملفات YAML تحتاج إلى حزمة pyyaml.

مثال: «هل يكسر هذا التعديل تطبيق الهاتف القديم؟»

#### 54. مخاطر تعديل قاعدة البيانات

المهارة: [`migration-risk-check`](plugins/developers/skills/migration-risk-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/migration-risk-check.zip)

تقرأ تعديلات PostgreSQL قبل تنفيذها وتشير إلى ما يقفل الجداول أو يفقد البيانات، مع طريقة أسلم. لا تتصل بقاعدة البيانات.

مثال: «افحص هذا التعديل على قاعدة البيانات قبل النشر.»

#### 55. تلخيص ملفات السجل

المهارة: [`log-summary`](plugins/developers/skills/log-summary/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/log-summary.zip)

تختصر ملف سجل ضخمًا إلى رسائله المتكررة مع عددها ووقتها، وتبيّن ما ظهر جديدًا بعد وقت تحدده. وتقرأ أيضًا السجلات بصيغة JSON مثل سجلات Docker.

مثال: «تعطّل الخادم بعد الساعة 14:00. ما الجديد في السجل؟»

#### 56. كاشف الأحرف المخفية

المهارة: [`hidden-character-scan`](plugins/developers/skills/hidden-character-scan/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/hidden-character-scan.zip)

تكشف الأحرف غير المرئية والمتشابهة في الكود والنصوص، مثل ما يقلب ترتيب النص أو حرف من أبجدية أخرى داخل كلمة، ولا تعترض على ما هو طبيعي في لغته. وتنظف ملفات Word أيضًا مع بقاء شكلها.

مثال: «الكلمتان تبدوان متطابقتين والمقارنة تفشل. لماذا؟»

#### 57. فحص اتجاه الواجهة في Flutter

المهارة: [`flutter-rtl-check`](plugins/developers/skills/flutter-rtl-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/flutter-rtl-check.zip)

تقرأ كود Dart وتذكر الهوامش والمحاذاة المكتوبة باليسار واليمين التي ستظهر خطأ في اللغات التي تُكتب من اليمين، كالعربية والعبرية والفارسية والأردية. لا تغيّر أي ملف، ولا تفحص الأيقونات وحركات السحب.

مثال: «هل في تطبيقي أماكن تنكسر عند إضافة لغة تُكتب من اليمين؟»

#### 58. فحص التعديل

المهارة: [`change-check`](plugins/developers/skills/change-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/change-check.zip)

تقرأ تعديل الشيفرة قبل حفظه أو دمجه وتقول ما فعله بصمت: اختبار حُذف أو خُفّف، ونتيجة متوقعة تغيّرت لتوافق البرنامج، ودالة أزيلت وما زال غيرها يستعملها، وخطأ يُبتلع دون خبر، ومفتاح سري، وملف منسي. مفيدة خصوصًا بعد عمل قام به الذكاء الاصطناعي وحده.

مثال: «Claude أنهى العمل وكل الاختبارات تنجح. ماذا غيّر دون أن يخبرني؟»

#### 59. قوة الاختبارات

المهارة: [`test-strength-check`](plugins/developers/skills/test-strength-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/test-strength-check.zip)

تضع أخطاء صغيرة في نسخة من شيفرتك، واحدًا بعد آخر، وتشغّل الاختبارات لترى هل تلاحظها. ثم تعرض الأخطاء التي مرت والحالة التي تنقص في الاختبار، والدوال التي لا يستدعيها أي اختبار. ملفاتك لا تتغير. جُرّبت مع Python وJavaScript، وتقرأ أيضًا Java وGo وRust وPHP وC وغيرها.

مثال: «اختبارات هذه السلة تغطي 100% من الشيفرة. هل تكتشف خطأ في الحساب فعلًا؟»

#### 60. حصر الخطأ

المهارة: [`bug-shrinker`](plugins/developers/skills/bug-shrinker/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/bug-shrinker.zip)

تشغّل برنامجك مرات كثيرة وتضيّق مكان الخطأ بنفسها: كم مرة يحدث، وأصغر ملف ما زال يُظهره، وأين كان ذلك في الملف الأصلي، وأول تعديل في git سبّبه، والاختبار أو الإعداد الذي يفسد غيره. قيمة خاطئة في جدول من 2,000 سطر تُعرف بنحو 30 تشغيلًا. تعمل مع كل لغات البرمجة.

مثال: «برنامجي يتوقف مع هذا الملف الكبير. ما أصغر جزء منه يسبب الخطأ؟»

</details>

<details>
<summary><b>العربية</b> (5)</summary>

كلها معًا في Claude Code: `/plugin install tested-arabic-tools@tested-agent-skills`

#### 61. تفقيط المبالغ

المهارة: [`amount-in-words`](plugins/arabic/skills/amount-in-words/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/amount-in-words.zip)

تكتب المبلغ بالحروف للصكوك والوصولات والعقود، بالعربية بقواعد العدد الصحيحة وبالإنجليزية، لـ21 عملة.

مثال: «اكتب مبلغ 1,250,000 دينار بالحروف.»

#### 62. تحويل التاريخ الهجري

المهارة: [`hijri-date-converter`](plugins/arabic/skills/hijri-date-converter/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/hijri-date-converter.zip)

تحوّل بين الهجري والميلادي حسب تقويم أم القرى (من 1945 إلى 2077)، وتعرض رمضان والعيدين وعرفة. قد يختلف التاريخ في بلدك بيوم أو يومين حسب رؤية الهلال.

مثال: «متى أول رمضان 1448؟»

#### 63. تنظيف النص العربي

المهارة: [`arabic-text-cleaner`](plugins/arabic/skills/arabic-text-cleaner/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-text-cleaner.zip)

تصلح أخطاء الكتابة والنسخ دون تغيير الكلمات: الفواصل اللاتينية، والمسافات قبل الترقيم، والتطويل، والواو المنفصلة، والحروف المكسورة المنسوخة من PDF. ملف Word يبقى بخطوطه وجداوله.

مثال: «نظّف هذا النص المنسوخ من ملف PDF.»

#### 64. فحص الجمع في الترجمة

المهارة: [`arabic-plural-check`](plugins/arabic/skills/arabic-plural-check/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-plural-check.zip)

تجد في ملفات الترجمة (arb وJSON) رسائل تقول «11 منتجات» بدل «11 منتجًا»، لأن للعربية ست صيغ للعدد. تفحص الجمع فقط.

مثال: «راجع صيغ الجمع في ملف الترجمة العربية لتطبيقي.»

#### 65. البحث العربي الذي لا يفوّت

المهارة: [`arabic-search-fold`](plugins/arabic/skills/arabic-search-fold/SKILL.md) · [تنزيل ZIP](https://github.com/zaied11/tested-agent-skills/raw/main/downloads/arabic-search-fold.zip)

تضيف دالة صغيرة تجعل البحث يجد «أحمد» لمن يكتب «احمد»، وتتجاهل الهمزة والفرق بين ة وه وبين ى وي، والحركات وشكل الأرقام. بلغة TypeScript أو Python.

مثال: «البحث في تطبيقي لا يجد الأسماء التي فيها همزة.»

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
| Excel files · ملفات Excel | openpyxl | 23,040 خلية، قراءة وكتابة | 0 |

وجُرّبت أيضًا طرق كتابة المبالغ والتواريخ والأسماء والنصوص في العالم كله:

| ماذا | جُرّب على | النتيجة |
|---|---|---|
| المبالغ | 146,256 سعرًا كما تُكتب في 1,147 لغة ومنطقة | لم يُقرأ أي منها خطأ، ورُفض 190 برسالة |
| كشوف الحساب | 364 ملفًا تجريبيًا بأشكال 49 دولة | قُرئت كلها صحيحة |
| أرقام هواتف تُخفى | 4,401 جملة فيها أرقام 245 منطقة | بقي 111 رقمًا قصيرًا ظاهرًا |
| ترميزات النص القديمة | 42 زوجًا من لغة وترميز | تعرّف إلى 95% منها مع 12 اسمًا في الملف، ويعرض لك القراءات الأخرى |
| رموز الدفع | أمثلة منشورة من البرازيل والصين والتشيك وصربيا وسلوفاكيا وسويسرا وتايلاند ومنطقة اليورو | قُرئت كلها صحيحة |

شغّلها بنفسك: `python -m pytest` و`python tests/compare_with_libraries.py`
و`python tests/check_countries.py` و`python tests/check_public_projects.py`.

قد يبقى في البرنامج خطأ، وقد يستعمله الذكاء الاصطناعي بطريقة خاطئة. راجع النتيجة بنفسك قبل أن تحوّل مالًا أو توقّع عقدًا
أو تحذف ملفات. وإذا وجدت خطأ أو احتجت إلى مهارة غير موجودة أو لم يعمل شيء بلغتك أو في بلدك، [فاكتب لنا هنا](https://github.com/zaied11/tested-agent-skills/issues/new).

## الرخصة

رخصة MIT. جدول الآيبان مأخوذ من schwifty وجدول التاريخ الهجري من hijridate، وكلاهما برخصة MIT. وجدول الأرقام والتواريخ في الإضافة
النصية مأخوذ من Unicode CLDR برخصة Unicode، ودرجات الألوان في جدول التباين من Tailwind CSS برخصة MIT.

هذا عمل مستقل، ولا علاقة له بشركة Anthropic أو Google أو أي شركة أو جهة أخرى مذكورة هنا.
