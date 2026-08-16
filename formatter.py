"""
formatter.py – Yapılandırılmış veriyi RAG-optimize edilmiş Markdown'a dönüştürür.

KRİTİK KURAL: Üretilen Markdown, LLM chunk mantığına uygun olmalıdır.
  - Her dosya TEK bir bilgi birimi içerir (tek turnuva / tek maç / tek kadro).
  - Metadata etiketleri köşeli parantez içinde, başlığın hemen altında yer alır.
  - Başlık hiyerarşisi (H1 > H2 > H3) tutarlı biçimde kullanılır.
  - Boş veriler "N/A" yerine bölüm dışarıda bırakılarak temiz tutulur.
"""

import logging
from datetime import datetime
from typing import Any

logger = logging.getLogger(__name__)


# ════════════════════════════════════════════════════════════════════════════
# YARDIMCI
# ════════════════════════════════════════════════════════════════════════════

def _na(value: Any, default: str = "N/A") -> str:
    """Boş veya None değerleri için varsayılan metin döndürür."""
    if value is None or str(value).strip() in ("", "N/A", "n/a", "-"):
        return default
    return str(value).strip()


def _metadata_line(**kwargs) -> str:
    """
    Köşeli parantezli metadata satırı üretir.
    Örnek: [Kategori: Turnuva] [Yıl: 2023] [Şampiyon: Türkiye]
    """
    parts = [f"[{key}: {val}]" for key, val in kwargs.items() if val and val != "N/A"]
    return " ".join(parts)


def _generation_footer() -> str:
    """Dosya sonuna eklenen üretim damgası."""
    ts = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    return f"\n\n---\n*Bu dosya otomatik olarak üretilmiştir. Kaynak: Volleybox / FIVB / CEV. Üretim zamanı: {ts} UTC*\n"


# ════════════════════════════════════════════════════════════════════════════
# TURNUVA FORMATLAYICI
# ════════════════════════════════════════════════════════════════════════════

def format_tournament_to_markdown(data: dict[str, Any]) -> str:
    """
    Turnuva verisini RAG-optimize Markdown'a dönüştürür.

    Giriş sözlüğü beklenen anahtarlar:
      year, tournament_name, champion, runner_up, third_place,
      dream_team (dict), mvp, best_setter, best_libero, vb.

    Döndürür:
      Formatlanmış Markdown metni (str).
    """
    year        = _na(data.get("year"))
    name        = _na(data.get("tournament_name", data.get("title", "Voleybol Turnuvası")))
    champion    = _na(data.get("champion"))
    runner_up   = _na(data.get("runner_up"))
    third_place = _na(data.get("third_place"))
    category    = _na(data.get("category", "Turnuva"))

    lines: list[str] = []

    # ── H1: Başlık ────────────────────────────────────────────────────────
    lines.append(f"# {year} {name}")

    # ── Metadata satırı ───────────────────────────────────────────────────
    meta = _metadata_line(
        Kategori=category,
        Yıl=year,
        Şampiyon=champion if champion != "N/A" else None,
        İkinci=runner_up if runner_up != "N/A" else None,
        Üçüncü=third_place if third_place != "N/A" else None,
    )
    lines.append(meta)
    lines.append("")

    # ── H2: Final Sıralaması ──────────────────────────────────────────────
    if any(v != "N/A" for v in [champion, runner_up, third_place]):
        lines.append("## Final Sıralaması")
        if champion != "N/A":
            lines.append(f"- 🥇 **1. {champion}**")
        if runner_up != "N/A":
            lines.append(f"- 🥈 **2. {runner_up}**")
        if third_place != "N/A":
            lines.append(f"- 🥉 **3. {third_place}**")
        lines.append("")

    # ── H2: Rüya Takım ve Bireysel Ödüller ───────────────────────────────
    dream_team: dict = data.get("dream_team", {})

    # MVP ve ödüller: hem dream_team sözlüğünden hem de doğrudan anahtarlardan al
    mvp               = _na(dream_team.get("mvp") or data.get("mvp"))
    best_oh1          = _na(dream_team.get("best_outside_hitter1") or data.get("best_outside_hitter1"))
    best_oh2          = _na(dream_team.get("best_outside_hitter2") or data.get("best_outside_hitter2"))
    best_opp          = _na(dream_team.get("best_opposite")        or data.get("best_opposite"))
    best_setter       = _na(dream_team.get("best_setter")          or data.get("best_setter"))
    best_mb1          = _na(dream_team.get("best_middle_blocker1") or data.get("best_middle_blocker1"))
    best_mb2          = _na(dream_team.get("best_middle_blocker2") or data.get("best_middle_blocker2"))
    best_libero       = _na(dream_team.get("best_libero")          or data.get("best_libero"))
    best_scorer       = _na(dream_team.get("best_scorer")          or data.get("best_scorer"))

    award_lines: list[str] = []
    if mvp != "N/A":
        award_lines.append(f"- **En Değerli Oyuncu (MVP):** {mvp}")
    if best_oh1 != "N/A" or best_oh2 != "N/A":
        scorers = " | ".join(s for s in [best_oh1, best_oh2] if s != "N/A")
        award_lines.append(f"- **En İyi Dış Smaçörler:** {scorers}")
    if best_opp != "N/A":
        award_lines.append(f"- **En İyi Karşı Smaçör:** {best_opp}")
    if best_setter != "N/A":
        award_lines.append(f"- **En İyi Kurucu:** {best_setter}")
    if best_mb1 != "N/A" or best_mb2 != "N/A":
        mbs = " | ".join(m for m in [best_mb1, best_mb2] if m != "N/A")
        award_lines.append(f"- **En İyi Orta Oyuncular:** {mbs}")
    if best_libero != "N/A":
        award_lines.append(f"- **En İyi Libero:** {best_libero}")
    if best_scorer != "N/A":
        award_lines.append(f"- **En İyi Skorer:** {best_scorer}")

    if award_lines:
        lines.append("## Rüya Takım (Dream Team) ve Bireysel Ödüller")
        lines.extend(award_lines)
        lines.append("")

    # ── H2: Ek Notlar ─────────────────────────────────────────────────────
    notes = data.get("notes")
    if notes:
        lines.append("## Notlar")
        lines.append(str(notes))
        lines.append("")

    lines.append(_generation_footer())
    return "\n".join(lines)


