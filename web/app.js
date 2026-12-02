// TenderGuard dashboard - plain JavaScript, no external libraries (works offline)
const T = {
  uz: {
    subtitle: "Davlat xaridlarida til biriktirish belgilarini aniqlash",
    f_updated: "Ma’lumotlar yangilangan", f_latest: "oxirgi bitim", f_next: "keyingi avtomatik yangilanish",
    f_running: "yangilanmoqda…", f_failed: "Oxirgi yangilanish amalga oshmadi — avvalgi natijalar ko‘rsatilmoqda",
    f_new: "Yangi natijalar tayyor — sahifani yangilang", f_newdeals: "yangi bitim",
    demo_off: "Nomlarni yashirish", demo_on: "Nomlar yashirilgan",
    fb_title: "Inspektor qarori", fb_confirmed: "Tekshiruvga olindi", fb_dismissed: "Asossiz", fb_in_review: "Ko‘rib chiqilmoqda",
    fb_note: "Izoh (ixtiyoriy)", fb_save: "Saqlash", fb_saved: "Saqlandi", fb_none: "Hali qaror yo‘q", case_card: "Ish kartasi (PDF)",
    fs_title: "Inspektorlar qarori", fs_empty: "Inspektorlar ish bo‘yicha qaror belgilagach, bu yerda tizimning real ma’lumotdagi aniqligi ko‘rinadi. Bu qarorlar keyinchalik modelni qayta o‘qitish uchun haqiqiy misollar bo‘ladi.",
    fs_text: (n, c, d, r, p) => `${n} ta juftlik ko‘rib chiqildi: ${c} tasi tekshiruvga olindi, ${d} tasi asossiz deb topildi, ${r} tasi ko‘rib chiqilmoqda. Real aniqlik (qaror qilinganlar orasida): <b>${p}</b>.`,
    reg_title: "Hududlar bo‘yicha xavfli juftliklar", reg_cov: p => `Buyurtmachi hududi lot ma’lumotlaridan olinadi; xavfli juftliklarning ${p} qismi uchun hudud ma’lum.`,
    m_region: "Hudud", reg_pairs: "juftlik",
    tab_entities: "Firmalar", ent_firms: "Yetkazib beruvchilar", ent_buyers: "Buyurtmachilar", ent_ph: "Nomi yoki STIR...",
    ent_sort_risky: "Xavfli juftliklar soni", ent_sort_max: "Eng yuqori ball", ent_sort_value: "Xavfli bitimlar qiymati", ent_sort_share: "Xavfli ulush",
    ent_intro_firms: "Bir nechta buyurtmachida xavfli deb topilgan firmalar. Firma bali — uning eng xavfli juftligi bali; nechta buyurtmachida takrorlanishi alohida ko‘rsatiladi.",
    ent_intro_buyers: "Xaridlarining katta qismi xavfli juftliklarga to‘g‘ri keladigan buyurtmachilar. Asosiy ko‘rsatkich — xarid qiymatining qancha qismi xavfli juftliklarda.",
    col_name: "Nomi", col_max: "Eng yuqori ball", col_risky: "Xavfli juftliklar", col_buyers: "Buyurtmachilar", col_suppliers: "Yetkazib beruvchilar",
    col_rings: "Guruhlarda", col_rvalue: "Xavfli qiymat, mln so‘m", col_rshare: "Xavfli ulush", col_deals: "Bitimlar", col_ring: "Navbatma-navbat",
    ent_pairs: "Juftliklari (ball bo‘yicha)", ent_rings: "Navbatma-navbat guruhlar", found: "ta topildi", yes: "ha", legal_title: "Qaysi normalar bo‘yicha tekshirish mumkin", law_link: "Qonun matni (lex.uz)",
    tab_overview: "Umumiy ko‘rinish", tab_pairs: "Xavfli juftliklar", tab_rotation: "Navbatma-navbat guruhlar",
    tab_model: "Model sifati", export: "Hisobot (CSV)",
    monthly_title: "Oylik savdolar va xavfli bitimlar", leg_deals: "Bitimlar", leg_flagged: "Xavfli juftliklar bitimlari",
    levels_title: "Xavf darajalari bo‘yicha juftliklar", market_title: "Bozor belgilari",
    top_title: "Eng yuqori xavfli 10 ta juftlik", search_ph: "Buyurtmachi, yetkazib beruvchi yoki STIR...",
    all_levels: "Barcha darajalar", lvl_vh: "Juda yuqori", lvl_h: "Yuqori", lvl_m: "O‘rta", lvl_l: "Past",
    all_types: "Barcha buyurtmachilar", budget: "Byudjet", corporate: "Korporativ",
    per_all: "Butun davr", per_m3: "Oxirgi 3 oy", per_m12: "Oxirgi 12 oy", per_custom: "Boshqa davr…",
    date_ph: "kk.oo.yyyy", bad_date: "Sana noto‘g‘ri: kk.oo.yyyy shaklida kiriting",
    per_from: "Davr boshi (shu sanadan keyin faol)", per_to: "Davr oxiri (shu sanagacha faol)",
    rot_search_ph: "Buyurtmachi, firma nomi yoki STIR...", rot_any_size: "Har qanday guruh",
    rot_2: "2 ta firma", rot_3: "3 ta firma", rot_4: "4 ta firma", rot_min_any: "Har qanday bitim soni",
    sort_score: "Saralash: xavf bali", sort_deals: "Saralash: bitimlar soni", sort_share: "Saralash: guruh ulushi",
    sort_alt: "Saralash: almashinish", sort_recent: "Saralash: oxirgi faollik", active: "faol",
    rot_intro: "Bir buyurtmachining savdolarini 2–4 ta firma navbatma-navbat yutayotgan holatlar — bozorni bo‘lib olish belgisi.",
    how_title: "Qanday ishlaydi",
    disclaimer: "Skrining signallari — huquqbuzarlik isboti emas. Yakuniy xulosa Raqobat qo‘mitasi inspektorlari tomonidan tekshiruv asosida chiqariladi. Ma’lumot manbai: etender.uzex.uz (ochiq ma’lumotlar).",
    k_deals: "Tahlil qilingan bitimlar", k_high: "Xavfli juftliklar (≥50)", k_highval: "Xavfli bitimlar qiymati",
    k_over: "Ehtimoliy ortiqcha to‘lov", k_rot: "Navbatma-navbat guruhlar", k_period: "Davr",
    m_two: "Faqat 2 ishtirokchili savdolar", m_low: "Boshlang‘ich narxdan <1% pasaygan",
    h_score: "Ball", h_customer: "Buyurtmachi", h_supplier: "Yetkazib beruvchi", h_deals: "Bitim", h_value: "Qiymat, mln so‘m",
    h_share: "Ulush", h_low: "<1% chegirma", found: "ta topildi",
    reasons: "Nega xavfli", ml_reasons: "Model omillari (SHAP)", scores: "Ballar tarkibi", rules: "Qoidalar",
    network: "Aloqalar tarmog‘i", net_hint: "Markazda buyurtmachi, atrofida g‘oliblar, tashqi halqada ular yutgan boshqa buyurtmachilar. Chiziq rangi = xavf.",
    winners: "Buyurtmachining g‘oliblari", timeline: "G‘oliblar ketma-ketligi (har bir kvadrat = 1 bitim)",
    deals_tbl: "Bitimlar", d_date: "Sana", d_start: "Boshl. narx", d_final: "Yakuniy narx", d_disc: "Chegirma", d_bid: "Ishtirokchi", d_lot: "Lot",
    m_deals: "Bitimlar soni", m_value: "Jami qiymat", m_overpay: "Ehtimoliy ortiqcha to‘lov",
    m_share: "Buyurtmachidagi ulushi", m_dep: "Yetkazib beruvchi bog‘liqligi", m_period: "Davr",
    group_share: "guruh ulushi", alternation: "almashinish", firms: "firma", inspect: "Tekshiruv uchun",
    hybrid: "Gibrid ball", tin: "STIR",
    b_title: "Model sifati: yashirin sun’iy kartellar bo‘yicha sinov",
    b_intro: (n, r) => `Real xarid ma’lumotlariga <b>${n}</b> ta sun’iy kartel (4 xil: ustunlik, navbatma-navbat yutish, soxta raqib, yashirin) joylashtirildi va <b>${r}</b> ta real buyurtmachi–yetkazib beruvchi juftligi orasiga aralashtirildi. XGBoost boshqa tasodifiy to‘plamda o‘qitilgan, ya’ni bu holatlarni oldin ko‘rmagan.`,
    b_cols: "“Top 2% da topildi” — yashirilgan kartellarning to‘liq reytingning birinchi 2% o‘rni ichiga tushgan ulushi (350 kartelga taxminan 260 o‘rin, ya’ni ko‘pi bilan 75%). Turlar bo‘yicha ustunlar — real juftliklarning top-2% chegarasidan yuqori ball olgan kartellar ulushi.",
    b_head: ["Usul", "ROC-AUC", "PR-AUC", "Top N aniqligi", "Top 2% da topildi", "Ustunlik", "Navbatma-navbat", "Soxta raqib", "Yashirin"],
    b_methods: { rules: "Qoidalar", iforest: "Isolation Forest", xgb: "XGBoost", hybrid: "Gibrid ball" },
    b_formula: w => `Gibrid ball = ${dec(w.rules)} × qoidalar + ${dec(w.xgb)} × XGBoost + ${dec(w.iforest)} × Isolation Forest (vaznlar quyidagi sinovlar asosida tanlangan).`,
    e_title: "Halol sinovlar", e_intro: "Uchta savol: natija tasodifiy omadmi? Model oldin ko‘rmagan kartel turini topa oladimi? Ballar aralashmasi qanday tanlangan?",
    e_stab: n => `1. Barqarorlik: ${n} ta mustaqil sinov to‘plami (o‘rtacha ± tarqalish)`,
    e_stab_head: ["Usul", "ROC-AUC", "Top-2% chegarasidan yuqori", "Ustunlik", "Navbatma-navbat", "Soxta raqib", "Yashirin"],
    e_lopo: "2. Model hech ko‘rmagan kartel turi: XGBoost shu tursiz qayta o‘qitildi va faqat shu turda sinaldi",
    e_lopo_head: ["Chiqarilgan tur", "XGBoost (u bilan)", "XGBoost (usiz)", "Gibrid (usiz)", "Qoidalar", "Isolation Forest"],
    e_lopo_note: (a, b, c) => `Ko‘rmagan turida XGBoost keskin pasayadi (navbatma-navbat: ${a} → ${b}), qoidalar esa uni ushlab qoladi (gibrid ${c}). Shuning uchun yakuniy ball faqat XGBoost'ga tayanmaydi. Yashirin kartellarni hech bir usul o‘rgatilmasdan topa olmaydi — bu ochiq cheklov.`,
    e_w: "3. Ballar aralashmasi qanday tanlangan: alohida tekshiruv to‘plamida izlandi, sinov to‘plamlarida baholandi",
    e_w_head: ["Aralashma", "Qoidalar", "XGBoost", "IF", "Ma’lum turlar", "Ko‘rilmagan turlar", "Umumiy"],
    e_w_lab: { previous: "Oldingi ekspert aralashmasi", best_known: "Faqat ma’lum turlar bo‘yicha eng yaxshi", best_robust: "Eng barqaror", best_robust_rules: "Eng barqaror, qoidalar ≥ 0,4", chosen: "Tanlangan (ishlatilmoqda)" },
    e_w_note: "Qoidalar kamida 40% ulushni saqlaydi: inspektor har bir belgini tekshirsa bo‘ladigan sabablar bilan asoslay olishi kerak. Isolation Forest'ga ataylab 10% qoldirildi — u sun’iy misollarimizdan hech narsa o‘rganmaydi, shuning uchun bu sinov uning foydasini to‘liq o‘lchay olmaydi.",
    b_caveat: "<b>Eslatma:</b> real juftliklar “toza” deb isbotlanmagan, ba’zilari haqiqiy kartel bo‘lishi mumkin. Shuning uchun bu ko‘rsatkichlar ehtiyotkor (past) baho.", bn: "mlrd so‘m", mln: "mln so‘m", ai_title: "Inspektor uchun xulosa", ai_template: "shablon (oflayn)",
    how: [
      "<b>Ma’lumot:</b> etender.uzex.uz ochiq ma’lumotlaridan 165 mingdan ortiq yakunlangan bitim (2021–2026).",
      "<b>Qoidalar (red flags):</b> bitta firma ustunligi, navbatma-navbat yutish, boshlang‘ich narxdan deyarli pasaymaslik, faqat 2 ishtirokchi, o‘xshash savdolarga nisbatan kam chegirma, bitta buyurtmachiga bog‘liqlik.",
      "<b>Isolation Forest:</b> bozordagi g‘ayrioddiy munosabatlarni o‘qituvchisiz aniqlaydi.",
      "<b>XGBoost:</b> real ma’lumotlarga joylashtirilgan sun’iy kartellarda o‘qitilgan (PU-learning), boshqa to‘plamda sinovdan o‘tkazilgan.",
      "<b>SHAP:</b> har bir ball uchun eng muhim omillarni ko‘rsatadi — inspektor nima uchun belgilanganini ko‘radi.",
      "<b>Natija:</b> gibrid ball (qoidalar, XGBoost va Isolation Forest aralashmasi); har kuni yangilanadi, ro‘yxat CSV shaklida."]
  },
  ru: {
    subtitle: "Выявление признаков сговора в государственных закупках",
    f_updated: "Данные обновлены", f_latest: "последняя сделка", f_next: "следующее автообновление",
    f_running: "обновляется…", f_failed: "Последнее обновление не удалось — показаны прежние результаты",
    f_new: "Готовы новые результаты — обновите страницу", f_newdeals: "новых сделок",
    demo_off: "Скрыть названия", demo_on: "Названия скрыты",
    fb_title: "Решение инспектора", fb_confirmed: "Взято в проверку", fb_dismissed: "Необоснованно", fb_in_review: "На рассмотрении",
    fb_note: "Комментарий (необязательно)", fb_save: "Сохранить", fb_saved: "Сохранено", fb_none: "Решения пока нет", case_card: "Карточка дела (PDF)",
    fs_title: "Решения инспекторов", fs_empty: "Когда инспекторы отметят решения по делам, здесь появится реальная точность системы. Эти решения станут настоящими примерами для переобучения модели.",
    fs_text: (n, c, d, r, p) => `Рассмотрено пар: ${n}; взято в проверку: ${c}, признано необоснованным: ${d}, на рассмотрении: ${r}. Реальная точность (среди решённых): <b>${p}</b>.`,
    reg_title: "Рискованные пары по регионам", reg_cov: p => `Регион заказчика берётся из данных лотов; он известен для ${p} рискованных пар.`,
    m_region: "Регион", reg_pairs: "пар",
    tab_entities: "Фирмы", ent_firms: "Поставщики", ent_buyers: "Заказчики", ent_ph: "Название или ИНН...",
    ent_sort_risky: "Число рискованных пар", ent_sort_max: "Наибольший балл", ent_sort_value: "Стоимость рискованных сделок", ent_sort_share: "Рискованная доля",
    ent_intro_firms: "Фирмы, отмеченные как рискованные у одного или нескольких заказчиков. Балл фирмы — балл её самой рискованной пары; число заказчиков, где она отмечена, показано отдельно.",
    ent_intro_buyers: "Заказчики, у которых большая часть закупок приходится на рискованные пары. Главный показатель — доля стоимости закупок в рискованных парах.",
    col_name: "Название", col_max: "Наибольший балл", col_risky: "Рискованные пары", col_buyers: "Заказчики", col_suppliers: "Поставщики",
    col_rings: "В группах", col_rvalue: "Рискованная стоимость, млн сум", col_rshare: "Рискованная доля", col_deals: "Сделки", col_ring: "Ротация",
    ent_pairs: "Пары (по баллу)", ent_rings: "Ротационные группы", found: "найдено", yes: "да", legal_title: "По каким нормам можно проверить", law_link: "Текст закона (lex.uz)",
    tab_overview: "Обзор", tab_pairs: "Рискованные пары", tab_rotation: "Ротационные группы", tab_model: "Качество модели",
    export: "Отчёт (CSV)", monthly_title: "Сделки по месяцам и рискованные сделки", leg_deals: "Сделки", leg_flagged: "Сделки рискованных пар",
    levels_title: "Пары по уровню риска", market_title: "Признаки рынка", top_title: "10 самых рискованных пар",
    search_ph: "Заказчик, поставщик или ИНН...", all_levels: "Все уровни", lvl_vh: "Очень высокий", lvl_h: "Высокий", lvl_m: "Средний", lvl_l: "Низкий",
    all_types: "Все заказчики", budget: "Бюджетные", corporate: "Корпоративные",
    per_all: "Весь период", per_m3: "Последние 3 месяца", per_m12: "Последние 12 месяцев", per_custom: "Другой период…",
    date_ph: "дд.мм.гггг", bad_date: "Неверная дата: введите в формате дд.мм.гггг",
    per_from: "Начало периода (активны после этой даты)", per_to: "Конец периода (активны до этой даты)",
    rot_search_ph: "Заказчик, название фирмы или ИНН...", rot_any_size: "Любой размер группы",
    rot_2: "2 фирмы", rot_3: "3 фирмы", rot_4: "4 фирмы", rot_min_any: "Любое число сделок",
    sort_score: "Сортировка: балл риска", sort_deals: "Сортировка: число сделок", sort_share: "Сортировка: доля группы",
    sort_alt: "Сортировка: чередование", sort_recent: "Сортировка: последняя активность", active: "активна",
    rot_intro: "Заказчики, у которых 2–4 фирмы поочерёдно выигрывают торги — признак раздела рынка.",
    how_title: "Как это работает",
    disclaimer: "Это сигналы для проверки, а не доказательство нарушения. Окончательное решение принимают инспекторы Комитета по конкуренции после проверки. Источник данных: etender.uzex.uz (открытые данные).",
    k_deals: "Проанализировано сделок", k_high: "Рискованные пары (≥50)", k_highval: "Стоимость рискованных сделок", k_over: "Возможная переплата",
    k_rot: "Ротационные группы", k_period: "Период", m_two: "Торги только с 2 участниками", m_low: "Снижение менее 1% от стартовой цены",
    h_score: "Балл", h_customer: "Заказчик", h_supplier: "Поставщик", h_deals: "Сделки", h_value: "Стоимость, млн сум",
    h_share: "Доля", h_low: "Скидка <1%", found: "найдено",
    reasons: "Почему это рискованно", ml_reasons: "Факторы модели (SHAP)", scores: "Состав балла", rules: "Правила",
    network: "Сеть связей", net_hint: "В центре заказчик, вокруг — поставщики-победители, внешнее кольцо — другие заказчики, у которых они выигрывают. Цвет линии = риск.",
    winners: "Победители у заказчика", timeline: "Последовательность победителей (каждый квадрат = 1 сделка)",
    deals_tbl: "Сделки", d_date: "Дата", d_start: "Стартовая цена", d_final: "Итоговая цена", d_disc: "Скидка", d_bid: "Участники", d_lot: "Лот",
    m_deals: "Число сделок", m_value: "Общая стоимость", m_overpay: "Возможная переплата", m_share: "Доля у заказчика",
    m_dep: "Зависимость поставщика", m_period: "Период", group_share: "доля группы", alternation: "чередование", firms: "фирмы",
    inspect: "Для проверки", hybrid: "Гибридный балл", tin: "ИНН", bn: "млрд сум", mln: "млн сум", ai_title: "Заключение для инспектора", ai_template: "шаблон (офлайн)",
    b_title: "Качество модели: проверка на скрытых синтетических картелях",
    b_intro: (n, r) => `В реальные данные закупок мы добавили <b>${n}</b> синтетических картелей (4 типа: доминирование, ротация, фиктивная заявка, скрытый) среди <b>${r}</b> реальных пар заказчик–поставщик. XGBoost обучен на другой случайной выборке, поэтому эти случаи для него новые.`,
    b_cols: "«Найдено в топ-2%» — доля скрытых картелей, попавших в первые 2% всего рейтинга (около 260 мест на 350 картелей, то есть максимум 75%). Столбцы по типам — доля картелей, получивших балл выше порога топ-2% реальных пар.",
    b_head: ["Метод", "ROC-AUC", "PR-AUC", "Точность в топ N", "Найдено в топ 2%", "Доминирование", "Ротация", "Фиктивная заявка", "Скрытый"],
    b_methods: { rules: "Правила", iforest: "Isolation Forest", xgb: "XGBoost", hybrid: "Гибридный балл" },
    b_formula: w => `Гибридный балл = ${dec(w.rules)} × правила + ${dec(w.xgb)} × XGBoost + ${dec(w.iforest)} × Isolation Forest (веса выбраны по проверкам ниже).`,
    e_title: "Честная проверка", e_intro: "Три вопроса: не случайна ли удача? Найдёт ли модель тип картеля, которого не видела? Как выбрана смесь баллов?",
    e_stab: n => `1. Устойчивость: ${n} независимых тестовых набора (среднее ± разброс)`,
    e_stab_head: ["Метод", "ROC-AUC", "Выше порога топ-2%", "Доминирование", "Ротация", "Фиктивная заявка", "Скрытый"],
    e_lopo: "2. Тип картеля, которого модель не видела: XGBoost переобучен без этого типа и проверен только на нём",
    e_lopo_head: ["Исключённый тип", "XGBoost (с ним)", "XGBoost (без него)", "Гибрид (без него)", "Правила", "Isolation Forest"],
    e_lopo_note: (a, b, c) => `На незнакомом типе XGBoost резко падает (ротация: ${a} → ${b}), а правила его удерживают (гибрид ${c}). Поэтому итоговый балл не опирается только на XGBoost. Скрытые картели без обучения не находит ни один метод — это открытое ограничение.`,
    e_w: "3. Как выбрана смесь баллов: поиск на отдельном проверочном наборе, оценка на тестовых",
    e_w_head: ["Смесь", "Правила", "XGBoost", "IF", "Известные типы", "Незнакомые типы", "Итого"],
    e_w_lab: { previous: "Прежняя экспертная смесь", best_known: "Лучшая только на известных типах", best_robust: "Самая устойчивая", best_robust_rules: "Самая устойчивая, правила ≥ 0,4", chosen: "Выбранная (используется)" },
    e_w_note: "Правила сохраняют не менее 40%: инспектор должен обосновать каждый сигнал проверяемыми причинами. Isolation Forest оставлено 10% намеренно — он ничему не учится на наших искусственных примерах, поэтому эта проверка не может полностью измерить его пользу.",
    b_caveat: "<b>Примечание:</b> реальные пары не доказано «чистые», часть из них может быть настоящими картелями, поэтому эти показатели — осторожная (заниженная) оценка.",
    how: [
      "<b>Данные:</b> более 165 тыс. завершённых сделок из открытых данных etender.uzex.uz (2021–2026).",
      "<b>Правила (красные флаги):</b> доминирование одной фирмы, поочерёдные победы, почти нет снижения цены, только 2 участника, скидка меньше, чем в сопоставимых сделках, зависимость от одного заказчика.",
      "<b>Isolation Forest:</b> находит необычные связи без размеченных данных.",
      "<b>XGBoost:</b> обучен на синтетических картелях, добавленных в реальные данные (PU-learning), проверен на другой выборке.",
      "<b>SHAP:</b> показывает главные факторы каждого балла, чтобы инспектор видел, почему случай отмечен.",
      "<b>Результат:</b> гибридный балл (смесь правил, XGBoost и Isolation Forest); обновляется ежедневно, список в CSV."]
  },
  en: {
    subtitle: "Screening public procurement for bid-rigging signals",
    f_updated: "Data updated", f_latest: "latest deal", f_next: "next automatic update",
    f_running: "updating…", f_failed: "The last update failed — showing the previous results",
    f_new: "New results are ready — reload the page", f_newdeals: "new deals",
    demo_off: "Hide names", demo_on: "Names hidden",
    fb_title: "Inspector's decision", fb_confirmed: "Taken for inspection", fb_dismissed: "Unfounded", fb_in_review: "Under review",
    fb_note: "Note (optional)", fb_save: "Save", fb_saved: "Saved", fb_none: "No decision yet", case_card: "Case card (PDF)",
    fs_title: "Inspectors' decisions", fs_empty: "Once inspectors record decisions on cases, the system's real precision appears here. Those decisions become real examples for retraining the model.",
    fs_text: (n, c, d, r, p) => `${n} pairs reviewed: ${c} taken for inspection, ${d} unfounded, ${r} under review. Real precision (among decided): <b>${p}</b>.`,
    reg_title: "Risky pairs by region", reg_cov: p => `The buyer's region comes from lot details; it is known for ${p} of risky pairs.`,
    m_region: "Region", reg_pairs: "pairs",
    tab_entities: "Firms", ent_firms: "Suppliers", ent_buyers: "Buyers", ent_ph: "Name or TIN...",
    ent_sort_risky: "Number of risky pairs", ent_sort_max: "Highest score", ent_sort_value: "Value of risky deals", ent_sort_share: "Risky share",
    ent_intro_firms: "Firms flagged with one or more buyers. A firm's score is the score of its riskiest pair; how many buyers flag it is shown next to it.",
    ent_intro_buyers: "Buyers whose purchases go largely to risky pairs. The key number is the share of procurement value in risky pairs.",
    col_name: "Name", col_max: "Highest score", col_risky: "Risky pairs", col_buyers: "Buyers", col_suppliers: "Suppliers",
    col_rings: "In rings", col_rvalue: "Risky value, mln so‘m", col_rshare: "Risky share", col_deals: "Deals", col_ring: "Rotation",
    ent_pairs: "Pairs (by score)", ent_rings: "Rotation groups", found: "found", yes: "yes", legal_title: "Provisions worth checking", law_link: "Text of the law (lex.uz)",
    tab_overview: "Overview", tab_pairs: "Risky pairs", tab_rotation: "Rotation groups", tab_model: "Model quality",
    export: "Report (CSV)", monthly_title: "Monthly deals and flagged deals", leg_deals: "Deals", leg_flagged: "Deals of risky pairs",
    levels_title: "Pairs by risk level", market_title: "Market signals", top_title: "Top 10 riskiest pairs",
    search_ph: "Customer, supplier or tax ID...", all_levels: "All levels", lvl_vh: "Very high", lvl_h: "High", lvl_m: "Medium", lvl_l: "Low",
    all_types: "All customers", budget: "Budget", corporate: "Corporate",
    per_all: "All time", per_m3: "Last 3 months", per_m12: "Last 12 months", per_custom: "Custom period…",
    date_ph: "dd.mm.yyyy", bad_date: "Invalid date: use dd.mm.yyyy",
    per_from: "Period start (active after this date)", per_to: "Period end (active until this date)",
    rot_search_ph: "Customer, firm name or tax ID...", rot_any_size: "Any group size",
    rot_2: "2 firms", rot_3: "3 firms", rot_4: "4 firms", rot_min_any: "Any number of deals",
    sort_score: "Sort: risk score", sort_deals: "Sort: number of deals", sort_share: "Sort: group share",
    sort_alt: "Sort: alternation", sort_recent: "Sort: latest activity", active: "active",
    rot_intro: "Customers where 2–4 firms take turns winning the tenders — a sign of market sharing.",
    how_title: "How it works",
    disclaimer: "Screening signals, not proof of a violation. Final conclusions are made by Competition Committee inspectors after review. Data: etender.uzex.uz (open data).",
    k_deals: "Deals analysed", k_high: "Risky pairs (≥50)", k_highval: "Value of risky deals", k_over: "Possible overpayment",
    k_rot: "Rotation groups", k_period: "Period", m_two: "Tenders with only 2 bidders", m_low: "Closed <1% below start price",
    h_score: "Score", h_customer: "Customer", h_supplier: "Supplier", h_deals: "Deals", h_value: "Value, mln so‘m",
    h_share: "Share", h_low: "<1% discount", found: "found",
    reasons: "Why it is risky", ml_reasons: "Model factors (SHAP)", scores: "Score breakdown", rules: "Rules",
    network: "Relationship network", net_hint: "Customer in the centre, winning suppliers around it, outer ring = other customers they win at. Line colour = risk.",
    winners: "Customer's winners", timeline: "Winner sequence (each square = 1 deal)",
    deals_tbl: "Deals", d_date: "Date", d_start: "Start price", d_final: "Final price", d_disc: "Discount", d_bid: "Bidders", d_lot: "Lot",
    m_deals: "Deals", m_value: "Total value", m_overpay: "Possible overpayment", m_share: "Share of customer",
    m_dep: "Supplier dependence", m_period: "Period", group_share: "group share", alternation: "alternation", firms: "firms",
    inspect: "For inspection", hybrid: "Hybrid score", tin: "TIN", bn: "bn so‘m", mln: "mln so‘m", ai_title: "Case note for the inspector", ai_template: "template (offline)",
    b_title: "Model quality: test on hidden synthetic cartels",
    b_intro: (n, r) => `We inserted <b>${n}</b> synthetic cartels (4 patterns: dominance, rotation, cover bidding, subtle) into the real procurement data, mixed in with <b>${r}</b> real customer–supplier pairs. XGBoost was trained on a different random planting, so these cases are unseen.`,
    b_cols: "“Caught in top 2%” = share of the hidden cartels that appear in the first 2% of the full ranked list (about 260 places for 350 cartels, so at most 75%). Pattern columns = share of each cartel type scored above the top-2% line of real pairs.",
    b_head: ["Method", "ROC-AUC", "PR-AUC", "Precision in top N", "Caught in top 2%", "Dominance", "Rotation", "Cover bid", "Subtle"],
    b_methods: { rules: "Rules", iforest: "Isolation Forest", xgb: "XGBoost", hybrid: "Hybrid score" },
    b_formula: w => `Hybrid score = ${w.rules} × rules + ${w.xgb} × XGBoost + ${w.iforest} × Isolation Forest (weights chosen with the tests below).`,
    e_title: "Honest tests", e_intro: "Three questions: was it a lucky draw? Can the model find a kind of cartel it never saw? How was the mix of scores chosen?",
    e_stab: n => `1. Stability over ${n} independent test plantings (mean ± spread)`,
    e_stab_head: ["Method", "ROC-AUC", "Above the top-2% line", "Dominance", "Rotation", "Cover bid", "Subtle"],
    e_lopo: "2. A cartel type the model never saw: XGBoost retrained without it, tested on it only",
    e_lopo_head: ["Type left out", "XGBoost (with it)", "XGBoost (without)", "Hybrid (without)", "Rules", "Isolation Forest"],
    e_lopo_note: (a, b, c) => `On a type it never saw, XGBoost drops sharply (rotation: ${a} → ${b}), while the rules hold it up (hybrid ${c}). That is why the final score does not rely on XGBoost alone. No method finds subtle cartels without training on them; that is an open limitation.`,
    e_w: "3. How the mix was chosen: searched on a separate validation planting, judged on the test plantings",
    e_w_head: ["Mix", "Rules", "XGBoost", "IF", "Known types", "Unseen types", "Overall"],
    e_w_lab: { previous: "Previous expert mix", best_known: "Best on known types only", best_robust: "Most robust", best_robust_rules: "Most robust, rules ≥ 0.4", chosen: "Chosen (in use)" },
    e_w_note: "Rules keep at least 40%: an inspector must be able to defend every flag with reasons they can check. Isolation Forest keeps 10% on purpose: it learns nothing from our planted examples, so this test cannot fully measure what it adds.",
    b_caveat: "<b>Caveat:</b> real pairs are not proven clean and some may be genuine cartels, so these figures are a conservative estimate.",
    how: [
      "<b>Data:</b> 165k+ completed deals from etender.uzex.uz open data (2021–2026).",
      "<b>Rules (red flags):</b> one-firm dominance, turn-taking, almost no price drop, only 2 bidders, smaller discount than comparable deals, dependence on one customer.",
      "<b>Isolation Forest:</b> finds unusual relationships without labels.",
      "<b>XGBoost:</b> trained on synthetic cartels planted into the real data (PU-learning), tested on a different planting.",
      "<b>SHAP:</b> shows the main factors behind each score, so inspectors see why it was flagged.",
      "<b>Output:</b> hybrid score (a mix of rules, XGBoost and Isolation Forest); refreshed daily, list as CSV."]
  }
};
const FEAT_UZ = {
  share_cust: "Yetkazib beruvchining buyurtmachidagi ulushi", share_sup: "Yutuqlarining shu buyurtmachidagi ulushi",
  low_comp_rate: "<1% chegirmali savdolar ulushi", two_bid_rate: "2 ishtirokchili savdolar ulushi",
  median_disc: "O‘rtacha (mediana) chegirma, %", median_gap: "O‘xshash savdolarga nisbatan chegirma kamligi, f.p.",
  disc_std: "Chegirmalar tarqoqligi (past = bir xil narxlar)", mean_bidders: "O‘rtacha ishtirokchilar soni",
  rotation_score: "Navbatma-navbat yutish ko‘rsatkichi"};
