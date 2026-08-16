"""
parsers.py – Çekilen HTML'den yapılandırılmış veri çıkarma katmanı.

Her parse fonksiyonu bir BeautifulSoup nesnesi alır ve
tip-güvenli bir sözlük (dict) döndürür.

Not: Web siteleri yapılarını değiştirdiğinde buradaki seçicileri
     güncellemek yeterlidir; sistem geri kalanı etkilenmez.
"""

import logging
import re
from typing import Any, Optional
from bs4 import BeautifulSoup, Tag

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════
# YARDIMCI FONKSİYONLAR
# ═══════════════════════════════════════════════════════════════════════════

def _text(tag: Optional[Tag], default: str = "N/A") -> str:
    """Tag varsa temiz metin döndürür, yoksa varsayılan değeri."""
    if tag is None:
        return default
    return " ".join(tag.get_text(separator=" ").split()).strip() or default


def _find_by_keywords(soup: BeautifulSoup, keywords: list[str]) -> Optional[str]:
    """Sayfada belirtilen anahtar kelimeleri içeren ilk metni bulur."""
    for kw in keywords:
        tag = soup.find(string=re.compile(kw, re.IGNORECASE))
        if tag:
            parent = tag.find_parent()
            if parent:
                return _text(parent)
    return None


def _clean_percentage(value: str) -> str:
    """'44%' veya '0.44' → '%44' formatına dönüştürür."""
    value = value.strip()
    try:
        num = float(value.replace("%", "").replace(",", "."))
        if num <= 1.0:
            num *= 100
        return f"%{num:.0f}"
    except ValueError:
        return value


# ═══════════════════════════════════════════════════════════════════════════
# TURNUVA VERİSİ AYIRICI
# ═══════════════════════════════════════════════════════════════════════════

def parse_tournament_page(soup: BeautifulSoup, meta: dict) -> dict[str, Any]:
    """
    Turnuva genel sonuç sayfasını ayrıştırır.

    Beklenen çıktı anahtarları:
      - title, year, champion, runner_up, third_place
      - dream_team (dict: pozisyon → oyuncu adı/takım)
      - mvp, top_scorers, best_setters, best_liberos
      - best_opposite, best_middle_blockers, best_outside_hitters
    """
    data: dict[str, Any] = {**meta}
    data.setdefault("title", _text(soup.find("h1")))

    # ── Sıralama / Ödül Tablosu ──────────────────────────────────────────
    _parse_final_ranking(soup, data)
    _parse_awards_section(soup, data)

    return data


def _parse_final_ranking(soup: BeautifulSoup, data: dict) -> None:
    """Final sıralamayı (1., 2., 3.) çeker."""
    ranking_keywords = [
        "final ranking", "final standings", "medal", "classification",
        "champion", "1st place",
    ]

    # Volleybox yapısı: <div class="ranking"> veya <table class="results">
    ranking_div = (
        soup.find("div", class_=re.compile(r"rank|standing|medal", re.I))
        or soup.find("table", class_=re.compile(r"rank|result|final", re.I))
    )

    if ranking_div:
        rows = ranking_div.find_all("tr") or ranking_div.find_all("li")
        positions = ["champion", "runner_up", "third_place"]
        for i, row in enumerate(rows[:3]):
            team_tag = row.find("a") or row.find("span", class_=re.compile(r"team|name", re.I))
            if team_tag and i < len(positions):
                data[positions[i]] = _text(team_tag)

    # Alternatif: başlıktan tahmini çıkarım
    if "champion" not in data:
        title = data.get("title", "")
        champion_match = re.search(r"Şampiyon[u]?:?\s*([A-Za-zÇçĞğİıÖöŞşÜü\s]+)", title)
        if champion_match:
            data["champion"] = champion_match.group(1).strip()

    logger.debug(f"Sıralama: {data.get('champion')} > {data.get('runner_up')} > {data.get('third_place')}")


