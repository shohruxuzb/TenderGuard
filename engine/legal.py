"""
Which provisions of the Law "On Competition" a set of red flags points to.

Law of the Republic of Uzbekistan "On Competition", No. ZRU-850 of 3 July 2023, in force since 4 October 2023:
https://lex.uz/docs/6518381

- Article 19, part 2, clause 3: agreements between competitors that lead to raising, lowering or maintaining
  prices at tenders, auctions, exchanges and other trades are prohibited (horizontal bid rigging).
- Article 29 (requirements against restricting competition in trades): operators, organisers, customers and
  participants may not make anti-competitive agreements or concerted actions, coordinate the participants'
  activity, or create preferential conditions for one or more participants; a breach is grounds to annul the
  trade results and the contract.

This is a pointer for the inspector to the norms worth checking, never a legal conclusion.
"""

LAW_URL = "https://lex.uz/docs/6518381"

PROVISIONS = {
    "art19": {
        "uz": "“Raqobat to‘g‘risida”gi Qonun (O‘RQ-850), 19-modda 2-qism 3-band: raqobatchilarning tenderlar, "
              "auksionlar va boshqa savdolarda narxlarni oshirish, pasaytirish yoki saqlab turishga olib keladigan "
              "kelishuvlari taqiqlanadi.",
        "ru": "Закон «О конкуренции» (ЗРУ-850), ст. 19 ч. 2 п. 3: запрещены соглашения конкурентов, ведущие к "
              "повышению, снижению или поддержанию цен на тендерах, аукционах и иных торгах.",
        "en": "Law “On Competition” (ZRU-850), Art. 19(2)(3): agreements between competitors that raise, lower or "
              "maintain prices at tenders, auctions and other trades are prohibited.",
    },
    "art29": {
        "uz": "O‘RQ-850, 29-modda: savdolarda raqobatga qarshi kelishuvlar va kelishilgan harakatlar, ishtirokchilar "
              "faoliyatini muvofiqlashtirish hamda bitta ishtirokchiga imtiyozli shart-sharoit yaratish taqiqlanadi; "
              "buzilish savdo natijalari va shartnomani haqiqiy emas deb topishga asos bo‘ladi.",
        "ru": "ЗРУ-850, ст. 29: на торгах запрещены антиконкурентные соглашения и согласованные действия, координация "
              "деятельности участников, создание преимущественных условий участнику; нарушение — основание для "
              "признания результатов торгов и договора недействительными.",
        "en": "ZRU-850, Art. 29: anti-competitive agreements and concerted actions in trades, coordinating bidders, "
              "and preferential conditions for a bidder are prohibited; a breach is grounds to annul the trade "
              "results and the contract.",
    },
}

SHORT = {
    "art19": {"uz": "O‘RQ-850 19-m. 2-q. 3-b.", "ru": "ЗРУ-850 ст. 19 ч. 2 п. 3", "en": "ZRU-850 Art. 19(2)(3)"},
    "art29": {"uz": "O‘RQ-850 29-modda", "ru": "ЗРУ-850 ст. 29", "en": "ZRU-850 Art. 29"},
}

# Red flag -> the norms it is evidence for. Turn-taking, cover bids and prices that do not move point to
# competitors agreeing among themselves (Art. 19); one firm always winning one buyer points to favouritism
# in the trade itself (Art. 29), which also covers agreements between bidders.
FLAG_TO_LAW = {
    "rotation": ["art19", "art29"],
    "min_bid": ["art19", "art29"],
    "low_comp": ["art19", "art29"],
    "price_gap": ["art19"],
    "dominance": ["art29"],
    "exclusive": ["art29"],
}

DISCLAIMER = {
    "uz": "Bu yuridik xulosa emas: belgilar quyidagi normalar bo‘yicha tekshiruv o‘tkazishga asos bo‘lishi mumkin.",
    "ru": "Это не юридическое заключение: признаки могут быть основанием для проверки по следующим нормам.",
    "en": "Not a legal conclusion: the signals may justify a check under these provisions.",
}


def keys_for(flags: list[str]) -> list[str]:
    """Norm keys for a list of red-flag keys, most specific first, no duplicates."""
    found = {k for f in flags for k in FLAG_TO_LAW.get(f, [])}
    return [k for k in ("art19", "art29") if k in found]


def provisions(flags: list[str], lang: str = "uz") -> list[str]:
    return [PROVISIONS[k][lang] for k in keys_for(flags)]


def short(flags: list[str], lang: str = "uz") -> str:
    return "; ".join(SHORT[k][lang] for k in keys_for(flags))
