"""
TenderGuard - case summary for inspectors.

summarize(detail, lang) returns a short plain-language case note.
- If ANTHROPIC_API_KEY is set, an LLM rewrites the facts into a readable note (facts are passed in,
  the model is told not to add anything else).
- Otherwise (or if the call fails) a deterministic template is used, so the demo works offline.
"""
import json
import math
import os
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine import legal  # noqa: E402

LLM_URL = "https://api.anthropic.com/v1/messages"
LLM_MODEL = os.getenv("TG_LLM_MODEL", "claude-haiku-5-5")


def half_up(x) -> int:
    """Round 90.5 to 91 like the dashboard does (Python's round() would give 90)."""
    return int(math.floor((x or 0) + 0.5))


def mln(x):
    return f"{(x or 0) / 1e6:,.1f}".replace(",", " ")


def pct(x):
    return f"{round((x or 0) * 100)}%"


def split_signal(deals: list[dict]) -> dict | None:
    """Many lots with almost the same start price within 30 days -> possible contract splitting."""
    rows = sorted([d for d in deals if d.get("start_cost")], key=lambda d: d["deal_date"])
    best = None
    for d in rows:
        same = [x for x in rows if abs(x["start_cost"] - d["start_cost"]) <= 0.01 * d["start_cost"]
                and 0 <= (_days(x["deal_date"]) - _days(d["deal_date"])) <= 30]
        if len(same) >= 3 and (best is None or len(same) > best["n"]):
            best = {"n": len(same), "price": d["start_cost"], "from": d["deal_date"], "to": same[-1]["deal_date"]}
    return best


def _days(s):
    y, m, d = map(int, s[:10].split("-"))
    return y * 365 + m * 30.5 + d


def facts(det: dict) -> dict:
    sp = split_signal(det.get("deals", []))
    rot = det.get("rotation_group") or []
    return {
        "customer": det["customer_name"], "customer_inn": det["customer_inn"],
        "supplier": det["supplier_name"], "supplier_inn": det["provider_inn"],
        "period": [det["first_deal"], det["last_deal"]], "wins": det["n_deals"], "customer_deals": det["cust_deals"],
        "share_of_customer": pct(det["share_cust"]), "supplier_dependence": pct(det["share_sup"]),
        "deals_under_1pct_discount": pct(det["low_comp_rate"]), "deals_with_2_bidders": pct(det["two_bid_rate"]),
        "median_discount_pct": round(det.get("median_disc") or 0, 2),
        "value_mln_uzs": mln(det["value_uzs"]), "possible_overpay_mln_uzs": mln(det.get("possible_overpay_uzs")),
        "score": half_up(det["hybrid_score"]), "rules": half_up(det["rules"]), "xgb": half_up(det["xgb"]),
        "rotation": {"firms": rot[0]["group_size"], "group_share": pct(rot[0]["group_share"]),
                     "members": rot[0]["member_names"]} if rot else None,
        "possible_splitting": {"lots": sp["n"], "start_price_mln": mln(sp["price"]), "from": sp["from"], "to": sp["to"]}
        if sp else None,
        "provisions_to_check": det.get("legal_keys") or [],
    }


