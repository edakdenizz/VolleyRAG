"""
scraper.py – Ana orkestrasyon katmanı.

Bu modül tüm veri akışını yönetir:
  1. fetch_tournament_data()  → Turnuva verisi çek
  2. fetch_match_data()       → Maç istatistiği çek
  3. fetch_roster_data()      → Kadro verisi çek
  4. format_to_markdown()     → Veriyi Markdown'a dönüştür
  5. save_file()              → Dosyayı kaydet

Strateji:
  - Önce canlı web'den çekmeyi dene (fetch_page).
  - Başarısız olursa veya Cloudflare/bot koruması varsa,
    doğrulanmış statik veritabanına (static_data) geç.
"""

import logging
from typing import Any, Optional

import requests

from config import DATA_SOURCES, TRACKED_TEAMS
from fetcher import fetch_page, _build_session
from parsers import parse_tournament_page, parse_match_stats_page, parse_roster_page
from formatter import (
    format_tournament_to_markdown,
    format_match_to_markdown,
    format_roster_to_markdown,
)
from file_manager import save_markdown, save_raw_json, build_filename
import static_data as sd

logger = logging.getLogger(__name__)

# Ortak HTTP oturumu (bağlantı havuzu)
_session = _build_session()


# ════════════════════════════════════════════════════════════════════════════
# 1. TURNUVA VERİSİ ÇEKME
# ════════════════════════════════════════════════════════════════════════════

def fetch_tournament_data(
    url: str,
    meta: dict[str, Any],
    use_static_fallback: bool = True,
) -> Optional[dict[str, Any]]:
    """
    Turnuva sonuç/ödül sayfasını çeker ve yapılandırılmış dict döndürür.

    Args:
        url:                 Kaynak URL (Volleybox/VolleyballWorld).
        meta:                Ek meta bilgi (year, tournament_name, category…).
        use_static_fallback: True ise scraping başarısız olursa statik veri kullanılır.

    Returns:
        Yapılandırılmış turnuva sözlüğü veya None.
    """
    logger.info(f"[Turnuva] Çekiliyor → {url}")

    try:
        soup = fetch_page(url, session=_session)
        if soup is not None:
            data = parse_tournament_page(soup, meta)
            # En az şampiyon bilgisi yoksa statik'e geç
            if not data.get("champion") or data["champion"] == "N/A":
                raise ValueError("Şampiyon bilgisi çekilemedi, statik veriye geçiliyor.")
            logger.info(f"[Turnuva] ✅ Canlı veri başarılı: {data.get('tournament_name')}")
            return data
    except Exception as exc:
        logger.warning(f"[Turnuva] Canlı çekim başarısız ({url}): {exc}")

    if use_static_fallback:
        logger.info("[Turnuva] Statik veritabanına geçiliyor…")
        return _find_static_tournament(meta)

    return None


def _find_static_tournament(meta: dict) -> Optional[dict]:
    """meta bilgisiyle eşleşen statik turnuva kaydını bulur."""
    year     = str(meta.get("year", ""))
    category = meta.get("category", "")

    for record in sd.get_all_tournaments():
        if str(record.get("year")) == year and (
            category.lower() in record.get("category", "").lower()
            or record.get("category", "").lower() in category.lower()
        ):
            logger.info(f"[Statik] Eşleşme bulundu: {record.get('tournament_name')}")
            return record

    logger.warning(f"[Statik] Eşleşme bulunamadı: year={year}, category={category}")
    return None


# ════════════════════════════════════════════════════════════════════════════
# 2. MAÇ İSTATİSTİĞİ ÇEKME
# ════════════════════════════════════════════════════════════════════════════