const FEAT_RU = {
  share_cust: "Доля поставщика у заказчика", share_sup: "Доля побед у этого заказчика",
  low_comp_rate: "Доля торгов со скидкой <1%", two_bid_rate: "Доля торгов с 2 участниками",
  median_disc: "Медианная скидка, %", median_gap: "Скидка меньше сопоставимых сделок, п.п.",
  disc_std: "Разброс скидок (низкий = одинаковые цены)", mean_bidders: "Среднее число участников",
  rotation_score: "Показатель поочерёдных побед"};
let LANG = localStorage.getItem("tg_lang") || "uz";
if (!["uz", "ru", "en"].includes(LANG)) LANG = "uz";
const t = k => (T[LANG][k] ?? k);
const $ = s => document.querySelector(s);
let DEMO = localStorage.getItem("tg_demo") === "1";
const tin = inn => DEMO ? "" : `${t("tin")} ${inn}`;
const tinSep = inn => DEMO ? "" : ` · ${t("tin")} ${inn}`;
const api = p => fetch(p, { headers: { "x-api-key": localStorage.getItem("tg_key") || "", "x-tg-demo": DEMO ? "1" : "0" } }).then(r => {
  if (r.status === 401) { const k = prompt("TenderGuard access key:"); if (k) { localStorage.setItem("tg_key", k); location.reload(); } }
  if (!r.ok) throw new Error(r.status); return r.json(); });