def template(f: dict, lang: str = "uz") -> str:
    if lang == "ru":
        t = [f"«{f['supplier']}» (ИНН {f['supplier_inn']}) в период {f['period'][0]} – {f['period'][1]} выиграл "
             f"{f['wins']} из {f['customer_deals']} торгов ({f['share_of_customer']}), проведённых заказчиком «{f['customer']}».",
             f"{f['deals_under_1pct_discount']} этих сделок завершились снижением менее 1% от стартовой цены "
             f"(медианная скидка {f['median_discount_pct']}%), в {f['deals_with_2_bidders']} сделок участвовали только 2 участника.",
             f"Общая стоимость {f['value_mln_uzs']} млн сум; возможная переплата по сравнению с обычной скидкой — "
             f"{f['possible_overpay_mln_uzs']} млн сум."]
        if f["rotation"]:
            t.append(f"Торги заказчика поочерёдно выигрывают {f['rotation']['firms']} фирмы "
                     f"(доля группы {f['rotation']['group_share']}).")
        if f["possible_splitting"]:
            s = f["possible_splitting"]
            t.append(f"В период {s['from']} – {s['to']} проведено {s['lots']} лотов с почти одинаковой стартовой ценой "
                     f"(~{s['start_price_mln']} млн сум) — возможное дробление закупки.")
        t.append(f"Балл риска {f['score']}/100. Рекомендуемые проверки: кто был вторым участником по протоколам; "
                 f"связи между фирмами (учредители, адрес, телефон); можно ли было провести закупку одними торгами.")
        t.append(law_line(f, "ru"))
        return " ".join(x for x in t if x)
    if lang == "en":
        t = [f"{f['supplier']} (TIN {f['supplier_inn']}) won {f['wins']} of {f['customer_deals']} tenders "
             f"({f['share_of_customer']}) held by {f['customer']} between {f['period'][0]} and {f['period'][1]}.",
             f"{f['deals_under_1pct_discount']} of these deals closed less than 1% below the start price "
             f"(median discount {f['median_discount_pct']}%), and {f['deals_with_2_bidders']} had only two bidders.",
             f"Total value: {f['value_mln_uzs']} mln so'm; possible overpayment vs. normal discounts: "
             f"{f['possible_overpay_mln_uzs']} mln so'm."]
        if f["rotation"]:
            t.append(f"The customer's tenders are shared by {f['rotation']['firms']} firms that take turns winning "
                     f"(group share {f['rotation']['group_share']}).")
        if f["possible_splitting"]:
            s = f["possible_splitting"]
            t.append(f"{s['lots']} lots with almost the same start price (~{s['start_price_mln']} mln so'm) were "
                     f"held between {s['from']} and {s['to']}, which may indicate contract splitting.")
        t.append(f"Risk score {f['score']}/100. Suggested checks: who the second bidder was in the protocols; "
                 f"links between the firms (founders, address, phone); whether the purchase could have been one tender.")
        t.append(law_line(f, "en"))
        return " ".join(x for x in t if x)
    t = [f"«{f['supplier']}» (STIR {f['supplier_inn']}) {f['period'][0]} – {f['period'][1]} davrida "
         f"«{f['customer']}» o‘tkazgan {f['customer_deals']} ta savdodan {f['wins']} tasini ({f['share_of_customer']}) yutgan.",
         f"Bu bitimlarning {f['deals_under_1pct_discount']} qismi boshlang‘ich narxdan 1% dan kam pasaygan "
         f"(mediana chegirma {f['median_discount_pct']}%), {f['deals_with_2_bidders']} qismida faqat 2 ishtirokchi qatnashgan.",
         f"Jami qiymat {f['value_mln_uzs']} mln so‘m; odatiy chegirma darajasiga nisbatan ehtimoliy ortiqcha to‘lov "
         f"{f['possible_overpay_mln_uzs']} mln so‘m."]
    if f["rotation"]:
        t.append(f"Buyurtmachi savdolarini {f['rotation']['firms']} ta firma navbatma-navbat yutmoqda "
                 f"(guruh ulushi {f['rotation']['group_share']}).")
    if f["possible_splitting"]:
        s = f["possible_splitting"]
        t.append(f"{s['from']} – {s['to']} oralig‘ida boshlang‘ich narxi deyarli bir xil (~{s['start_price_mln']} mln so‘m) "
                 f"{s['lots']} ta lot o‘tkazilgan — xaridni bo‘lib yuborish ehtimoli.")
    t.append(f"Xavf bali {f['score']}/100. Tavsiya etiladigan tekshiruv: bayonnomalarda ikkinchi ishtirokchi kimligi; "
             f"firmalar o‘rtasidagi bog‘liqlik (ta’sischilar, manzil, telefon); xarid bitta savdo sifatida o‘tkazilishi mumkinmidi.")
    t.append(law_line(f, "uz"))
    return " ".join(x for x in t if x)


def law_line(f: dict, lang: str) -> str:
    keys = f.get("provisions_to_check") or []
    if not keys:
        return ""
    refs = "; ".join(legal.SHORT[k][lang] for k in keys)
    return {"uz": f"Tekshiriladigan normalar: {refs} (yuridik xulosa emas).",
            "ru": f"Нормы для проверки: {refs} (не юридическое заключение).",
            "en": f"Provisions to check: {refs} (not a legal conclusion)."}[lang]


def llm(f: dict, lang: str) -> str | None:
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return None
    language = {"uz": "Uzbek (Latin script)", "ru": "Russian", "en": "English"}.get(lang, "Uzbek (Latin script)")
    prompt = (f"You write short case notes for competition-authority inspectors in {language}. "
              "Use ONLY the facts in the JSON below; do not invent names, numbers or conclusions. "
              "Say these are screening signals, not proof. 4-6 sentences, then one line of suggested checks.\n\n"
              + json.dumps(f, ensure_ascii=False))
    try:
        r = requests.post(LLM_URL, timeout=20, headers={
            "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
            json={"model": LLM_MODEL, "max_tokens": 500, "messages": [{"role": "user", "content": prompt}]})
        r.raise_for_status()
        return r.json()["content"][0]["text"].strip()
    except Exception:
        return None


def summarize(det: dict, lang: str = "uz") -> dict:
    f = facts(det)
    text = llm(f, lang)
    return {"text": text or template(f, lang), "source": "llm" if text else "template", "facts": f}