# ════════════════════════════════════════════════════════════════════════════
# MAÇ İSTATİSTİĞİ FORMATLAYICI
# ════════════════════════════════════════════════════════════════════════════

def format_match_to_markdown(data: dict[str, Any]) -> str:
    """
    Maç istatistiği verisini RAG-optimize Markdown'a dönüştürür.

    Giriş sözlüğü beklenen anahtarlar:
      team_a, team_b, score, winner, tournament, round_name,
      attack_pct_a, attack_pct_b,
      blocks_a, blocks_b, aces_a, aces_b, errors_a, errors_b, digs_a, digs_b
    """
    team_a      = _na(data.get("team_a", "Takım A"))
    team_b      = _na(data.get("team_b", "Takım B"))
    score       = _na(data.get("score"))
    winner      = _na(data.get("winner"))
    tournament  = _na(data.get("tournament"))
    round_name  = _na(data.get("round_name", ""))
    year        = _na(data.get("year"))

    # Kazanan belirsizse skoru parse etmeye çalış
    if winner == "N/A" and score != "N/A":
        winner = _infer_winner(team_a, team_b, score)

    kazanan_str = f"{winner} {score}" if score != "N/A" else winner

    lines: list[str] = []

    # ── H1 ────────────────────────────────────────────────────────────────
    title = f"{team_a} - {team_b}: {year} {tournament}"
    if round_name and round_name != "N/A":
        title += f" {round_name}"
    lines.append(f"# {title}")

    # ── Metadata ──────────────────────────────────────────────────────────
    meta = _metadata_line(
        Kategori="Karşılaşma",
        Turnuva=f"{year} {tournament}" if tournament != "N/A" else None,
        Kazanan=kazanan_str if kazanan_str != "N/A" else None,
    )
    lines.append(meta)
    lines.append("")

    # ── H2: Takım İstatistikleri Karşılaştırması ──────────────────────────
    stat_rows: list[tuple[str, str, str]] = []  # (etiket, a_val, b_val)

    atk_a = _na(data.get("attack_pct_a"))
    atk_b = _na(data.get("attack_pct_b"))
    if atk_a != "N/A" or atk_b != "N/A":
        stat_rows.append(("Hücum Yüzdesi", atk_a, atk_b))

    blk_a = _na(data.get("blocks_a"))
    blk_b = _na(data.get("blocks_b"))
    if blk_a != "N/A" or blk_b != "N/A":
        stat_rows.append(("Blok Sayıları", f"{blk_a} blok", f"{blk_b} blok"))

    ace_a = _na(data.get("aces_a"))
    ace_b = _na(data.get("aces_b"))
    if ace_a != "N/A" or ace_b != "N/A":
        stat_rows.append(("Servis Asları", f"{ace_a} ace", f"{ace_b} ace"))

    err_a = _na(data.get("errors_a"))
    err_b = _na(data.get("errors_b"))
    if err_a != "N/A" or err_b != "N/A":
        stat_rows.append(("Hata Sayıları", err_a, err_b))

    dig_a = _na(data.get("digs_a"))
    dig_b = _na(data.get("digs_b"))
    if dig_a != "N/A" or dig_b != "N/A":
        stat_rows.append(("Kazanma Vuruşu (Dig)", dig_a, dig_b))

    if stat_rows:
        lines.append("## Takım İstatistikleri Karşılaştırması")
        for label, val_a, val_b in stat_rows:
            lines.append(f"- **{label}:** {team_a} {val_a} | {team_b} {val_b}")
        lines.append("")

    # ── H2: Set Detayları ─────────────────────────────────────────────────
    sets = data.get("sets")
    if sets and isinstance(sets, list):
        lines.append("## Set Detayları")
        for i, s in enumerate(sets, 1):
            lines.append(f"- **Set {i}:** {team_a} {s.get('a', '?')} – {s.get('b', '?')} {team_b}")
        lines.append("")

    lines.append(_generation_footer())
    return "\n".join(lines)