const fmt = (n, d = 0) => n == null ? "—" : Number(n).toLocaleString("ru-RU", { maximumFractionDigits: d, minimumFractionDigits: d });
const pct = n => n == null ? "—" : Math.round(n * 100) + "%";
const bn = n => fmt(n / 1e9, 1) + " " + t("bn");
const mln = n => fmt(n / 1e6, 0);
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const lvlClass = s => s >= 65 ? "b-vh" : s >= 50 ? "b-h" : s >= 35 ? "b-m" : "b-l";
const riskColor = s => s == null ? "#b8c2d1" : s >= 65 ? "#c0262d" : s >= 50 ? "#e8730c" : s >= 35 ? "#d9a400" : "#2e8b57";
const badge = s => `<span class="badge ${lvlClass(s)}">${fmt(s, 0)}</span>`;

function applyI18n() {
  document.querySelectorAll("[data-i18n]").forEach(el => el.textContent = t(el.dataset.i18n));
  document.querySelectorAll("[data-i18n-ph]").forEach(el => el.placeholder = t(el.dataset.i18nPh));
  document.querySelectorAll("[data-i18n-title]").forEach(el => el.title = t(el.dataset.i18nTitle));
  document.querySelectorAll(".lang button").forEach(b => b.classList.toggle("on", b.dataset.lang === LANG));
  document.documentElement.lang = LANG;
  $("#export").href = `/api/report.csv?lang=${LANG}${DEMO ? "&demo=1" : ""}`;
  $("#demo").textContent = t(DEMO ? "demo_on" : "demo_off");
  $("#demo").classList.toggle("on", DEMO);
  document.body.classList.toggle("demo", DEMO);
}

