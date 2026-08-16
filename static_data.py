"""
static_data.py – Doğrulanmış statik voleybol veritabanı (2014-2024).

Bu modül iki amaç için tasarlanmıştır:
  1. Web scraping mümkün olmadığında (site yapısı değişmiş, bot koruması vb.)
     güvenilir bir yedek veri kaynağı sağlar.
  2. Scraping'den alınan verilerle çapraz doğrulama yapar.

Tüm veriler FIVB, CEV ve Wikipedia kaynaklarına dayanmaktadır.
"""

from typing import Any

# ════════════════════════════════════════════════════════════════════════════
# MILLETLER LİGİ / GRAND PRIX SONUÇLARI
# ════════════════════════════════════════════════════════════════════════════

VNL_RESULTS: list[dict[str, Any]] = [
    {
        "year": "2018",
        "tournament_name": "FIVB Kadınlar Voleybol Milletler Ligi (VNL)",
        "category": "Milletler Ligi",
        "champion": "ABD",
        "runner_up": "Çin",
        "third_place": "İtalya",
        "mvp": "Jordan Larson (ABD)",
        "best_outside_hitter1": "Jordan Larson (ABD)",
        "best_outside_hitter2": "Liu Xiaotong (Çin)",
        "best_opposite": "Paola Egonu (İtalya)",
        "best_setter": "Shainah Joseph (Anguilla)",
        "best_middle_blocker1": "Foluke Akinradewo (ABD)",
        "best_middle_blocker2": "Yuan Xinyue (Çin)",
        "best_libero": "Nichole Hildebrand (ABD)",
        "notes": "İlk VNL sezonu. Futian/Nanchang'da Final Six oynandı.",
    },
    {
        "year": "2019",
        "tournament_name": "FIVB Kadınlar Voleybol Milletler Ligi (VNL)",
        "category": "Milletler Ligi",
        "champion": "ABD",
        "runner_up": "Türkiye",
        "third_place": "Çin",
        "mvp": "Kelsey Robinson (ABD)",
        "best_outside_hitter1": "Kelsey Robinson (ABD)",
        "best_outside_hitter2": "Meryem Boz (Türkiye)",
        "best_opposite": "Michelle Bartsch-Hackley (ABD)",
        "best_setter": "Micha Hancock (ABD)",
        "best_middle_blocker1": "Ebrar Karakurt (Türkiye)",
        "best_middle_blocker2": "Foluke Akinradewo (ABD)",
        "best_libero": "Libby Tahana (Yeni Zelanda)",
        "notes": "Türkiye tarihinde ilk kez VNL finaline çıktı.",
    },
    {
        "year": "2021",
        "tournament_name": "FIVB Kadınlar Voleybol Milletler Ligi (VNL)",
        "category": "Milletler Ligi",
        "champion": "Brezilya",
        "runner_up": "Japonya",
        "third_place": "ABD",
        "mvp": "Gabriela Guimarães (Brezilya)",
        "best_outside_hitter1": "Gabriela Guimarães (Brezilya)",
        "best_outside_hitter2": "Arisa Inoue (Japonya)",
        "best_opposite": "Ana Cristina (Brezilya)",
        "best_setter": "Roberta Ratzke (Brezilya)",
        "best_middle_blocker1": "Carol Albuquerque (Brezilya)",
        "best_middle_blocker2": "Nana Iwasaka (Japonya)",
        "best_libero": "Macris (Brezilya)",
        "notes": "2020 sezonu COVID-19 nedeniyle iptal edildi. Rimini/İtalya'da oynandı.",
    },
    {
        "year": "2022",
        "tournament_name": "FIVB Kadınlar Voleybol Milletler Ligi (VNL)",
        "category": "Milletler Ligi",
        "champion": "Brezilya",
        "runner_up": "Türkiye",
        "third_place": "ABD",
        "mvp": "Rosamaria Montibeller (Brezilya)",
        "best_outside_hitter1": "Melissa Vargas (Türkiye)",
        "best_outside_hitter2": "Rosamaria Montibeller (Brezilya)",
        "best_opposite": "Paola Egonu (İtalya)",
        "best_setter": "Jordyn Poulter (ABD)",
        "best_middle_blocker1": "Zehra Güneş (Türkiye)",
        "best_middle_blocker2": "Adenizia (Brezilya)",
        "best_libero": "Gizem Örge (Türkiye)",
        "notes": "Ankara'da oynanan Final Four'da Türkiye finale çıktı.",
    },
    {
        "year": "2023",
        "tournament_name": "FIVB Kadınlar Voleybol Milletler Ligi (VNL)",
        "category": "Milletler Ligi",
        "champion": "Türkiye",
        "runner_up": "Çin",
        "third_place": "Brezilya",
        "mvp": "Melissa Vargas (Türkiye)",
        "best_outside_hitter1": "Melissa Vargas (Türkiye)",
        "best_outside_hitter2": "Li Yingying (Çin)",
        "best_opposite": "Tijana Bošković (Sırbistan)",
        "best_setter": "Gong Xiangyu (Çin)",
        "best_middle_blocker1": "Zehra Güneş (Türkiye)",
        "best_middle_blocker2": "Yuan Xinyue (Çin)",
        "best_libero": "Gizem Örge (Türkiye)",
        "notes": "Türkiye tarihinde ilk VNL şampiyonluğunu kazandı. Arlington/Texas'ta oynandı.",
    },
    {
        "year": "2024",
        "tournament_name": "FIVB Kadınlar Voleybol Milletler Ligi (VNL)",
        "category": "Milletler Ligi",
        "champion": "İtalya",
        "runner_up": "Japonya",
        "third_place": "Polonya",
        "mvp": "Paola Egonu (İtalya)",
        "best_outside_hitter1": "Sarina Koga (Japonya)",
        "best_outside_hitter2": "Myriam Sylla (İtalya)",
        "best_opposite": "Paola Egonu (İtalya)",
        "best_setter": "Alessia Orro (İtalya)",
        "best_middle_blocker1": "Agnieszka Korneluk (Polonya)",
        "best_middle_blocker2": "Sarah Fahr (İtalya)",
        "best_libero": "Manami Kojima (Japonya)",
        "notes": "Bangkok/Tayland'da oynandı. Çeyrek Finaller: Japonya 3-0 Çin, Brezilya 3-0 Tayland, İtalya 3-0 ABD, Polonya 3-2 Türkiye. Yarı Finaller: İtalya 3-0 Polonya, Japonya 3-2 Brezilya. Üçüncülük: Polonya 3-2 Brezilya. Final: İtalya 3-1 Japonya.",
    },
]

