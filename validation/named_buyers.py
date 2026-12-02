"""
Buyers the Competition Committee publicly named in 2025-2026 for violations in public procurement
(mostly Article 29 of the Law "On Competition"), collected from press reports of the Committee's findings.

Each entry: label, source, token groups. A buyer in our data matches when its name (transliterated to Latin)
contains at least one token from every group. PICK resolves names that match more than one buyer.

Sources: anhor.uz/uzl/news/davlat-xaridlari-qonunbuzilishlar; yuz.uz (43 bn so'm, 2025);
uz.kursiv.media/?p=2015795 (7.2 bn); uz.kursiv.media/?p=2053898 (17 bn); uzdaily.uz (9.2 bn, 16.12.2025);
anhor.uz/ru/news/goszakupki (25 bn); spot.uz/ru/2026/10/07/navoiy-suv; raqobat.gov.uz/en/?p=71947 and
raqobat.gov.uz/en/deficiencies-identified-in-public-procurement-worth-nearly-3-5-billion-soums-eliminated.
"""
CASES = [
 ("Bekobod ovqatlanish kombinati", "anhor 9.3bn", [["bekobod","bekabad"],["ovqatlan"]]),
 ("Uchqo'rg'on tuman tibbiyot birlashmasi", "anhor 9.3bn", [["uchqorgon","uchkurgan"],["tibbiyot","meditsin"]]),
 ("Uchqo'rg'on volleyball boarding school", "anhor 9.3bn", [["uchqorgon","uchkurgan"],["voleybol"]]),
 ("Urganch shahar tibbiyot birlashmasi", "anhor 9.3bn", [["urganch","urgench"],["tibbiyot"],["shahar"]]),
 ("Surxondaryo children's multi-profile medical centre", "anhor 9.3bn", [["surhondar","surxondar","surhandar"],["bolalar"],["kop tarmoq","kup tarmok","kop tarmok","ko'p tarmoq"]]),
 ("Piskent tumani hokimligi", "anhor 9.3bn", [["piskent"],["hokimlig","hokimiyat","hokimli"]]),
 ("Yangibozor maktabgacha va maktab ta'limi", "anhor 9.3bn", [["yangibozor","yangibazar"],["maktabgacha"]]),
 ("Navoiy shahar obodonlashtirish", "anhor 9.3bn", [["navoiy","navoi"],["obodonlashtirish","obodonlashtir"],["shahar"]]),
 ("Kungrad sanatorium (UTY)", "yuz.uz 43bn", [["qongirot","kungrad","kungirot","qungirot","kongirot"],["sanator","sihatgoh","sanatoriy"]]),
 ("Koson tumani mahallalar uyushmasi", "yuz.uz 43bn", [["koson","kasan"],["mahalla"]]),
 ("O'zbekko'mir AJ", "yuz.uz 43bn", [["ozbekkomir","uzbekkomir","ozbekkumir","uzbekugol"]]),
 ("Guliston tumani obodonlashtirish", "kursiv 7.2bn", [["guliston"],["obodonlashtir"]]),
 ("Baliqchi tumani 2-son texnikum", "kursiv 7.2bn", [["baliqchi","balikchi"],["tehnikum","texnikum"]]),
 ("Quva tumani obodonlashtirish", "kursiv 7.2bn", [["quva","kuva"],["obodonlashtir"]]),
 ("Mikrokreditbank", "kursiv 17bn", [["mikrokreditbank"]]),
 ("Saksonota o'rmon xo'jaligi", "kursiv 17bn", [["saksonota","saksanata"]]),
 ("Bo'ston tumani tibbiyot birlashmasi (Andijon)", "kursiv 17bn", [["boston","buston"],["tibbiyot"]]),
 ("Nukus kurash maktabi", "kursiv 17bn", [["nukus"],["kurash"]]),
 ("Oqdaryo tumani mahalla", "kursiv 17bn", [["oqdaryo","okdaryo","akdarya"],["mahalla"]]),
 ("Kattaqo'rg'on tumani obodonlashtirish", "kursiv 17bn", [["kattaqorgon","kattakurgan","kattaqurgon","kattakorgon"],["obodonlashtir"]]),
 ("Samarqand xalqaro aeroporti", "kursiv 17bn", [["samarqand","samarkand"],["aeroport"]]),
 ("Mingbuloq tumani mahallalar uyushmasi", "uzdaily 9.2bn", [["mingbuloq","mingbulok","mingbulak"],["mahalla"]]),
 ("G'uzor tumani obodonlashtirish", "uzdaily 9.2bn", [["guzor","gu'zor","guzar"],["obodonlashtir"]]),
 ("Shahrisabz tuman yo'llardan foydalanish", "uzdaily 9.2bn", [["shahrisabz"],["yollardan","yullardan","yo'llardan"]]),
 ("Shumanoy tumani obodonlashtirish", "uzdaily 9.2bn", [["shumanoy","shumanay"],["obodonlashtir"]]),
 ("Nukus Muruvvat ayollar internati", "uzdaily 9.2bn", [["muruvvat"]]),
 ("O'zdaverloyiha filiali", "uzdaily 9.2bn", [["ozdaverloyiha","uzdaverloyiha","ozdavyerloyiha","ozdaverloyixa"]]),
 ("Sirdaryo chiqindilar poligonlari direksiyasi", "uzdaily 9.2bn", [["poligon"],["chiqindi"]]),
 ("Angor tumani xalq ta'limi", "uzdaily 9.2bn", [["angor"],["talim","ta'lim"]]),
 ("Termiz tumani xalq ta'limi", "uzdaily 9.2bn", [["termiz tumani"],["talim","ta'lim"]]),
 ("Xiva shahri ixtisoslashtirilgan internati", "uzdaily 9.2bn", [["hiva","xiva","khiva"],["internat"]]),
 ("O'zbekiston texnologik metallar kombinati", "uzdaily 9.2bn", [["tehnologik metallar","texnologik metallar","tehnologik metall"]]),
 ("Navoiy suv ta'minoti", "spot 2026-10", [["navoiy","navoi"],["suv taminoti","suv ta'minoti","suvtaminot"]]),
 ("Navbahor tumani obodonlashtirish", "anhor ru 25bn", [["navbahor","navbaxor"],["obodonlashtir"]]),
 ("Konimex tumani obodonlashtirish", "anhor ru 25bn", [["konimeh","konimex","kanimeh"],["obodonlashtir"]]),
 ("Nurota tumani obodonlashtirish", "anhor ru 25bn", [["nurota","nurata"],["obodonlashtir"]]),
 ("Hududgaz Komplektatsiya", "anhor ru 25bn", [["hududgaz komplekt","hududgazkomplekt"]]),
 ("Ko'prikqurilish AJ", "anhor ru 25bn", [["koprikqurilish","kuprikkurilish","koprikkurilish","kuprikqurilish"]]),
 ("Romitan tumani tibbiyot birlashmasi", "raqobat.gov.uz", [["romitan","ramitan"],["tibbiyot"]]),
 ("Sharg'un ko'mir AJ", "raqobat.gov.uz", [["shargun"],["komir","kumir"]]),
]

