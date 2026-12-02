"""
Printable case card: one A4-friendly HTML page per buyer-supplier pair, for the inspector's file.
Open /case/{customer_inn}/{provider_inn}?lang=uz and use the browser's Print -> Save as PDF.
"""
from datetime import datetime
from html import escape

L = {
    "uz": {"title": "Ish kartasi", "sub": "Davlat xaridlarida til biriktirish belgilarini skrining qilish natijasi",
           "customer": "Buyurtmachi", "supplier": "Yetkazib beruvchi", "tin": "STIR", "score": "Xavf bali",
           "deals": "Bitimlar", "value": "Jami qiymat, mln so‘m", "overpay": "Ehtimoliy ortiqcha to‘lov, mln so‘m",
           "share": "Buyurtmachidagi ulushi", "period": "Davr", "note": "Inspektor uchun xulosa",
           "why": "Nega xavfli", "law": "Tekshiriladigan normalar", "scores": "Ballar tarkibi",
           "rules": "Qoidalar", "hybrid": "Gibrid ball", "shap": "Model omillari (SHAP)",
           "list": "Bitimlar ro‘yxati", "date": "Sana", "start": "Boshl. narx, mln", "final": "Yakuniy narx, mln",
           "disc": "Chegirma", "bidders": "Ishtirokchi", "lot": "Lot", "verdict": "Inspektor qarori",
           "none": "hali qaror yo‘q", "made": "Tayyorlangan", "print": "Chop etish / PDF",
           "foot": "Skrining signali, qonunbuzarlik isboti emas. Yakuniy xulosani Raqobat qo‘mitasi inspektorlari "
                   "tekshiruvdan so‘ng chiqaradi. Ma’lumot manbai: etender.uzex.uz (ochiq ma’lumot).",
           "verdicts": {"confirmed": "Tekshiruvga olindi", "dismissed": "Asossiz", "in_review": "Ko‘rib chiqilmoqda"}},
    "ru": {"title": "Карточка дела", "sub": "Результат скрининга признаков сговора в государственных закупках",
           "customer": "Заказчик", "supplier": "Поставщик", "tin": "ИНН", "score": "Балл риска",
           "deals": "Сделки", "value": "Общая стоимость, млн сум", "overpay": "Возможная переплата, млн сум",
           "share": "Доля у заказчика", "period": "Период", "note": "Заключение для инспектора",
           "why": "Почему это рискованно", "law": "Нормы для проверки", "scores": "Состав балла",
           "rules": "Правила", "hybrid": "Гибридный балл", "shap": "Факторы модели (SHAP)",
           "list": "Список сделок", "date": "Дата", "start": "Старт. цена, млн", "final": "Итог. цена, млн",
           "disc": "Скидка", "bidders": "Участники", "lot": "Лот", "verdict": "Решение инспектора",
           "none": "решения пока нет", "made": "Подготовлено", "print": "Печать / PDF",
           "foot": "Сигнал скрининга, а не доказательство нарушения. Окончательный вывод делают инспекторы "
                   "Комитета по конкуренции после проверки. Источник данных: etender.uzex.uz (открытые данные).",
           "verdicts": {"confirmed": "Взято в проверку", "dismissed": "Необоснованно", "in_review": "На рассмотрении"}},
    "en": {"title": "Case card", "sub": "Screening result for bid-rigging signals in public procurement",
           "customer": "Buyer", "supplier": "Supplier", "tin": "TIN", "score": "Risk score",
           "deals": "Deals", "value": "Total value, mln so'm", "overpay": "Possible overpayment, mln so'm",
           "share": "Share of buyer's tenders", "period": "Period", "note": "Case note for the inspector",
           "why": "Why it is risky", "law": "Provisions to check", "scores": "Score breakdown",
           "rules": "Rules", "hybrid": "Hybrid score", "shap": "Model factors (SHAP)",
           "list": "Deals", "date": "Date", "start": "Start price, mln", "final": "Final price, mln",
           "disc": "Discount", "bidders": "Bidders", "lot": "Lot", "verdict": "Inspector's decision",
           "none": "no decision yet", "made": "Prepared", "print": "Print / PDF",
           "foot": "A screening signal, not proof of a violation. Final conclusions are made by Competition "
                   "Committee inspectors after review. Data: etender.uzex.uz (open data).",
           "verdicts": {"confirmed": "Taken for inspection", "dismissed": "Unfounded", "in_review": "Under review"}},
}