def fetch_match_data(
    url: str,
    meta: dict[str, Any],
    use_static_fallback: bool = True,
) -> Optional[dict[str, Any]]:
    """
    Tek bir maç istatistik sayfasını çeker.

    Args:
        url:                 Maç detay sayfası URL'si.
        meta:                team_a, team_b, year, tournament, round_name içeren meta.
        use_static_fallback: True ise statik veri kullanılır.

    Returns:
        Yapılandırılmış maç sözlüğü veya None.
    """
    logger.info(f"[Maç] Çekiliyor → {url}")

    try:
        # Maç sayfaları genellikle JavaScript gerektirir
        soup = fetch_page(url, dynamic=True, session=_session)
        if soup is not None:
            data = parse_match_stats_page(soup, meta)
            if data.get("attack_pct_a") or data.get("blocks_a"):
                logger.info(f"[Maç] ✅ Canlı veri başarılı: {meta.get('team_a')} vs {meta.get('team_b')}")
                return data
            raise ValueError("İstatistik verisi çekilemedi.")
    except Exception as exc:
        logger.warning(f"[Maç] Canlı çekim başarısız ({url}): {exc}")

    if use_static_fallback:
        logger.info("[Maç] Statik veritabanına geçiliyor…")
        return _find_static_match(meta)

    return None


def _find_static_match(meta: dict) -> Optional[dict]:
    """meta bilgisiyle eşleşen statik maç kaydını bulur."""
    team_a     = meta.get("team_a", "").lower()
    team_b     = meta.get("team_b", "").lower()
    year       = str(meta.get("year", ""))
    tournament = meta.get("tournament", "").lower()

    for record in sd.get_all_matches():
        r_a          = record.get("team_a", "").lower()
        r_b          = record.get("team_b", "").lower()
        r_year       = str(record.get("year", ""))
        r_tournament = record.get("tournament", "").lower()

        teams_match = (
            (team_a in r_a or r_a in team_a) and (team_b in r_b or r_b in team_b)
        ) or (
            (team_b in r_a or r_a in team_b) and (team_a in r_b or r_b in team_a)
        )

        if teams_match and r_year == year and (
            tournament in r_tournament or r_tournament in tournament
        ):
            logger.info(f"[Statik] Maç eşleşmesi: {record['team_a']} vs {record['team_b']}")
            return record

    logger.warning(f"[Statik] Maç eşleşmesi bulunamadı: {meta}")
    return None


# ════════════════════════════════════════════════════════════════════════════
# 3. KADRO VERİSİ ÇEKME
# ════════════════════════════════════════════════════════════════════════════

def fetch_roster_data(
    url: str,
    meta: dict[str, Any],
    use_static_fallback: bool = True,
) -> Optional[dict[str, Any]]:
    """
    Takım kadrosu sayfasını çeker.

    Args:
        url:                 Kadro sayfası URL'si.
        meta:                team, year, tournament içeren meta.
        use_static_fallback: True ise statik veri kullanılır.

    Returns:
        Yapılandırılmış kadro sözlüğü veya None.
    """
    logger.info(f"[Kadro] Çekiliyor → {url}")

    try:
        soup = fetch_page(url, dynamic=False, session=_session)
        if soup is not None:
            data = parse_roster_page(soup, meta)
            if data.get("players") and len(data["players"]) >= 6:
                logger.info(f"[Kadro] ✅ Canlı veri başarılı: {meta.get('team')}")
                return data
            raise ValueError("Yeterli oyuncu verisi çekilemedi.")
    except Exception as exc:
        logger.warning(f"[Kadro] Canlı çekim başarısız ({url}): {exc}")

    if use_static_fallback:
        logger.info("[Kadro] Statik veritabanına geçiliyor…")
        return _find_static_roster(meta)

    return None


def _find_static_roster(meta: dict) -> Optional[dict]:
    """meta bilgisiyle eşleşen statik kadro kaydını bulur."""
    team = meta.get("team", "").lower()
    year = str(meta.get("year", ""))

    for record in sd.get_all_rosters():
        r_team = record.get("team", "").lower()
        r_year = str(record.get("year", ""))

        if (team in r_team or r_team in team) and r_year == year:
            logger.info(f"[Statik] Kadro eşleşmesi: {record['team']} ({record['year']})")
            return record

    # Yıl eşleşmezse sadece takım adıyla dene (en yakın)
    for record in sd.get_all_rosters():
        r_team = record.get("team", "").lower()
        if team in r_team or r_team in team:
            logger.info(f"[Statik] Kadro (yıl eşleşmedi, en yakın): {record['team']}")
            return record

    logger.warning(f"[Statik] Kadro bulunamadı: {meta}")
    return None


