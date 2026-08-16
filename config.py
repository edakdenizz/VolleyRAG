"""
Voleybol RAG Scraper - Merkezi Konfigürasyon Dosyası
Tüm URL'ler, takımlar, turnuvalar ve sistem ayarları burada yönetilir.
"""

import os

# ────────────────────────────────────────────────────────────────────────────
# PROJE YOLLARI
# ────────────────────────────────────────────────────────────────────────────
BASE_DIR      = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR    = os.path.join(BASE_DIR, "data", "markdown")
RAW_DATA_DIR  = os.path.join(BASE_DIR, "data", "raw")
LOGS_DIR      = os.path.join(BASE_DIR, "logs")

# ────────────────────────────────────────────────────────────────────────────
# ZAMAN ARALIĞI
# ────────────────────────────────────────────────────────────────────────────
START_YEAR = 2014
END_YEAR   = 2024

# ────────────────────────────────────────────────────────────────────────────
# TAKİP EDİLEN TAKIMLAR
# ────────────────────────────────────────────────────────────────────────────
TRACKED_TEAMS = [
    "Turkey", "Italy", "Serbia", "China", "Brazil",
    "USA", "Poland", "Japan", "Netherlands", "Germany",
    "South Korea", "Dominican Republic",
]

# ────────────────────────────────────────────────────────────────────────────
# TURNUVA TANIMLARI
# ────────────────────────────────────────────────────────────────────────────
TOURNAMENTS = {
    # Milletler Ligi / Dünya Grand Prix
    "VNL": {
        "full_name": "FIVB Kadınlar Voleybol Milletler Ligi (VNL)",
        "category": "Milletler Ligi",
        "years": list(range(2018, 2025)),  # VNL 2018'den itibaren
    },
    "WGPRIX": {
        "full_name": "FIVB Kadınlar Dünya Grand Prix",
        "category": "Milletler Ligi",
        "years": list(range(2014, 2018)),  # Önceki format
    },
    # Olimpiyatlar
    "Olympics": {
        "full_name": "Olimpiyat Oyunları Kadınlar Voleybol",
        "category": "Olimpiyat",
        "years": [2016, 2020, 2024],  # Tokyo 2020 aslında 2021'de oynandı
    },
    # Dünya Şampiyonası
    "WorldChamp": {
        "full_name": "FIVB Kadınlar Dünya Şampiyonası",
        "category": "Dünya Şampiyonası",
        "years": [2014, 2018, 2022],
    },
    # Avrupa Şampiyonası
    "EuroVolley": {
        "full_name": "CEV EuroVolley Kadınlar",
        "category": "Avrupa Şampiyonası",
        "years": [2015, 2017, 2019, 2021, 2023],
    },
}

# ────────────────────────────────────────────────────────────────────────────
# VERİ KAYNAKLARI (Gerçek siteler ve yedek statik veri)
# ────────────────────────────────────────────────────────────────────────────
DATA_SOURCES = {
    "volleybox": {
        "base_url": "https://www.volleybox.net",
        "women_vnl": "https://www.volleybox.net/women-nations-league/competition/",
        "women_euro": "https://www.volleybox.net/women-euro-championship/competition/",
        "women_olympics": "https://www.volleybox.net/women-olympic/competition/",
        "team_roster": "https://www.volleybox.net/{team}/players/",
    },
    "cev": {
        "base_url": "https://www.cev.eu",
        "eurovolley": "https://www.cev.eu/Competition/Competition-Detail/?cID=",
    },
    "fivb": {
        "base_url": "https://en.volleyballworld.com",
        "vnl": "https://en.volleyballworld.com/volleyball/competitions/volleyball-nations-league/",
        "world_champ": "https://en.volleyballworld.com/volleyball/competitions/world-championship/",
    },
}

# ────────────────────────────────────────────────────────────────────────────
# HTTP AYARLARI
# ────────────────────────────────────────────────────────────────────────────
REQUEST_TIMEOUT   = 20       # saniye
REQUEST_DELAY_MIN = 1.5      # istekler arası minimum bekleme (saniye)
REQUEST_DELAY_MAX = 3.5      # istekler arası maksimum bekleme (saniye)
MAX_RETRIES       = 3
PLAYWRIGHT_WAIT   = 3000     # ms - JavaScript yüklenme bekleme süresi

HTTP_HEADERS = {
    "Accept":          "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9,tr;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection":      "keep-alive",
    "DNT":             "1",
}

# ────────────────────────────────────────────────────────────────────────────
# MARKDOWN ŞABLON AYARLARI
# ────────────────────────────────────────────────────────────────────────────
MARKDOWN_CATEGORIES = {
    "tournament": "Turnuva",
    "match":      "Karşılaşma",
    "roster":     "Kadro",
    "player":     "Oyuncu",
}