def _infer_winner(team_a: str, team_b: str, score: str) -> str:
    """'3-2' gibi skoru parse ederek kazananı tahmin eder."""
    match = __import__("re").search(r"(\d+)\s*[-–]\s*(\d+)", score)
    if match:
        sets_a, sets_b = int(match.group(1)), int(match.group(2))
        if sets_a > sets_b:
            return f"{team_a} {score}"
        elif sets_b > sets_a:
            return f"{team_b} {score}"
    return "N/A"


# ════════════════════════════════════════════════════════════════════════════
# KADRO FORMATLAYICI
# ════════════════════════════════════════════════════════════════════════════

def format_roster_to_markdown(data: dict[str, Any]) -> str:
    """
    Takım kadrosu verisini RAG-optimize Markdown'a dönüştürür.

    Giriş sözlüğü beklenen anahtarlar:
      team, year, tournament, coach,
      players: list[dict] her biri {number, name, position, height, club}
    """
    team       = _na(data.get("team", "Bilinmeyen Takım"))
    year       = _na(data.get("year"))
    tournament = _na(data.get("tournament"))
    coach      = _na(data.get("coach"))
    players    = data.get("players", [])

    lines: list[str] = []

    # ── H1 ────────────────────────────────────────────────────────────────
    lines.append(f"# {team} Kadrosu – {year} {tournament}")

    # ── Metadata ──────────────────────────────────────────────────────────
    meta = _metadata_line(
        Kategori="Kadro",
        Takım=team,
        Yıl=year,
        Turnuva=tournament if tournament != "N/A" else None,
    )
    lines.append(meta)
    lines.append("")

    # ── H2: Teknik Kadro ──────────────────────────────────────────────────
    if coach != "N/A":
        lines.append("## Teknik Kadro")
        lines.append(f"- **Baş Antrenör:** {coach}")
        lines.append("")

    # ── H2: Oyuncular (Pozisyona Göre Gruplandırılmış) ───────────────────
    if players:
        lines.append("## Oyuncu Kadrosu")

        # Pozisyona göre grupla
        position_order = [
            "Kurucu (S)", "Karşı Smaçör (OPP)", "Dış Smaçör (OH)",
            "Orta Oyuncu (MB)", "Libero (L)", "Savunma Uzmanı (DS)", "N/A",
        ]
        grouped: dict[str, list] = {p: [] for p in position_order}

        for player in players:
            pos = _na(player.get("position", "N/A"))
            if pos not in grouped:
                pos = "N/A"
            grouped[pos].append(player)

        for pos in position_order:
            group = grouped[pos]
            if not group:
                continue

            lines.append(f"\n### {pos}")
            lines.append("| No | Oyuncu Adı | Boy | Kulüp |")
            lines.append("|---|---|---|---|")
            for p in group:
                num    = _na(p.get("number"))
                name   = _na(p.get("name"))
                height = _na(p.get("height"))
                club   = _na(p.get("club"))
                lines.append(f"| {num} | {name} | {height} | {club} |")
        lines.append("")

    # ── H2: Özet ──────────────────────────────────────────────────────────
    if players:
        lines.append(f"## Kadro Özeti")
        lines.append(f"- **Toplam Oyuncu Sayısı:** {len(players)}")
        lines.append("")

    lines.append(_generation_footer())
    return "\n".join(lines)