# ════════════════════════════════════════════════════════════════════════════
# 4. MARKDOWN DÖNÜŞTÜRME (Dispatcher)
# ════════════════════════════════════════════════════════════════════════════

def format_to_markdown(data: dict[str, Any], data_type: str) -> str:
    """
    Veri tipine göre doğru formatlayıcıyı çağırır.

    Args:
        data:      Yapılandırılmış sözlük.
        data_type: 'tournament' | 'match' | 'roster'

    Returns:
        Formatlanmış Markdown metni.

    Raises:
        ValueError: Bilinmeyen data_type değeri.
    """
    dispatch = {
        "tournament": format_tournament_to_markdown,
        "match":      format_match_to_markdown,
        "roster":     format_roster_to_markdown,
    }

    formatter = dispatch.get(data_type)
    if formatter is None:
        raise ValueError(
            f"Bilinmeyen data_type: '{data_type}'. "
            f"Geçerli değerler: {list(dispatch.keys())}"
        )

    return formatter(data)


# ════════════════════════════════════════════════════════════════════════════
# 5. DOSYA KAYDETME
# ════════════════════════════════════════════════════════════════════════════

def save_file(
    content: str,
    data: dict[str, Any],
    data_type: str,
    archive_raw: bool = True,
) -> str:
    """
    Markdown içeriğini ve isteğe bağlı ham JSON'u kaydeder.

    Args:
        content:     Formatlanmış Markdown metni.
        data:        Ham veri sözlüğü (arşiv için).
        data_type:   'tournament' | 'match' | 'roster'
        archive_raw: True ise ham JSON'u da kaydet.

    Returns:
        Kaydedilen Markdown dosyasının yolu.
    """
    year  = str(data.get("year", "unknown"))
    # Veri tipine göre doğru etiket seç
    if data_type == "roster":
        label = data.get("team", "unknown")
    elif data_type == "match":
        label = f"{data.get('team_a', 'takim_a')}_{data.get('team_b', 'takim_b')}_{data.get('tournament', '')}"
    else:
        label = (
            data.get("tournament_name")
            or data.get("title")
            or "bilinmeyen"
        )

    filename = build_filename(data_type, year, label)
    subdir   = f"{data_type}s"  # tournaments/, matches/, rosters/

    filepath = save_markdown(content, filename, subdir=subdir)

    if archive_raw:
        raw_fname = filename.replace(".md", ".json").replace(data_type, f"raw_{data_type}")
        try:
            save_raw_json(data, raw_fname)
        except Exception as exc:
            logger.warning(f"Ham JSON kaydedilemedi: {exc}")

    return filepath


# ════════════════════════════════════════════════════════════════════════════
# YARDIMCI: Tüm statik veriyi tek seferde işle
# ════════════════════════════════════════════════════════════════════════════

def process_all_static_data() -> dict[str, int]:
    """
    Tüm statik veritabanını işleyip Markdown dosyalarına dönüştürür.
    Web scraping gerekmez; tamamen yerel çalışır.

    Returns:
        {'tournaments': N, 'matches': M, 'rosters': R} biçiminde özet.
    """
    counts = {"tournaments": 0, "matches": 0, "rosters": 0}

    # Turnuvalar
    for record in sd.get_all_tournaments():
        try:
            md = format_to_markdown(record, "tournament")
            save_file(md, record, "tournament")
            counts["tournaments"] += 1
        except Exception as exc:
            logger.error(f"Turnuva işleme hatası ({record.get('year')}): {exc}", exc_info=True)

    # Maçlar
    for record in sd.get_all_matches():
        try:
            md = format_to_markdown(record, "match")
            save_file(md, record, "match")
            counts["matches"] += 1
        except Exception as exc:
            logger.error(f"Maç işleme hatası ({record.get('team_a')} vs {record.get('team_b')}): {exc}", exc_info=True)

    # Kadrolar
    for record in sd.get_all_rosters():
        try:
            md = format_to_markdown(record, "roster")
            save_file(md, record, "roster")
            counts["rosters"] += 1
        except Exception as exc:
            logger.error(f"Kadro işleme hatası ({record.get('team')}): {exc}", exc_info=True)

    return counts