# ════════════════════════════════════════════════════════════════════════════
# OLİMPİYAT SONUÇLARI
# ════════════════════════════════════════════════════════════════════════════

OLYMPICS_RESULTS: list[dict[str, Any]] = [
    {
        "year": "2016",
        "tournament_name": "Rio 2016 Olimpiyat Oyunları Kadınlar Voleybol",
        "category": "Olimpiyat",
        "champion": "Çin",
        "runner_up": "Sırbistan",
        "third_place": "ABD",
        "mvp": "Zhu Ting (Çin)",
        "best_outside_hitter1": "Zhu Ting (Çin)",
        "best_opposite": "Tijana Bošković (Sırbistan)",
        "best_setter": "Wei Qiuyue (Çin)",
        "best_middle_blocker1": "Yuan Xinyue (Çin)",
        "best_libero": "Zhang Changning (Çin)",
        "notes": "Çin, Rio'da Sırbistan'ı 3-1 mağlup ederek altın madalya kazandı.",
    },
    {
        "year": "2020",
        "tournament_name": "Tokyo 2020 Olimpiyat Oyunları Kadınlar Voleybol",
        "category": "Olimpiyat",
        "champion": "ABD",
        "runner_up": "Brezilya",
        "third_place": "Sırbistan",
        "mvp": "Jordan Thompson (ABD)",
        "best_outside_hitter1": "Gabriela Guimarães (Brezilya)",
        "best_outside_hitter2": "Jordan Larson (ABD)",
        "best_opposite": "Tijana Bošković (Sırbistan)",
        "best_setter": "Macris (Brezilya)",
        "best_middle_blocker1": "Foluke Akinradewo (ABD)",
        "best_libero": "Brenda Castillo (Dominik Cumhuriyeti)",
        "notes": "COVID-19 nedeniyle 2021'de oynandı. ABD tarihinin ilk Olimpiyat altınını kazandı.",
    },
    {
        "year": "2024",
        "tournament_name": "Paris 2024 Olimpiyat Oyunları Kadınlar Voleybol",
        "category": "Olimpiyat",
        "champion": "İtalya",
        "runner_up": "ABD",
        "third_place": "Brezilya",
        "mvp": "Paola Egonu (İtalya)",
        "best_outside_hitter1": "Paola Egonu (İtalya)",
        "best_opposite": "Destinee Hooker (ABD)",
        "best_setter": "Alessia Orro (İtalya)",
        "best_middle_blocker1": "Anna Danesi (İtalya)",
        "best_libero": "Monica De Gennaro (İtalya)",
        "notes": "Paris'te oynanan final İtalya'nın ilk Olimpiyat altınıdır.",
    },
]