// ---------------------------------------------------------------- overview
let SUMMARY = null;
async function loadOverview() {
  SUMMARY = SUMMARY || await api("/api/summary");
  const s = SUMMARY;
  $("#kpis").innerHTML = [
    [t("k_deals"), fmt(s.deals), ""],
    [t("k_high"), fmt(s.high_pairs), "alert"],
    [t("k_highval"), bn(s.high_value_uzs), "warn"],
    [t("k_over"), bn(s.possible_overpay_uzs), "alert"],
    [t("k_rot"), fmt(s.rotation_groups), "warn"],
    [t("k_period"), `${s.period[0].slice(0, 7)} — ${s.period[1].slice(0, 7)}`, ""],
  ].map(([l, v, c]) => `<div class="kpi ${c}"><div class="l">${l}</div><div class="v">${v}</div></div>`).join("");

  const order = [["juda yuqori", "lvl_vh", "#c0262d"], ["yuqori", "lvl_h", "#e8730c"], ["o‘rta", "lvl_m", "#d9a400"], ["past", "lvl_l", "#2e8b57"]];
  const max = Math.max(...order.map(o => s.levels[o[0]] || 0));
  $("#levels").innerHTML = order.map(([k, lab, col]) => {
    const v = s.levels[k] || 0;
    return `<div class="hbar"><div class="lbl">${t(lab)}</div><div class="track"><div class="fill" style="width:${Math.max(1, Math.sqrt(v / max) * 100)}%;background:${col}"></div></div><div class="num">${fmt(v)}</div></div>`;
  }).join("");
  $("#market").innerHTML = [[t("m_two"), s.two_bidder_share], [t("m_low"), s.low_discount_share]].map(([l, v]) =>
    `<div class="hbar"><div class="lbl" style="width:190px">${l}</div><div class="track"><div class="fill" style="width:${v * 100}%;background:#1f6feb"></div></div><div class="num">${pct(v)}</div></div>`).join("");
  drawMonthly(s.monthly);
  $("#regcard").innerHTML = regionCard(s.regions);

  const top = await api("/api/pairs?limit=10");
  $("#toplist").innerHTML = pairTable(top.items);
  bindRows("#toplist");
}