FEATURES = {
    "uz": {"share_cust": "Yetkazib beruvchining buyurtmachidagi ulushi", "share_sup": "Yutuqlarining shu buyurtmachidagi ulushi",
           "low_comp_rate": "<1% chegirmali savdolar ulushi", "two_bid_rate": "2 ishtirokchili savdolar ulushi",
           "median_disc": "O‘rtacha (mediana) chegirma, %", "median_gap": "O‘xshash savdolarga nisbatan chegirma kamligi, f.p.",
           "disc_std": "Chegirmalar tarqoqligi (past = bir xil narxlar)", "mean_bidders": "O‘rtacha ishtirokchilar soni",
           "rotation_score": "Navbatma-navbat yutish ko‘rsatkichi"},
    "ru": {"share_cust": "Доля поставщика у заказчика", "share_sup": "Доля побед у этого заказчика",
           "low_comp_rate": "Доля торгов со скидкой <1%", "two_bid_rate": "Доля торгов с 2 участниками",
           "median_disc": "Медианная скидка, %", "median_gap": "Скидка меньше сопоставимых сделок, п.п.",
           "disc_std": "Разброс скидок (низкий = одинаковые цены)", "mean_bidders": "Среднее число участников",
           "rotation_score": "Показатель поочерёдных побед"},
}

CSS = """
body{font-family:Inter,Segoe UI,Arial,sans-serif;color:#1b2533;margin:0;background:#eef1f5}
.page{max-width:820px;margin:20px auto;background:#fff;padding:28px 34px;box-shadow:0 2px 12px rgba(0,0,0,.08)}
h1{font-size:20px;margin:0}h2{font-size:14px;margin:18px 0 6px;text-transform:uppercase;letter-spacing:.04em;color:#41526b}
.sub,.small{font-size:11.5px;color:#5b6b82}.top{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;
border-bottom:2px solid #0f2541;padding-bottom:10px}.score{font-size:38px;font-weight:800;line-height:1;text-align:right}
.score span{font-size:12px;color:#5b6b82;font-weight:500;display:block}table{border-collapse:collapse;width:100%;font-size:11.5px}
td,th{border-bottom:1px solid #e3e8ef;padding:4px 6px;text-align:left;vertical-align:top}td:first-child{white-space:nowrap}th{color:#5b6b82;font-weight:600}
.kv td:first-child{color:#5b6b82;width:42%}.num{text-align:right}ul{margin:4px 0 0 18px;padding:0;font-size:12.5px}
li{margin:2px 0}.note{font-size:12.5px;line-height:1.5;background:#f4f7fb;border-left:3px solid #1f6feb;padding:8px 12px}
.foot{margin-top:18px;border-top:1px solid #e3e8ef;padding-top:8px}.btn{position:fixed;top:14px;right:14px;
padding:8px 14px;background:#1f6feb;color:#fff;border:0;border-radius:8px;cursor:pointer}
@media print{body{background:#fff}.page{box-shadow:none;margin:0;max-width:none;padding:0}.btn{display:none}
@page{size:A4;margin:14mm}}
"""


def _n(x, d=0):
    try:
        return f"{float(x):,.{d}f}".replace(",", " ")
    except (TypeError, ValueError):
        return "—"


def _pct(x):
    return "—" if x is None else f"{float(x) * 100:.0f}%"