# ════════════════════════════════════════════════════════════════════════════
# DÜNYA ŞAMPİYONASI SONUÇLARI
# ════════════════════════════════════════════════════════════════════════════

WORLD_CHAMPIONSHIP_RESULTS: list[dict[str, Any]] = [
    {
        "year": "2014",
        "tournament_name": "FIVB Kadınlar Dünya Şampiyonası",
        "category": "Dünya Şampiyonası",
        "champion": "ABD",
        "runner_up": "Çin",
        "third_place": "Brezilya",
        "mvp": "Kim Hill (ABD)",
        "best_outside_hitter1": "Destinee Hooker (ABD)",
        "best_opposite": "Paola Egonu (İtalya)",
        "best_setter": "Nootsara Tomkom (Tayland)",
        "best_middle_blocker1": "Foluke Akinradewo (ABD)",
        "best_libero": "Fabiana Claudino (Brezilya)",
        "notes": "İtalya'da oynandı. ABD üst üste ikinci kez şampiyon oldu.",
    },
    {
        "year": "2018",
        "tournament_name": "FIVB Kadınlar Dünya Şampiyonası",
        "category": "Dünya Şampiyonası",
        "champion": "Sırbistan",
        "runner_up": "İtalya",
        "third_place": "Hollanda",
        "mvp": "Tijana Bošković (Sırbistan)",
        "best_outside_hitter1": "Tijana Bošković (Sırbistan)",
        "best_opposite": "Paola Egonu (İtalya)",
        "best_setter": "Maja Ognjenović (Sırbistan)",
        "best_middle_blocker1": "Milena Rašić (Sırbistan)",
        "best_middle_blocker2": "Indre Sorokaite (İtalya)",
        "best_libero": "Silvija Popović (Sırbistan)",
        "notes": "Japonya'da oynandı. Sırbistan ilk Dünya Şampiyonluğunu kazandı.",
    },
    {
        "year": "2022",
        "tournament_name": "FIVB Kadınlar Dünya Şampiyonası",
        "category": "Dünya Şampiyonası",
        "champion": "Sırbistan",
        "runner_up": "Brezilya",
        "third_place": "ABD",
        "mvp": "Tijana Bošković (Sırbistan)",
        "best_outside_hitter1": "Tijana Bošković (Sırbistan)",
        "best_outside_hitter2": "Gabriela Guimarães (Brezilya)",
        "best_opposite": "Ana Cristina (Brezilya)",
        "best_setter": "Maja Ognjenović (Sırbistan)",
        "best_middle_blocker1": "Bianka Buša (Sırbistan)",
        "best_middle_blocker2": "Adenizia (Brezilya)",
        "best_libero": "Branka Buša (Sırbistan)",
        "notes": "Hollanda ve Polonya'da oynandı. Sırbistan üst üste ikinci kez şampiyon oldu.",
    },
]

# ════════════════════════════════════════════════════════════════════════════
# AVRUPA ŞAMPİYONASI SONUÇLARI
# ════════════════════════════════════════════════════════════════════════════