function drawMonthly(rows) {
  const W = 760, H = 220, P = 30, bw = (W - P * 2) / rows.length;
  const maxD = Math.max(...rows.map(r => r.deals)), maxF = Math.max(1, ...rows.map(r => r.flagged));
  let svg = `<svg viewBox="0 0 ${W} ${H}" width="100%">`;
  rows.forEach((r, i) => {
    const h = (r.deals / maxD) * (H - P * 2), x = P + i * bw;
    svg += `<rect x="${x + 1}" y="${H - P - h}" width="${bw - 2}" height="${h}" fill="#c9d6ea"><title>${r.m}: ${fmt(r.deals)}</title></rect>`;
    if (i % 6 === 0) svg += `<text x="${x}" y="${H - 10}" font-size="10" fill="#6b778c">${r.m}</text>`;
  });
  const pts = rows.map((r, i) => `${P + i * bw + bw / 2},${H - P - (r.flagged / maxF) * (H - P * 2) * 0.9}`).join(" ");
  svg += `<polyline points="${pts}" fill="none" stroke="#c0262d" stroke-width="2"/>`;
  svg += `</svg>`;
  $("#monthly").innerHTML = svg;
}

// ---------------------------------------------------------------- period filter (shared)
// Dates are typed as dd.mm.yyyy (shown as kk.oo.yyyy in Uzbek) and sent to the API as yyyy-mm-dd.
// Presets are relative to the newest deal in the data, not today's date.
const toShown = iso => iso ? `${iso.slice(8, 10)}.${iso.slice(5, 7)}.${iso.slice(0, 4)}` : "";
function toIso(shown) {
  const m = /^(\d{2})\.(\d{2})\.(\d{4})$/.exec((shown || "").trim());
  if (!m) return null;
  const iso = `${m[3]}-${m[2]}-${m[1]}`, d = new Date(iso + "T00:00:00Z");
  return !isNaN(d) && d.toISOString().slice(0, 10) === iso ? iso : null;
}
async function applyPreset(p) {
  const v = $(`#${p}preset`).value;
  if (v === "custom") return;
  let from = "", to = "";
  if (/^\d{4}$/.test(v)) { from = `${v}-01-01`; to = `${v}-12-31`; }
  else if (v === "m3" || v === "m12") {
    SUMMARY = SUMMARY || await api("/api/summary");
    const end = new Date(SUMMARY.period[1]), start = new Date(end);
    start.setMonth(start.getMonth() - (v === "m3" ? 3 : 12));
    from = start.toISOString().slice(0, 10); to = SUMMARY.period[1].slice(0, 10);
  }
  for (const [id, iso] of [["from", from], ["to", to]]) { const el = $(`#${p}${id}`); el.value = toShown(iso); el.classList.remove("bad"); }
}
const periodQuery = p => `&date_from=${toIso($(`#${p}from`).value) || ""}&date_to=${toIso($(`#${p}to`).value) || ""}`;
function wirePeriod(p, reload) {
  $(`#${p}preset`).onchange = async () => { await applyPreset(p); reload(); };
  for (const id of ["from", "to"]) {
    const el = $(`#${p}${id}`);
    el.oninput = () => {
      // keep digits only and add the dots: 01012024 -> 01.01.2024
      const dg = el.value.replace(/\D/g, "").slice(0, 8);
      el.value = [dg.slice(0, 2), dg.slice(2, 4), dg.slice(4)].filter(Boolean).join(".");
      el.classList.remove("bad"); el.title = t(id === "from" ? "per_from" : "per_to");
      if (el.value === "" || toIso(el.value)) { $(`#${p}preset`).value = el.value || $(`#${p}${id === "from" ? "to" : "from"}`).value ? "custom" : "all"; reload(); }
    };
    el.onblur = () => { if (el.value && !toIso(el.value)) { el.classList.add("bad"); el.title = t("bad_date"); } };
    el.onkeydown = e => { if (e.key === "Enter") el.onblur(); };
  }
}

// ---------------------------------------------------------------- pairs table
let page = 0; const PAGE = 25;
function pairTable(items) {
  return `<table class="tbl"><tr><th>${t("h_score")}</th><th>${t("h_customer")}</th><th>${t("h_supplier")}</th>
    <th class="num">${t("h_deals")}</th><th class="num">${t("h_value")}</th><th class="num">${t("h_share")}</th><th class="num">${t("h_low")}</th></tr>` +
    items.map(r => `<tr class="click" data-c="${r.customer_inn}" data-s="${r.provider_inn}">
      <td>${badge(r.hybrid_score)}${r.verdict ? `<div class="vchip ${r.verdict}">${t("fb_" + r.verdict)}</div>` : ""}</td>
      <td>${esc(r.customer_name)}<div class="small">${tin(r.customer_inn)}</div></td>
      <td>${esc(r.supplier_name)}<div class="small">${tin(r.provider_inn)}</div></td>
      <td class="num">${r.n_deals}</td><td class="num">${mln(r.value_uzs)}</td>
      <td class="num">${pct(r.share_cust)}</td><td class="num">${pct(r.low_comp_rate)}</td></tr>`).join("") + `</table>`;
}
function bindRows(sel) {
  document.querySelectorAll(`${sel} tr.click`).forEach(tr => tr.onclick = () => openPair(tr.dataset.c, tr.dataset.s));
}
async function loadPairs() {
  const q = encodeURIComponent($("#q").value.trim());
  const r = await api(`/api/pairs?q=${q}&level=${encodeURIComponent($("#level").value)}&ctype=${encodeURIComponent($("#ctype").value)}${periodQuery("p")}&limit=${PAGE}&offset=${page * PAGE}`);
  $("#pairtbl").outerHTML = `<div id="pairtbl">${pairTable(r.items)}</div>`;
  bindRows("#pairtbl");
  $("#count").textContent = `${fmt(r.total)} ${t("found")}`;
  $("#pageinfo").textContent = `${page + 1} / ${Math.max(1, Math.ceil(r.total / PAGE))}`;
  $("#prev").disabled = page === 0; $("#next").disabled = (page + 1) * PAGE >= r.total;
}