# label -> exact buyer name when several match (None = no reliable match: e.g. a district with the same name
# in another region, or several boarding schools in one town)
PICK = {
    "Piskent tumani hokimligi": "Пискент тумани Хокимлиги",
    "Koson tumani mahallalar uyushmasi": "Узбекистон Махаллалари уюшмасининг Косон туман булими",
    "Guliston tumani obodonlashtirish": "Гулистон тумани кошидаги Ободонлаштириш бошкармаси",
    "Quva tumani obodonlashtirish": "Кува туман Ободонлаштириш бошкармаси",
    "Mikrokreditbank": "MIKROKREDITBANK ATB",
    "Bo'ston tumani tibbiyot birlashmasi (Andijon)": None,
    "Samarqand xalqaro aeroporti": 'ООО "SAMARQAND XALQARO AEROPORTI"',
    "Mingbuloq tumani mahallalar uyushmasi": "Мингбулок туман махаллалар уюшмаси",
    "Nukus Muruvvat ayollar internati": None,
    "O'zdaverloyiha filiali": "startswith:\"Ўздаверлойиҳа\" ДИЛИ ҚР",
    "Sirdaryo chiqindilar poligonlari direksiyasi": "CHIQINDI POLIGONLARINI BOSHQARISH DIREKSIYASI SIRDARYO",
    "Angor tumani xalq ta'limi": "startswith:Ангор туман Мактабгача ва мактаб",
    "Xiva shahri ixtisoslashtirilgan internati": None,
    "Ko'prikqurilish AJ": "KO`PRIKQURILISH AJ",
}