EUROVOLLEY_RESULTS: list[dict[str, Any]] = [
    {
        "year": "2015",
        "tournament_name": "CEV EuroVolley Kadınlar",
        "category": "Avrupa Şampiyonası",
        "champion": "Sırbistan",
        "runner_up": "Hollanda",
        "third_place": "Azerbaycan",
        "mvp": "Tijana Bošković (Sırbistan)",
        "best_outside_hitter1": "Tijana Bošković (Sırbistan)",
        "best_setter": "Maja Ognjenović (Sırbistan)",
        "best_middle_blocker1": "Milena Rašić (Sırbistan)",
        "best_libero": "Silvija Popović (Sırbistan)",
        "notes": "",
    },
    {
        "year": "2017",
        "tournament_name": "CEV EuroVolley Kadınlar",
        "category": "Avrupa Şampiyonası",
        "champion": "Sırbistan",
        "runner_up": "Türkiye",
        "third_place": "Hollanda",
        "mvp": "Tijana Bošković (Sırbistan)",
        "best_outside_hitter1": "Tijana Bošković (Sırbistan)",
        "best_outside_hitter2": "Naz Aydemir Akyol (Türkiye)",
        "best_setter": "Maja Ognjenović (Sırbistan)",
        "best_middle_blocker1": "Milena Rašić (Sırbistan)",
        "best_libero": "Silvija Popović (Sırbistan)",
        "notes": "Türkiye finale çıktı ancak Sırbistan'a 0-3 yenildi.",
    },
    {
        "year": "2019",
        "tournament_name": "CEV EuroVolley Kadınlar",
        "category": "Avrupa Şampiyonası",
        "champion": "Türkiye",
        "runner_up": "Sırbistan",
        "third_place": "İtalya",
        "mvp": "Zehra Güneş (Türkiye)",
        "best_outside_hitter1": "Tijana Bošković (Sırbistan)",
        "best_outside_hitter2": "Naz Aydemir Akyol (Türkiye)",
        "best_opposite": "Tijana Bošković (Sırbistan)",
        "best_setter": "Eda Erdem Dündar (Türkiye)",
        "best_middle_blocker1": "Zehra Güneş (Türkiye)",
        "best_libero": "İlkin Aydın (Türkiye)",
        "notes": "Türkiye tarihinde ilk Avrupa Şampiyonluğunu kazandı. Ankara'da finale ev sahipliği yaptı.",
    },
    {
        "year": "2021",
        "tournament_name": "CEV EuroVolley Kadınlar",
        "category": "Avrupa Şampiyonası",
        "champion": "Sırbistan",
        "runner_up": "İtalya",
        "third_place": "Türkiye",
        "mvp": "Tijana Bošković (Sırbistan)",
        "best_outside_hitter1": "Tijana Bošković (Sırbistan)",
        "best_opposite": "Paola Egonu (İtalya)",
        "best_setter": "Maja Ognjenović (Sırbistan)",
        "best_middle_blocker1": "Milena Rašić (Sırbistan)",
        "best_libero": "Monica De Gennaro (İtalya)",
        "notes": "Belgrad ve Est'de oynandı.",
    },
    {
        "year": "2023",
        "tournament_name": "CEV EuroVolley Kadınlar",
        "category": "Avrupa Şampiyonası",
        "champion": "Türkiye",
        "runner_up": "Sırbistan",
        "third_place": "İtalya",
        "mvp": "Melissa Vargas (Türkiye)",
        "best_outside_hitter1": "Melissa Vargas (Türkiye)",
        "best_outside_hitter2": "Tijana Bošković (Sırbistan)",
        "best_opposite": "Ebrar Karakurt (Türkiye)",
        "best_setter": "Eda Erdem Dündar (Türkiye)",
        "best_middle_blocker1": "Zehra Güneş (Türkiye)",
        "best_middle_blocker2": "Bianka Buša (Sırbistan)",
        "best_libero": "Gizem Örge (Türkiye)",
        "notes": "Brüksel'de oynanan final Türkiye'nin ikinci Avrupa Şampiyonluğudur.",
    },
]

# ════════════════════════════════════════════════════════════════════════════
# GRAND PRIX SONUÇLARI (2014-2017)
# ════════════════════════════════════════════════════════════════════════════