// ---------------------------------------------------------------- pair detail drawer
async function openPair(c, s) {
  const d = await api(`/api/pair/${c}/${s}`);
  const reasons = d[`reasons_${LANG}`] || d.reasons_uz;
  const scoreBars = [[t("hybrid"), d.hybrid_score], [t("rules"), d.rules], ["XGBoost", d.xgb], ["Isolation Forest", d.iforest]]
    .map(([l, v]) => `<div class="hbar"><div class="lbl">${l}</div><div class="track"><div class="fill" style="width:${v}%;background:${riskColor(v)}"></div></div><div class="num">${fmt(v, 0)}</div></div>`).join("");
  const maxImp = Math.max(0.01, ...(d.shap_top || []).map(x => x.impact));
  const shapBars = (d.shap_top || []).map(x => `<div class="hbar"><div class="lbl" style="width:260px">${esc(LANG === "uz" ? (FEAT_UZ[x.feature] || x.label) : LANG === "ru" ? (FEAT_RU[x.feature] || x.label) : x.label)} <span class="small">(${x.value})</span></div><div class="track"><div class="fill" style="width:${x.impact / maxImp * 100}%;background:#1f6feb"></div></div><div class="num">+${x.impact}</div></div>`).join("");
  const maxW = Math.max(...d.customer_winners.map(w => w.wins));
  const winners = d.customer_winners.map(w => `<div class="hbar"><div class="lbl" style="width:260px;${w.provider_inn === s ? "font-weight:700" : ""}">${esc(w.provider_name)}</div><div class="track"><div class="fill" style="width:${w.wins / maxW * 100}%;background:${w.provider_inn === s ? "#c0262d" : "#9fb3cf"}"></div></div><div class="num">${w.wins}</div></div>`).join("");
  const palette = ["#c0262d", "#1f6feb", "#e8730c", "#2e8b57", "#7b2cbf", "#d9a400", "#0096c7", "#6b778c"];
  const ids = [...new Set(d.customer_timeline.map(x => x.provider_inn))];
  const timeline = d.customer_timeline.map(x => `<span title="${x.deal_date} · ${fmt(x.disc, 2)}%" style="background:${palette[Math.min(ids.indexOf(x.provider_inn), 7)]}"></span>`).join("");
  const rows = d.deals.slice(0, 60).map(x => `<tr><td>${x.deal_date}</td><td class="num">${fmt(x.start_cost / 1e6, 2)}</td><td class="num">${fmt(x.deal_cost / 1e6, 2)}</td>
      <td class="num">${fmt(x.disc, 2)}%</td><td class="num">${x.participants ?? "—"}</td>
      <td><a class="ext" target="_blank" href="https://etender.uzex.uz/lot/${x.trade_id}" title="${esc([x.type_name, x.product_name].filter(Boolean).join(" · "))}">${x.display_no}</a>${x.product_code ? `<div class="small">${esc(x.product_code)}</div>` : ""}</td></tr>`).join("");
  const rot = d.rotation_group.length ? `<div class="card"><h3>${t("tab_rotation")}</h3>${d.rotation_group.map(g =>
      `${g.group_size} ${t("firms")} · ${t("group_share")} ${pct(g.group_share)} · ${t("alternation")} ${pct(g.alternation)}<ul class="reasons">${g.member_names.map(n => `<li>${esc(n)}</li>`).join("")}</ul>`).join("")}</div>` : "";

  $("#drawerbody").innerHTML = `
    <div class="dhead"><div><div class="small">${t("h_customer")}${tinSep(d.customer_inn)}</div><h2>${esc(d.customer_name)}</h2>
      <div class="small">${t("h_supplier")}${tinSep(d.provider_inn)}</div><h2>${esc(d.supplier_name)}</h2>
      ${d.region ? `<div class="small">${t("m_region")}: ${regionName(d.region)}${d.district ? ", " + esc(d.district) : ""}</div>` : ""}</div>
      <div style="text-align:right"><div class="bigscore" style="color:${riskColor(d.hybrid_score)}">${fmt(d.hybrid_score, 0)}</div><div class="small">/100</div>
      <button class="close" onclick="closeDrawer()">✕</button></div></div>
    <div class="grid3" style="margin:14px 0">
      <div class="mini"><div class="l">${t("m_deals")}</div><div class="v">${d.n_deals} / ${d.cust_deals}</div></div>
      <div class="mini"><div class="l">${t("m_value")}</div><div class="v">${mln(d.value_uzs)} ${t("mln")}</div></div>
      <div class="mini"><div class="l">${t("m_overpay")}</div><div class="v">${mln(d.possible_overpay_uzs)} ${t("mln")}</div></div>
      <div class="mini"><div class="l">${t("m_share")}</div><div class="v">${pct(d.share_cust)}</div></div>
      <div class="mini"><div class="l">${t("m_dep")}</div><div class="v">${pct(d.share_sup)}</div></div>
      <div class="mini"><div class="l">${t("m_period")}</div><div class="v" style="font-size:14px">${d.first_deal} — ${d.last_deal}</div></div>
    </div>
    <div class="card ai"><h3>${t("ai_title")} <span class="small" id="aisrc"></span></h3><p id="aitext" class="aitext">…</p></div>
    <div class="card"><h3>${t("reasons")}</h3><ul class="reasons">${reasons.map(x => `<li>${esc(x)}</li>`).join("") || "<li>—</li>"}</ul></div>
    ${(d.legal && d.legal[LANG] && d.legal[LANG].length) ? `<div class="card legal"><h3>${t("legal_title")}</h3>
      <ul class="reasons">${d.legal[LANG].map(x => `<li>${esc(x)}</li>`).join("")}</ul>
      <div class="small">${esc(d.legal_note[LANG])} <a href="${d.law_url}" target="_blank" rel="noopener">${t("law_link")}</a></div></div>` : ""}
    <div class="card fb"><h3>${t("fb_title")}</h3>
      <div class="fbrow">${["confirmed", "in_review", "dismissed"].map(v => `<button class="fbb ${v}${d.feedback && d.feedback.verdict === v ? " on" : ""}" data-v="${v}">${t("fb_" + v)}</button>`).join("")}
        <a class="btn ghost2" target="_blank" rel="noopener" href="${caseUrl(c, s)}">${t("case_card")}</a></div>
      <textarea id="fbnote" maxlength="500" placeholder="${t("fb_note")}">${esc(d.feedback ? d.feedback.note : "")}</textarea>
      <div class="small" id="fbstatus">${d.feedback ? `${t("fb_" + d.feedback.verdict)} · ${d.feedback.at}` : t("fb_none")}</div></div>
    <div class="grid2" style="grid-template-columns:1fr 1fr">
      <div class="card"><h3>${t("scores")}</h3>${scoreBars}</div>
      <div class="card"><h3>${t("ml_reasons")}</h3>${shapBars || "—"}</div>
    </div>
    ${rot}
    <div class="card net"><h3>${t("network")}</h3><div class="small">${t("net_hint")}</div><div id="netbox">…</div></div>
    <div class="card"><h3>${t("winners")}</h3>${winners}<h3 class="mt">${t("timeline")}</h3><div class="timeline">${timeline}</div></div>
    <div class="card nopad"><table class="tbl"><tr><th>${t("d_date")}</th><th class="num">${t("d_start")}, ${t("mln")}</th><th class="num">${t("d_final")}, ${t("mln")}</th><th class="num">${t("d_disc")}</th><th class="num">${t("d_bid")}</th><th>${t("d_lot")}</th></tr>${rows}</table></div>`;
  $("#drawer").classList.add("open"); $("#shade").classList.add("open"); $("#drawer").scrollTop = 0;
  document.querySelectorAll(".fbb").forEach(b => b.onclick = () => saveFeedback(c, s, b.dataset.v));
  api(`/api/pair/${c}/${s}/summary?lang=${LANG}`).then(x => {
    $("#aitext").textContent = x.text; $("#aisrc").textContent = x.source === "llm" ? "· LLM" : "· " + t("ai_template");
  }).catch(() => $("#aitext").textContent = "—");
  drawNetwork(await api(`/api/network/${c}`), "#netbox", s);
}
function closeDrawer() { $("#drawer").classList.remove("open"); $("#shade").classList.remove("open"); }

// ---------------------------------------------------------------- network (radial layout)
function drawNetwork(g, sel, highlight) {
  const W = 860, H = 440, cx = W / 2, cy = H / 2;
  const center = g.nodes.find(n => n.center);
  const sups = g.nodes.filter(n => n.type === "supplier");
  const others = g.nodes.filter(n => n.type === "customer" && !n.center);
  const pos = { [center.id]: [cx, cy] };
  sups.forEach((n, i) => { const a = (2 * Math.PI * i) / sups.length - Math.PI / 2; pos[n.id] = [cx + 150 * Math.cos(a), cy + 130 * Math.sin(a)]; });
  // place each outer customer next to the first supplier that links to it
  const placed = {};
  g.edges.filter(e => e.source.startsWith("s:") && !pos[e.target]).forEach(e => {
    const [sx, sy] = pos[e.source]; const k = (placed[e.source] = (placed[e.source] || 0) + 1);
    const base = Math.atan2(sy - cy, sx - cx), a = base + (k - 2.5) * 0.17;
    pos[e.target] = [cx + 300 * Math.cos(a), cy + 200 * Math.sin(a)];
  });
  const maxW = Math.max(...g.edges.map(e => e.weight));
  let svg = `<svg viewBox="-110 -10 ${W + 220} ${H + 20}">`;
  g.edges.forEach(e => {
    const a = pos[e.source], b = pos[e.target]; if (!a || !b) return;
    svg += `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="${riskColor(e.risk)}" stroke-opacity="${e.source === center.id ? .85 : .45}" stroke-width="${1 + 6 * e.weight / maxW}"><title>${e.weight}</title></line>`;
  });
  g.nodes.forEach(n => {
    const p = pos[n.id]; if (!p) return;
    const r = n.center ? 16 : n.type === "supplier" ? 6 + Math.min(10, Math.sqrt(n.size)) : 5;
    const fill = n.center ? "#0b2545" : n.type === "supplier" ? riskColor(n.risk) : "#b8c2d1";
    const stroke = n.id === "s:" + highlight ? "#000" : "#fff";
    const lab = esc(n.label).slice(0, 26);
    svg += `<circle cx="${p[0]}" cy="${p[1]}" r="${r}" fill="${fill}" stroke="${stroke}" stroke-width="2"><title>${esc(n.label)}</title></circle>`;
    const dx = p[0] - cx, dy = p[1] - cy, dist = Math.hypot(dx, dy) || 1;
    const lx = n.center ? p[0] : p[0] + dx / dist * (r + 8), ly = n.center ? p[1] + r + 14 : p[1] + dy / dist * (r + 10) + 3;
    const anchor = n.center || Math.abs(dx) < 20 ? "middle" : dx > 0 ? "start" : "end";
    svg += `<text x="${lx}" y="${ly}" text-anchor="${anchor}" ${n.center || n.id === "s:" + highlight ? 'font-weight="700"' : ""}>${lab}</text>`;
  });
  $(sel).innerHTML = svg + `</svg>`;
}