def _parse_awards_section(soup: BeautifulSoup, data: dict) -> None:
    """Rüya Takım ve bireysel ödülleri çeker."""
    award_patterns = {
        "mvp":                  [r"MVP", r"Most Valuable", r"En Değerli"],
        "best_outside_hitter1": [r"Best Outside Spiker", r"Best Wing Spiker", r"En İyi Smaçör"],
        "best_outside_hitter2": [r"Best Outside Spiker 2", r"Wing Spiker 2"],
        "best_opposite":        [r"Best Opposite", r"En İyi Karşı Smaçör"],
        "best_setter":          [r"Best Setter", r"En İyi Kurucu"],
        "best_middle_blocker1": [r"Best Middle Blocker", r"En İyi Orta"],
        "best_middle_blocker2": [r"Best Middle Blocker 2"],
        "best_libero":          [r"Best Libero", r"En İyi Libero"],
    }

    dream_team: dict[str, str] = {}

    for key, patterns in award_patterns.items():
        for pattern in patterns:
            # Önce ödül başlığını bul, ardından yanındaki oyuncu adını çek
            tag = soup.find(string=re.compile(pattern, re.I))
            if tag:
                parent = tag.find_parent()
                if parent:
                    # Aynı satır/hücredeki bir sonraki element genellikle oyuncu adıdır
                    sibling = parent.find_next_sibling() or parent.parent
                    player_tag = sibling.find("a") if sibling else None
                    if player_tag:
                        dream_team[key] = _text(player_tag)
                    else:
                        # Doğrudan parent metninden çıkar
                        full_text = _text(parent)
                        # "MVP: Melissa Vargas (Turkey)" → "Melissa Vargas (Turkey)"
                        cleaned = re.sub("|".join(patterns), "", full_text, flags=re.I).strip(": ")
                        if cleaned:
                            dream_team[key] = cleaned
                break

    data["dream_team"] = dream_team
    logger.debug(f"Rüya Takım: {dream_team}")


# ═══════════════════════════════════════════════════════════════════════════
# MAÇ İSTATİSTİĞİ AYIRICI
# ═══════════════════════════════════════════════════════════════════════════

def parse_match_stats_page(soup: BeautifulSoup, meta: dict) -> dict[str, Any]:
    """
    Tek bir maç istatistik sayfasını ayrıştırır.

    Beklenen çıktı anahtarları:
      - team_a, team_b, score, winner
      - attack_pct_a, attack_pct_b
      - blocks_a, blocks_b
      - aces_a, aces_b
      - errors_a, errors_b
      - digs_a, digs_b
    """
    data: dict[str, Any] = {**meta}

    # Takım adlarını çek
    team_tags = soup.find_all(class_=re.compile(r"team[\-_]?name|club[\-_]?name", re.I))
    if len(team_tags) >= 2:
        data.setdefault("team_a", _text(team_tags[0]))
        data.setdefault("team_b", _text(team_tags[1]))

    # Skoru çek
    score_tag = soup.find(class_=re.compile(r"score|result|set[\-_]?score", re.I))
    if score_tag:
        data["score"] = _text(score_tag)

    # İstatistik tablosunu ara
    stat_table = soup.find("table", class_=re.compile(r"stat|detail|comparison", re.I))
    if stat_table:
        _parse_stat_table(stat_table, data)
    else:
        # Alternatif: div bazlı yapı (Volleyballworld.com gibi)
        _parse_stat_divs(soup, data)

    return data


def _parse_stat_table(table: Tag, data: dict) -> None:
    """Tablo yapısından istatistik çeker."""
    stat_map = {
        "attack": ["attack", "spike", "hücum", "smash"],
        "blocks":  ["block", "blok"],
        "aces":    ["ace", "service ace", "servis ace"],
        "errors":  ["error", "hata"],
        "digs":    ["dig", "reception", "kabul"],
    }

    rows = table.find_all("tr")
    for row in rows:
        cells = row.find_all(["td", "th"])
        if len(cells) < 3:
            continue

        label = _text(cells[0]).lower()
        val_a = _text(cells[1])
        val_b = _text(cells[2]) if len(cells) > 2 else "N/A"

        for stat_key, keywords in stat_map.items():
            if any(kw in label for kw in keywords):
                if stat_key == "attack":
                    data["attack_pct_a"] = _clean_percentage(val_a)
                    data["attack_pct_b"] = _clean_percentage(val_b)
                else:
                    data[f"{stat_key}_a"] = val_a
                    data[f"{stat_key}_b"] = val_b
                break

    logger.debug(f"Stat tablosu ayrıştırıldı: {data}")


def _parse_stat_divs(soup: BeautifulSoup, data: dict) -> None:
    """Div bazlı istatistik bloklarını çeker (VolleyballWorld yapısı)."""
    stat_blocks = soup.find_all("div", class_=re.compile(r"statistic|stat[\-_]block|detail", re.I))
    for block in stat_blocks:
        label_tag = block.find(class_=re.compile(r"label|name|title", re.I))
        value_tags = block.find_all(class_=re.compile(r"value|number|count", re.I))

        if not label_tag or len(value_tags) < 2:
            continue

        label = _text(label_tag).lower()
        val_a = _text(value_tags[0])
        val_b = _text(value_tags[1])

        if "attack" in label or "spike" in label:
            data["attack_pct_a"] = _clean_percentage(val_a)
            data["attack_pct_b"] = _clean_percentage(val_b)
        elif "block" in label:
            data["blocks_a"] = val_a
            data["blocks_b"] = val_b
        elif "ace" in label:
            data["aces_a"] = val_a
            data["aces_b"] = val_b
        elif "error" in label:
            data["errors_a"] = val_a
            data["errors_b"] = val_b