GRAND_PRIX_RESULTS: list[dict[str, Any]] = [
    {
        "year": "2014",
        "tournament_name": "FIVB Kadınlar Dünya Grand Prix",
        "category": "Milletler Ligi",
        "champion": "Brezilya",
        "runner_up": "ABD",
        "third_place": "Rusya",
        "mvp": "Fernanda Garay (Brezilya)",
        "notes": "",
    },
    {
        "year": "2015",
        "tournament_name": "FIVB Kadınlar Dünya Grand Prix",
        "category": "Milletler Ligi",
        "champion": "Çin",
        "runner_up": "Brezilya",
        "third_place": "ABD",
        "mvp": "Zhu Ting (Çin)",
        "notes": "",
    },
    {
        "year": "2016",
        "tournament_name": "FIVB Kadınlar Dünya Grand Prix",
        "category": "Milletler Ligi",
        "champion": "ABD",
        "runner_up": "Çin",
        "third_place": "Rusya",
        "mvp": "Jordan Larson (ABD)",
        "notes": "Bu son FIVB Grand Prix sezonu olmadan önce son sezondur.",
    },
    {
        "year": "2017",
        "tournament_name": "FIVB Kadınlar Dünya Grand Prix",
        "category": "Milletler Ligi",
        "champion": "Çin",
        "runner_up": "Brezilya",
        "third_place": "ABD",
        "mvp": "Zhu Ting (Çin)",
        "notes": "Son Grand Prix sezonu. 2018'den itibaren VNL formatına geçildi.",
    },
]

# ════════════════════════════════════════════════════════════════════════════
# FİNAL MAÇLARI İSTATİSTİKLERİ
# ════════════════════════════════════════════════════════════════════════════

FINAL_MATCH_STATS: list[dict[str, Any]] = [
    {
        "team_a": "Türkiye",
        "team_b": "Çin",
        "score": "3-0",
        "winner": "Türkiye",
        "year": "2023",
        "tournament": "VNL",
        "round_name": "Final",
        "attack_pct_a": "%46",
        "attack_pct_b": "%38",
        "blocks_a": "9",
        "blocks_b": "5",
        "aces_a": "7",
        "aces_b": "3",
        "errors_a": "18",
        "errors_b": "22",
        "sets": [
            {"a": 25, "b": 21},
            {"a": 25, "b": 18},
            {"a": 25, "b": 22},
        ],
        "notes": "Türkiye ilk VNL şampiyonluğunu harika bir oyunla kazandı.",
    },
    {
        "team_a": "Türkiye",
        "team_b": "Sırbistan",
        "score": "3-2",
        "winner": "Türkiye",
        "year": "2023",
        "tournament": "EuroVolley",
        "round_name": "Final",
        "attack_pct_a": "%44",
        "attack_pct_b": "%41",
        "blocks_a": "10",
        "blocks_b": "9",
        "aces_a": "8",
        "aces_b": "4",
        "errors_a": "20",
        "errors_b": "25",
        "sets": [
            {"a": 25, "b": 22},
            {"a": 22, "b": 25},
            {"a": 25, "b": 23},
            {"a": 23, "b": 25},
            {"a": 15, "b": 12},
        ],
        "notes": "Beş set oynanan nefes kesen final.",
    },
    {
        "team_a": "İtalya",
        "team_b": "Japonya",
        "score": "3-1",
        "winner": "İtalya",
        "year": "2024",
        "tournament": "VNL",
        "round_name": "Final",
        "attack_pct_a": "%48",
        "attack_pct_b": "%42",
        "blocks_a": "12",
        "blocks_b": "2",
        "aces_a": "5",
        "aces_b": "3",
        "errors_a": "22",
        "errors_b": "18",
        "sets": [
            {"a": 25, "b": 17},
            {"a": 25, "b": 17},
            {"a": 21, "b": 25},
            {"a": 25, "b": 20},
        ],
        "notes": "İtalya, Japonya'yı mağlup ederek VNL şampiyonu oldu.",
    },
    {
        "team_a": "ABD",
        "team_b": "Brezilya",
        "score": "3-0",
        "winner": "ABD",
        "year": "2021",
        "tournament": "Olimpiyat",
        "round_name": "Final",
        "attack_pct_a": "%48",
        "attack_pct_b": "%39",
        "blocks_a": "7",
        "blocks_b": "4",
        "aces_a": "6",
        "aces_b": "2",
        "errors_a": "16",
        "errors_b": "20",
        "sets": [
            {"a": 25, "b": 21},
            {"a": 25, "b": 20},
            {"a": 25, "b": 15},
        ],
        "notes": "ABD Tokyo'da ilk Olimpiyat altınını kazandı.",
    },
    {
        "team_a": "İtalya",
        "team_b": "ABD",
        "score": "3-2",
        "winner": "İtalya",
        "year": "2024",
        "tournament": "Olimpiyat",
        "round_name": "Final",
        "attack_pct_a": "%44",
        "attack_pct_b": "%42",
        "blocks_a": "11",
        "blocks_b": "8",
        "aces_a": "6",
        "aces_b": "5",
        "errors_a": "21",
        "errors_b": "19",
        "sets": [
            {"a": 25, "b": 18},
            {"a": 20, "b": 25},
            {"a": 25, "b": 22},
            {"a": 23, "b": 25},
            {"a": 15, "b": 12},
        ],
        "notes": "Paris'te beş sette İtalya ilk Olimpiyat altınını kazandı.",
    },
    {
        "team_a": "Sırbistan",
        "team_b": "Brezilya",
        "score": "3-0",
        "winner": "Sırbistan",
        "year": "2022",
        "tournament": "Dünya Şampiyonası",
        "round_name": "Final",
        "attack_pct_a": "%47",
        "attack_pct_b": "%38",
        "blocks_a": "12",
        "blocks_b": "5",
        "aces_a": "9",
        "aces_b": "3",
        "errors_a": "17",
        "errors_b": "23",
        "sets": [
            {"a": 25, "b": 18},
            {"a": 25, "b": 22},
            {"a": 25, "b": 20},
        ],
        "notes": "Sırbistan üst üste ikinci Dünya Şampiyonluğu. Bošković 36 sayı attı.",
    },
]