def render(det: dict, note: str, lang: str = "uz", demo: bool = False) -> str:
    t = L.get(lang, L["uz"])
    e = escape
    cust_id = "" if demo else f" · {t['tin']} {e(str(det['customer_inn']))}"
    sup_id = "" if demo else f" · {t['tin']} {e(str(det['provider_inn']))}"
    reasons = det.get(f"reasons_{lang}") or det.get("reasons_uz") or []
    law = (det.get("legal") or {}).get(lang) or []
    fb = det.get("feedback")
    verdict = (f"{t['verdicts'].get(fb['verdict'], fb['verdict'])} · {e(fb.get('at', ''))}"
               + (f" — {e(fb['note'])}" if fb.get("note") else "")) if fb else t["none"]
    names = FEATURES.get(lang, {})
    shap = "".join(f"<li>{e(names.get(s.get('feature'), str(s.get('label', s.get('feature')))))} ({s.get('value')}): "
                   f"+{s.get('impact')}</li>"
                   for s in det.get("shap_top") or [])
    rows = "".join(
        f"<tr><td>{e(str(x.get('deal_date', ''))[:10])}</td><td class='num'>{_n((x.get('start_cost') or 0) / 1e6, 2)}</td>"
        f"<td class='num'>{_n((x.get('deal_cost') or 0) / 1e6, 2)}</td><td class='num'>{_n(x.get('disc'), 2)}%</td>"
        f"<td class='num'>{int(x['participants']) if x.get('participants') else '—'}</td><td>{e(str(x.get('category_name') or ''))[:70]}</td></tr>"
        for x in (det.get("deals") or [])[:40])
    score = det.get("hybrid_score") or 0
    color = "#c0262d" if score >= 65 else "#e8730c" if score >= 50 else "#d9a400" if score >= 35 else "#2e8b57"
    return f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>{t['title']} — TenderGuard</title>
<style>{CSS}</style></head><body><button class="btn" onclick="window.print()">{t['print']}</button><div class="page">
<div class="top"><div><h1>TenderGuard · {t['title']}</h1><div class="sub">{t['sub']}</div>
<p style="margin:10px 0 0"><b>{t['customer']}:</b> {e(str(det['customer_name']))}<span class="small">{cust_id}</span><br>
<b>{t['supplier']}:</b> {e(str(det['supplier_name']))}<span class="small">{sup_id}</span></p></div>
<div class="score" style="color:{color}">{int(score + 0.5)}<span>{t['score']} /100</span></div></div>
<table class="kv" style="margin-top:12px">
<tr><td>{t['deals']}</td><td>{det.get('n_deals')} / {det.get('cust_deals')}</td></tr>
<tr><td>{t['value']}</td><td>{_n((det.get('value_uzs') or 0) / 1e6, 1)}</td></tr>
<tr><td>{t['overpay']}</td><td>{_n((det.get('possible_overpay_uzs') or 0) / 1e6, 1)}</td></tr>
<tr><td>{t['share']}</td><td>{_pct(det.get('share_cust'))}</td></tr>
<tr><td>{t['period']}</td><td>{e(str(det.get('first_deal')))} — {e(str(det.get('last_deal')))}</td></tr>
<tr><td>{t['scores']}</td><td>{t['hybrid']} {_n(score, 1)} · {t['rules']} {_n(det.get('rules'), 1)} ·
XGBoost {_n(det.get('xgb'), 1)} · Isolation Forest {_n(det.get('iforest'), 1)}</td></tr>
<tr><td>{t['verdict']}</td><td>{verdict}</td></tr></table>
<h2>{t['note']}</h2><div class="note">{e(note)}</div>
<h2>{t['why']}</h2><ul>{''.join(f'<li>{e(r)}</li>' for r in reasons) or '<li>—</li>'}</ul>
{f"<h2>{t['law']}</h2><ul>{''.join(f'<li>{e(x)}</li>' for x in law)}</ul>" if law else ''}
{f"<h2>{t['shap']}</h2><ul>{shap}</ul>" if shap else ''}
<h2>{t['list']}</h2><table><tr><th>{t['date']}</th><th class="num">{t['start']}</th><th class="num">{t['final']}</th>
<th class="num">{t['disc']}</th><th class="num">{t['bidders']}</th><th>{t['lot']}</th></tr>{rows}</table>
<div class="foot small">{t['made']}: {datetime.now():%d.%m.%Y %H:%M} · TenderGuard · {t['foot']}</div>
</div></body></html>"""