# ═══════════════════════════════════════════════════════════════════════════
# KADRO AYIRICI
# ═══════════════════════════════════════════════════════════════════════════

def parse_roster_page(soup: BeautifulSoup, meta: dict) -> dict[str, Any]:
    """
    Takım kadro sayfasını ayrıştırır.

    Beklenen çıktı anahtarları:
      - team, year, coach
      - players: list[dict] her biri {number, name, position, height, club}
    """
    data: dict[str, Any] = {**meta}
    players: list[dict] = []

    # Antrenörü bul
    coach_tag = soup.find(string=re.compile(r"coach|head coach|baş antrenör", re.I))
    if coach_tag:
        coach_parent = coach_tag.find_parent()
        if coach_parent:
            data["coach"] = _text(coach_parent).replace("Coach", "").replace("Head Coach", "").strip(": ")

    # Oyuncu listesi - tablo yapısı
    player_table = soup.find("table", class_=re.compile(r"player|roster|squad", re.I))
    if player_table:
        rows = player_table.find_all("tr")[1:]  # başlık satırını atla
        for row in rows:
            cells = row.find_all("td")
            if len(cells) >= 3:
                player = _extract_player_from_cells(cells)
                if player.get("name"):
                    players.append(player)

    # Alternatif: Kart bazlı yapı (Volleybox)
    if not players:
        player_cards = soup.find_all(
            class_=re.compile(r"player[\-_]card|athlete[\-_]item|squad[\-_]member", re.I)
        )
        for card in player_cards:
            player = _extract_player_from_card(card)
            if player.get("name"):
                players.append(player)

    data["players"] = players
    logger.info(f"Kadro: {len(players)} oyuncu çekildi → {data.get('team')}")
    return data


def _extract_player_from_cells(cells: list[Tag]) -> dict:
    """Tablo hücrelerinden oyuncu bilgisi çeker."""
    position_map = {
        "OH": "Dış Smaçör (OH)", "OPP": "Karşı Smaçör (OPP)",
        "MB": "Orta Oyuncu (MB)", "S": "Kurucu (S)",
        "L": "Libero (L)", "DS": "Savunma Uzmanı (DS)",
        "outside": "Dış Smaçör (OH)", "middle": "Orta Oyuncu (MB)",
        "setter": "Kurucu (S)", "libero": "Libero (L)",
        "opposite": "Karşı Smaçör (OPP)",
    }

    def map_pos(raw: str) -> str:
        raw_lower = raw.lower().strip()
        for key, val in position_map.items():
            if key in raw_lower:
                return val
        return raw or "N/A"

    result = {"number": "N/A", "name": "N/A", "position": "N/A", "height": "N/A", "club": "N/A"}

    # Hücre sayısına göre sütun tahmini (en yaygın düzen: # | Ad | Pozisyon | Boy | Kulüp)
    if len(cells) >= 4:
        result["number"]   = _text(cells[0])
        result["name"]     = _text(cells[1].find("a") or cells[1])
        result["position"] = map_pos(_text(cells[2]))
        result["height"]   = _text(cells[3])
    elif len(cells) == 3:
        result["name"]     = _text(cells[0].find("a") or cells[0])
        result["position"] = map_pos(_text(cells[1]))
        result["height"]   = _text(cells[2])

    if len(cells) >= 5:
        result["club"] = _text(cells[4].find("a") or cells[4])

    return result


def _extract_player_from_card(card: Tag) -> dict:
    """Kart (div) yapısından oyuncu bilgisi çeker."""
    name_tag = card.find(class_=re.compile(r"name|player[\-_]name|athlete[\-_]name", re.I))
    pos_tag  = card.find(class_=re.compile(r"position|role|pos", re.I))
    num_tag  = card.find(class_=re.compile(r"number|jersey|shirt", re.I))
    ht_tag   = card.find(class_=re.compile(r"height|tall", re.I))

    return {
        "number":   _text(num_tag),
        "name":     _text(name_tag),
        "position": _text(pos_tag),
        "height":   _text(ht_tag),
        "club":     "N/A",
    }