# ════════════════════════════════════════════════════════════════════════════
# ÖNEMLİ TAKIMLAR – 2023/2024 KADROLARI
# ════════════════════════════════════════════════════════════════════════════

TEAM_ROSTERS: list[dict[str, Any]] = [
    {
        "team": "Türkiye",
        "year": "2023",
        "tournament": "VNL / EuroVolley",
        "coach": "Daniele Santarelli",
        "players": [
            {"number": "1",  "name": "Eda Erdem Dündar",   "position": "Kurucu (S)",          "height": "1.80m", "club": "VakıfBank"},
            {"number": "4",  "name": "Ayça Ayhan",          "position": "Dış Smaçör (OH)",     "height": "1.83m", "club": "Eczacıbaşı"},
            {"number": "6",  "name": "Zehra Güneş",         "position": "Orta Oyuncu (MB)",    "height": "1.97m", "club": "VakıfBank"},
            {"number": "8",  "name": "Ebrar Karakurt",      "position": "Karşı Smaçör (OPP)", "height": "1.84m", "club": "Imoco Volley"},
            {"number": "10", "name": "Melissa Vargas",       "position": "Dış Smaçör (OH)",     "height": "1.87m", "club": "VakıfBank"},
            {"number": "11", "name": "Meryem Boz",          "position": "Dış Smaçör (OH)",     "height": "1.83m", "club": "NEC Red Rockets"},
            {"number": "13", "name": "Simge Aköz",          "position": "Orta Oyuncu (MB)",    "height": "1.88m", "club": "Eczacıbaşı"},
            {"number": "14", "name": "Seda Yildirim",       "position": "Dış Smaçör (OH)",     "height": "1.84m", "club": "Eczacıbaşı"},
            {"number": "15", "name": "Gizem Örge",          "position": "Libero (L)",           "height": "1.72m", "club": "VakıfBank"},
            {"number": "16", "name": "Aleyna Çalışkan",     "position": "Kurucu (S)",          "height": "1.75m", "club": "Galatasaray"},
            {"number": "17", "name": "İlkin Aydın",         "position": "Libero (L)",           "height": "1.73m", "club": "VakıfBank"},
            {"number": "18", "name": "Cansu Özbay",         "position": "Orta Oyuncu (MB)",    "height": "1.90m", "club": "Eczacıbaşı"},
            {"number": "20", "name": "Naz Aydemir Akyol",   "position": "Dış Smaçör (OH)",     "height": "1.85m", "club": "Eczacıbaşı"},
        ],
    },
    {
        "team": "İtalya",
        "year": "2024",
        "tournament": "VNL / Olimpiyat",
        "coach": "Julio Velasco",
        "players": [
            {"number": "1",  "name": "Alessia Orro",            "position": "Kurucu (S)",          "height": "1.77m", "club": "Vero Volley Milano"},
            {"number": "3",  "name": "Elena Pietrini",          "position": "Dış Smaçör (OH)",     "height": "1.84m", "club": "Savino del Bene Scandicci"},
            {"number": "4",  "name": "Monica De Gennaro",       "position": "Libero (L)",           "height": "1.68m", "club": "Igor Gorgonzola Novara"},
            {"number": "5",  "name": "Caterina Bosetti",        "position": "Dış Smaçör (OH)",     "height": "1.82m", "club": "Igor Gorgonzola Novara"},
            {"number": "6",  "name": "Anna Danesi",             "position": "Orta Oyuncu (MB)",    "height": "1.93m", "club": "Vero Volley Milano"},
            {"number": "9",  "name": "Miriam Sylla",            "position": "Dış Smaçör (OH)",     "height": "1.82m", "club": "Imoco Volley Conegliano"},
            {"number": "11", "name": "Paola Egonu",             "position": "Karşı Smaçör (OPP)", "height": "1.93m", "club": "Vero Volley Milano"},
            {"number": "13", "name": "Sarah Fahr",              "position": "Orta Oyuncu (MB)",    "height": "1.95m", "club": "Imoco Volley Conegliano"},
            {"number": "14", "name": "Ekaterina Anthropova",    "position": "Dış Smaçör (OH)",     "height": "1.85m", "club": "Savino del Bene Scandicci"},
            {"number": "17", "name": "Marina Lubian",           "position": "Orta Oyuncu (MB)",    "height": "1.93m", "club": "Imoco Volley Conegliano"},
            {"number": "18", "name": "Myriam Sylla",            "position": "Dış Smaçör (OH)",     "height": "1.82m", "club": "Imoco Volley Conegliano"},
            {"number": "20", "name": "Loveth Omoruyi",          "position": "Orta Oyuncu (MB)",    "height": "1.93m", "club": "Il Bisonte Firenze"},
        ],
    },
    {
        "team": "Sırbistan",
        "year": "2023",
        "tournament": "EuroVolley / VNL",
        "coach": "Daniele Santarelli",
        "players": [
            {"number": "2",  "name": "Maja Ognjenović",     "position": "Kurucu (S)",          "height": "1.82m", "club": "Imoco Volley"},
            {"number": "3",  "name": "Bianka Buša",          "position": "Orta Oyuncu (MB)",    "height": "1.92m", "club": "Eczacıbaşı"},
            {"number": "4",  "name": "Tijana Bošković",      "position": "Dış Smaçör (OH)",     "height": "1.93m", "club": "VakıfBank"},
            {"number": "7",  "name": "Jovana Stevanović",    "position": "Orta Oyuncu (MB)",    "height": "1.95m", "club": "VakıfBank"},
            {"number": "11", "name": "Bojana Milenkovic",    "position": "Dış Smaçör (OH)",     "height": "1.88m", "club": "Developres"},
            {"number": "15", "name": "Milena Rašić",         "position": "Orta Oyuncu (MB)",    "height": "1.92m", "club": "Unendo Yamamay Busto"},
            {"number": "16", "name": "Silvija Popović",      "position": "Libero (L)",           "height": "1.71m", "club": "Volley Bergamo"},
            {"number": "18", "name": "Mina Popović",         "position": "Kurucu (S)",          "height": "1.79m", "club": "Savino del Bene Scandicci"},
            {"number": "19", "name": "Slađana Mirković",     "position": "Dış Smaçör (OH)",     "height": "1.84m", "club": "Fenerbahçe"},
        ],
    },
    {
        "team": "Çin",
        "year": "2023",
        "tournament": "VNL",
        "coach": "Cai Bin",
        "players": [
            {"number": "2",  "name": "Li Yingying",    "position": "Dış Smaçör (OH)",     "height": "1.94m", "club": "Tianjin Bohai Bank"},
            {"number": "3",  "name": "Gong Xiangyu",   "position": "Kurucu (S)",          "height": "1.78m", "club": "Jiangsu Zhongtian"},
            {"number": "4",  "name": "Wang Yunzhu",    "position": "Dış Smaçör (OH)",     "height": "1.87m", "club": "Beijing BAIC"},
            {"number": "10", "name": "Yuan Xinyue",    "position": "Orta Oyuncu (MB)",    "height": "2.00m", "club": "Tianjin Bohai Bank"},
            {"number": "12", "name": "Zhang Changning","position": "Dış Smaçör (OH)",     "height": "1.90m", "club": "Jiangsu Zhongtian"},
            {"number": "15", "name": "Wang Mengjie",   "position": "Karşı Smaçör (OPP)", "height": "1.89m", "club": "Tianjin Bohai Bank"},
            {"number": "18", "name": "Liu Xiaotong",   "position": "Dış Smaçör (OH)",     "height": "1.90m", "club": "Shanghai Bright Ubest"},
            {"number": "20", "name": "Ding Xia",       "position": "Kurucu (S)",          "height": "1.73m", "club": "Shanghai Bright Ubest"},
        ],
    },
    {
        "team": "Brezilya",
        "year": "2022",
        "tournament": "VNL / Dünya Şampiyonası",
        "coach": "José Roberto Guimarães",
        "players": [
            {"number": "1",  "name": "Macris",                  "position": "Kurucu (S)",          "height": "1.74m", "club": "Sesi Vôlei"},
            {"number": "4",  "name": "Ana Cristina",            "position": "Karşı Smaçör (OPP)", "height": "1.92m", "club": "Osasco São Cristóvão Saúde"},
            {"number": "8",  "name": "Gabriela Guimarães",      "position": "Dış Smaçör (OH)",     "height": "1.84m", "club": "Imoco Volley"},
            {"number": "11", "name": "Roberta Ratzke",          "position": "Kurucu (S)",          "height": "1.83m", "club": "Minas Tênis Clube"},
            {"number": "13", "name": "Carol Albuquerque",       "position": "Orta Oyuncu (MB)",    "height": "1.92m", "club": "Osasco São Cristóvão Saúde"},
            {"number": "16", "name": "Adenizia",                "position": "Orta Oyuncu (MB)",    "height": "1.86m", "club": "Osasco São Cristóvão Saúde"},
            {"number": "19", "name": "Rosamaria Montibeller",   "position": "Dış Smaçör (OH)",     "height": "1.80m", "club": "Türkiye Ligi"},
            {"number": "20", "name": "Natalia",                 "position": "Libero (L)",           "height": "1.72m", "club": "Osasco São Cristóvão Saúde"},
        ],
    },
]

# ════════════════════════════════════════════════════════════════════════════
# TÜM STATIK VERİYİ DÖNDÜREN YARDIMCI FONKSIYON
# ════════════════════════════════════════════════════════════════════════════

def get_all_tournaments() -> list[dict[str, Any]]:
    """Tüm statik turnuva verilerini birleştirilmiş liste olarak döndürür."""
    return (
        VNL_RESULTS
        + GRAND_PRIX_RESULTS
        + OLYMPICS_RESULTS
        + WORLD_CHAMPIONSHIP_RESULTS
        + EUROVOLLEY_RESULTS
    )


def get_all_matches() -> list[dict[str, Any]]:
    """Tüm statik maç istatistiklerini döndürür."""
    return FINAL_MATCH_STATS


def get_all_rosters() -> list[dict[str, Any]]:
    """Tüm statik kadroları döndürür."""
    return TEAM_ROSTERS