// ---------------------------------------------------------------- rotation groups
let rpage = 0; const RPAGE = 30;
async function loadRotation() {
  const q = encodeURIComponent($("#rq").value.trim());
  const r = await api(`/api/rotation?q=${q}&size=${$("#rsize").value}&ctype=${encodeURIComponent($("#rctype").value)}&min_deals=${$("#rmin").value}${periodQuery("r")}&sort=${$("#rsort").value}&limit=${RPAGE}&offset=${rpage * RPAGE}`);
  $("#rotlist").innerHTML = r.items.map(g => `<div class="rot" data-c="${g.customer_inn}">
    <b>${esc(g.customer_name)}</b>
    <div class="small">${DEMO ? "" : t("tin") + " " + g.customer_inn + " · "}${t("active")} ${(g.first_deal || "").slice(0, 7)} — ${(g.last_deal || "").slice(0, 7)}</div>
    <div class="stats"><span><b>${g.deals}</b> ${t("h_deals").toLowerCase()}</span><span><b>${g.group_size}</b> ${t("firms")}</span>
      <span>${t("group_share")} <b>${pct(g.group_share)}</b></span><span>${t("alternation")} <b>${pct(g.alternation)}</b></span></div>
    <ol class="members">${g.member_names.map(n => `<li>${esc(n)}</li>`).join("")}</ol></div>`).join("") || `<p class="muted">—</p>`;
  $("#rcount").textContent = `${fmt(r.total)} ${t("found")}`;
  $("#rpageinfo").textContent = `${rpage + 1} / ${Math.max(1, Math.ceil(r.total / RPAGE))}`;
  $("#rprev").disabled = rpage === 0; $("#rnext").disabled = (rpage + 1) * RPAGE >= r.total;
  document.querySelectorAll(".rot").forEach(el => el.onclick = async () => {
    const p = await api(`/api/pairs?q=${el.dataset.c}&limit=1`);
    if (p.items.length) openPair(p.items[0].customer_inn, p.items[0].provider_inn);
  });
}

// ---------------------------------------------------------------- model tab
function mdToHtml(md) {
  const lines = md.split("\n"); let html = "", inTable = false;
  for (const l of lines) {
    if (l.startsWith("|")) {
      if (/^\|[-| ]+\|$/.test(l)) continue;
      const cells = l.split("|").slice(1, -1).map(c => c.trim().replace(/\*\*(.+?)\*\*/g, "<b>$1</b>"));
      if (!inTable) { html += "<table><tr>" + cells.map(c => `<th>${c}</th>`).join("") + "</tr>"; inTable = true; }
      else html += "<tr>" + cells.map(c => `<td>${c}</td>`).join("") + "</tr>";
      continue;
    }
    if (inTable) { html += "</table>"; inTable = false; }
    if (l.startsWith("# ")) html += `<h3>${l.slice(2)}</h3>`;
    else if (l.trim()) html += `<p>${l.replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/_(.+?)_/g, "<i>$1</i>").replace(/\*(.+?)\*/g, "<i>$1</i>")}</p>`;
  }
  return html + (inTable ? "</table>" : "");
}
async function loadModel() {
  SUMMARY = SUMMARY || await api("/api/summary");
  const b = SUMMARY.benchmark || {}, L = T[LANG];
  $("#bench").innerHTML = !b.rows || !b.rows.length ? "—" : `<div class="md"><h3>${L.b_title}</h3>
    <p>${L.b_intro(fmt(b.planted), fmt(b.real))}</p><p class="small">${L.b_cols}</p>
    <table><tr>${L.b_head.map(h => `<th>${h}</th>`).join("")}</tr>${b.rows.map(r => `<tr${r.method === "hybrid" ? ' style="font-weight:700"' : ""}>
      <td>${L.b_methods[r.method] || r.method}</td><td>${r.roc_auc}</td><td>${r.pr_auc}</td><td>${r.prec_top_n}</td><td>${r.top2}</td>
      <td>${r.dominance}</td><td>${r.rotation}</td><td>${r.cover_bid}</td><td>${r.subtle}</td></tr>`).join("")}</table>
    <p>${L.b_formula((SUMMARY.model || {}).hybrid_w || { rules: 0.4, xgb: 0.5, iforest: 0.1 })}</p><p>${L.b_caveat}</p></div>`;
  $("#evalcard").innerHTML = evalHtml(SUMMARY.evaluation, L);
  loadFeedbackStats().catch(() => {});
  $("#how").innerHTML = T[LANG].how.map(x => `<li>${x}</li>`).join("");
}

// ---------------------------------------------------------------- inspector feedback + case card
function caseUrl(c, s) {
  const key = localStorage.getItem("tg_key");
  return `/case/${c}/${s}?lang=${LANG}${DEMO ? "&demo=1" : ""}${key ? "&key=" + encodeURIComponent(key) : ""}`;
}
async function saveFeedback(c, s, verdict) {
  const r = await fetch("/api/feedback", { method: "POST", headers: { "content-type": "application/json",
    "x-api-key": localStorage.getItem("tg_key") || "" },
    body: JSON.stringify({ customer_inn: c, provider_inn: s, verdict, note: $("#fbnote").value || "" }) });
  if (!r.ok) { $("#fbstatus").textContent = "⚠ " + r.status; return; }
  const x = await r.json();
  document.querySelectorAll(".fbb").forEach(b => b.classList.toggle("on", b.dataset.v === verdict));
  $("#fbstatus").textContent = `${t("fb_saved")}: ${t("fb_" + x.verdict)} · ${x.at}`;
  if (current === "pairs") loadPairs();
}
async function loadFeedbackStats() {
  const f = await api("/api/feedback/stats");
  $("#fbcard").innerHTML = `<h3>${t("fs_title")}</h3><p>${f.reviewed ? t("fs_text")(f.reviewed, f.confirmed, f.dismissed, f.in_review, f.precision == null ? "—" : pct(f.precision)) : t("fs_empty")}</p>`;
}

// ---------------------------------------------------------------- firms and buyers
let EKIND = "firms", epage = 0; const EPAGE = 30;
async function loadEntities() {
  $("#ek_firms").classList.toggle("on", EKIND === "firms"); $("#ek_buyers").classList.toggle("on", EKIND === "buyers");
  $("#esort_share").hidden = EKIND === "firms";
  if (EKIND === "firms" && $("#esort").value === "share") $("#esort").value = "risky";
  $("#ent_intro").textContent = t(EKIND === "firms" ? "ent_intro_firms" : "ent_intro_buyers");
  const r = await api(`/api/entities/${EKIND}?q=${encodeURIComponent($("#eq").value)}&sort=${$("#esort").value}&limit=${EPAGE}&offset=${epage * EPAGE}`);
  $("#ecount").textContent = `${fmt(r.total)} ${t("found")}`;
  const firm = EKIND === "firms";
  $("#enttbl").innerHTML = `<tr><th>${t("col_max")}</th><th>${t("col_name")}</th><th class="num">${t("col_risky")}</th>
    <th class="num">${t(firm ? "col_buyers" : "col_suppliers")}</th><th class="num">${t("col_deals")}</th>
    <th class="num">${t("col_rvalue")}</th><th class="num">${t(firm ? "col_rings" : "col_rshare")}</th></tr>` +
    r.items.map(e => `<tr class="click" data-inn="${e.inn}"><td>${badge(e.max_score)}</td>
      <td>${esc(e.name)}<div class="small">${tin(e.inn)}</div></td><td class="num"><b>${e.risky_pairs}</b> / ${e.scored_pairs}</td>
      <td class="num">${fmt(firm ? e.buyers : e.suppliers)}</td><td class="num">${fmt(e.deals)}</td><td class="num">${mln(e.risky_value)}</td>
      <td class="num">${firm ? (e.rings || "—") : pct(e.risky_share)}</td></tr>`).join("");
  document.querySelectorAll("#enttbl tr.click").forEach(tr => tr.onclick = () => openEntity(EKIND, tr.dataset.inn));
  $("#epageinfo").textContent = `${epage + 1} / ${Math.max(1, Math.ceil(r.total / EPAGE))}`;
}
async function openEntity(kind, inn) {
  const e = await api(`/api/entity/${kind}/${inn}`), firm = kind === "firms";
  const kpi = (l, v) => `<div class="mini"><div class="l">${l}</div><div class="v">${v}</div></div>`;
  const rings = (e.rotation_groups || []).map(g => `<li>${esc(g.customer_name)} — ${g.group_size} ${t("firms")} · ${t("group_share")} ${pct(g.group_share)}: ${g.member_names.map(esc).join(", ")}</li>`).join("");
  $("#drawerbody").innerHTML = `<div class="dhead"><div><div class="small">${t(firm ? "h_supplier" : "h_customer")}${tinSep(e.inn)}</div><h2>${esc(e.name)}</h2></div>
      <div style="text-align:right"><div class="bigscore" style="color:${riskColor(e.max_score)}">${fmt(e.max_score, 0)}</div><div class="small">/100</div>
      <button class="close" onclick="closeDrawer()">✕</button></div></div>
    <div class="grid3" style="margin:14px 0">${kpi(t("col_risky"), `${e.risky_pairs} / ${e.scored_pairs}`)}${kpi(t(firm ? "col_buyers" : "col_suppliers"), fmt(firm ? e.buyers : e.suppliers))}
      ${kpi(t("col_deals"), fmt(e.deals))}${kpi(t("col_rvalue"), mln(e.risky_value))}${kpi(firm ? t("col_rings") : t("col_rshare"), firm ? (e.rings || "—") : pct(e.risky_share))}
      ${kpi(t("m_period"), `${e.first_deal} — ${e.last_deal}`)}</div>
    <div class="card"><h3>${t("ent_pairs")}</h3><div id="entpairs">${pairTable(e.pairs.slice(0, 50))}</div></div>
    ${rings ? `<div class="card"><h3>${t("ent_rings")}</h3><ul class="reasons">${rings}</ul></div>` : ""}`;
  bindRows("#entpairs");
  $("#drawer").classList.add("open"); $("#shade").classList.add("open"); $("#drawer").scrollTop = 0;
}

// ---------------------------------------------------------------- honest tests (engine/evaluate.py)
const dec = x => String(x).replace(".", ",");
function evalHtml(e, L) {
  if (!e || !e.stability) return "";
  const kinds = ["dominance", "rotation", "cover_bid", "subtle"], P = x => pct(x);
  const st = ["rules", "iforest", "xgb", "hybrid"].map(m => { const s = e.stability[m];
    return `<tr${m === "hybrid" ? ' style="font-weight:700"' : ""}><td>${L.b_methods[m]}</td><td>${s.roc_auc.mean.toFixed(3)} ± ${s.roc_auc.sd.toFixed(3)}</td>
      <td>${P(s.top2.mean)} ± ${Math.round(s.top2.sd * 100)}</td>${kinds.map(k => `<td>${P(s[k].mean)}</td>`).join("")}</tr>`; }).join("");
  const lo = kinds.map((k, i) => { const r = e.lopo[k];
    return `<tr><td>${L.e_stab_head[3 + i]}</td><td>${P(r.xgb_with)}</td><td>${P(r.xgb_without)}</td><td><b>${P(r.hybrid_without)}</b></td><td>${P(r.rules)}</td><td>${P(r.iforest)}</td></tr>`; }).join("");
  const order = ["previous", "best_known", "best_robust", "best_robust_rules", "chosen"].filter(k => e.weights[k]);
  const wt = order.map(k => { const x = e.weights[k];
    return `<tr${k === "chosen" ? ' style="font-weight:700"' : ""}><td>${L.e_w_lab[k]}</td><td>${x.w.rules}</td><td>${x.w.xgb}</td><td>${x.w.iforest}</td>
      <td>${P(x.known.test)}</td><td>${P(x.unseen.test)}</td><td>${P(x.robust.test)}</td></tr>`; }).join("");
  const rot = e.lopo.rotation;
  return `<div class="md"><h3>${L.e_title}</h3><p>${L.e_intro}</p>
    <h4>${L.e_stab(e.test_seeds.length)}</h4><table><tr>${L.e_stab_head.map(h => `<th>${h}</th>`).join("")}</tr>${st}</table>
    <h4>${L.e_lopo}</h4><table><tr>${L.e_lopo_head.map(h => `<th>${h}</th>`).join("")}</tr>${lo}</table>
    <p class="small">${L.e_lopo_note(P(rot.xgb_with), P(rot.xgb_without), P(rot.hybrid_without))}</p>
    <h4>${L.e_w}</h4><table><tr>${L.e_w_head.map(h => `<th>${h}</th>`).join("")}</tr>${wt}</table>
    <p class="small">${L.e_w_note}</p></div>`;
}

// ---------------------------------------------------------------- regions (from lot details)
const REGION_NAMES = {
  qoraqalpogiston: ["Qoraqalpog‘iston", "Каракалпакстан", "Karakalpakstan"], andijon: ["Andijon", "Андижан", "Andijan"],
  buxoro: ["Buxoro", "Бухара", "Bukhara"], fargona: ["Farg‘ona", "Фергана", "Fergana"], jizzax: ["Jizzax", "Джизак", "Jizzakh"],
  xorazm: ["Xorazm", "Хорезм", "Khorezm"], namangan: ["Namangan", "Наманган", "Namangan"], navoiy: ["Navoiy", "Навои", "Navoi"],
  qashqadaryo: ["Qashqadaryo", "Кашкадарья", "Kashkadarya"], samarqand: ["Samarqand", "Самарканд", "Samarkand"],
  sirdaryo: ["Sirdaryo", "Сырдарья", "Syrdarya"], surxondaryo: ["Surxondaryo", "Сурхандарья", "Surkhandarya"],
  toshkent_v: ["Toshkent viloyati", "Ташкентская обл.", "Tashkent region"], toshkent_sh: ["Toshkent shahri", "г. Ташкент", "Tashkent city"]};
const regionName = k => k ? (REGION_NAMES[k] || [k, k, k])[{ uz: 0, ru: 1, en: 2 }[LANG]] : "";
function regionCard(r) {
  if (!r || !r.items || !r.items.length) return "";
  const max = Math.max(...r.items.map(x => x.pairs));
  return `<h3>${t("reg_title")}</h3>${r.items.map(x => `<div class="hbar"><div class="lbl" style="width:170px">${regionName(x.region)}</div>
    <div class="track"><div class="fill" style="width:${x.pairs / max * 100}%;background:${riskColor(x.max_score)}"></div></div>
    <div class="num" style="width:150px">${x.pairs} ${t("reg_pairs")} · ${mln(x.value)} ${t("mln")}</div></div>`).join("")}
    <p class="small">${t("reg_cov")(pct(r.coverage))}</p>`;
}

// ---------------------------------------------------------------- data freshness
const dmy = s => s ? `${s.slice(8, 10)}.${s.slice(5, 7)}.${s.slice(0, 4)}${s.length > 10 ? " " + s.slice(11, 16) : ""}` : "—";
let RESULTS_TIME = null, STATUS = null;
async function loadStatus() {
  try { STATUS = await api("/api/status"); } catch (e) { return; }
  const s = STATUS, u = s.last_update || {}, sc = s.schedule || {};
  if (RESULTS_TIME && s.results_time !== RESULTS_TIME) {
    $("#fresh").innerHTML = `<a href="#" onclick="location.reload();return false">${t("f_new")}</a>`;
    $("#fresh").className = "fresh new"; return;
  }
  RESULTS_TIME = RESULTS_TIME || s.results_time;
  if (s.demo_forced && !DEMO) { DEMO = true; $("#demo").disabled = true; applyI18n(); show(current); }
  const parts = [`${t("f_updated")}: <b>${dmy(u.finished || s.results_time)}</b>`
    + (u.new_deals != null ? ` (+${fmt(u.new_deals)} ${t("f_newdeals")})` : ""),
    `${t("f_latest")}: ${dmy(s.latest_deal)}`];
  if (sc.running) parts.push(t("f_running"));
  else if (sc.next_run) parts.push(`${t("f_next")}: ${dmy(sc.next_run)}`);
  $("#fresh").innerHTML = (u.ok === false ? `<span class="bad">${t("f_failed")}</span> · ` : "") + parts.join(" · ");
  $("#fresh").className = "fresh";
}

// ---------------------------------------------------------------- wiring
const loaders = { overview: loadOverview, pairs: loadPairs, rotation: loadRotation, entities: loadEntities, model: loadModel };
let current = "overview";
function show(tab) {
  current = tab;
  document.querySelectorAll(".tabs button").forEach(b => b.classList.toggle("active", b.dataset.tab === tab));
  document.querySelectorAll(".view").forEach(v => v.classList.toggle("active", v.id === tab));
  loaders[tab]().catch(e => console.error(e));
}
document.querySelectorAll(".tabs button").forEach(b => b.onclick = () => show(b.dataset.tab));
$("#demo").onclick = () => { DEMO = !DEMO; localStorage.setItem("tg_demo", DEMO ? "1" : "0"); closeDrawer(); applyI18n(); show(current); };
document.querySelectorAll(".lang button").forEach(b => b.onclick = () => { LANG = b.dataset.lang; localStorage.setItem("tg_lang", LANG); applyI18n(); show(current); loadStatus(); });
let timer; $("#q").oninput = () => { clearTimeout(timer); timer = setTimeout(() => { page = 0; loadPairs(); }, 300); };
$("#level").onchange = $("#ctype").onchange = () => { page = 0; loadPairs(); };
wirePeriod("p", () => { page = 0; loadPairs(); });
let rtimer; $("#rq").oninput = () => { clearTimeout(rtimer); rtimer = setTimeout(() => { rpage = 0; loadRotation(); }, 300); };
$("#rsize").onchange = $("#rctype").onchange = $("#rmin").onchange = $("#rsort").onchange = () => { rpage = 0; loadRotation(); };
wirePeriod("r", () => { rpage = 0; loadRotation(); });
$("#rprev").onclick = () => { if (rpage > 0) { rpage--; loadRotation(); } };
$("#rnext").onclick = () => { rpage++; loadRotation(); };
$("#prev").onclick = () => { if (page > 0) { page--; loadPairs(); } };
$("#ek_firms").onclick = () => { EKIND = "firms"; epage = 0; loadEntities(); };
$("#ek_buyers").onclick = () => { EKIND = "buyers"; epage = 0; loadEntities(); };
let etimer; $("#eq").oninput = () => { clearTimeout(etimer); etimer = setTimeout(() => { epage = 0; loadEntities(); }, 300); };
$("#esort").onchange = () => { epage = 0; loadEntities(); };
$("#eprev").onclick = () => { if (epage > 0) { epage--; loadEntities(); } };
$("#enext").onclick = () => { epage++; loadEntities(); };
$("#next").onclick = () => { page++; loadPairs(); };
$("#shade").onclick = closeDrawer;
document.addEventListener("keydown", e => { if (e.key === "Escape") closeDrawer(); });
applyI18n(); show("overview");
loadStatus(); setInterval(loadStatus, 5 * 60 * 1000);
