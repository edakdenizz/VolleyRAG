"""
file_manager.py – Dosya kaydetme, dizin yönetimi ve JSON ham veri arşivleme.

Sorumluluklar:
  - Slug tabanlı, çakışmasız dosya adı üretimi
  - Markdown ve ham JSON kaydetme
  - Toplu dosya listeleme / indeks üretimi
"""

import os
import re
import json
import logging
from datetime import datetime
from typing import Any

from config import OUTPUT_DIR, RAW_DATA_DIR

logger = logging.getLogger(__name__)


# ════════════════════════════════════════════════════════════════════════════
# DİZİN YÖNETİMİ
# ════════════════════════════════════════════════════════════════════════════

def ensure_directories() -> None:
    """Proje çıktı dizinlerini oluşturur (idempotent)."""
    for directory in [OUTPUT_DIR, RAW_DATA_DIR]:
        os.makedirs(directory, exist_ok=True)
        logger.debug(f"Dizin hazır: {directory}")


# ════════════════════════════════════════════════════════════════════════════
# DOSYA ADI ÜRETİCİ
# ════════════════════════════════════════════════════════════════════════════

def _slugify(text: str) -> str:
    """
    Metni URL/dosya-adı güvenli slug'a dönüştürür.
    Türkçe karakterleri ASCII karşılıklarıyla değiştirir.

    Örnek: "2023 Türkiye – İtalya: VNL Final" → "2023_turkiye_italya_vnl_final"
    """
    tr_map = str.maketrans(
        "çğıöşüÇĞİÖŞÜ",
        "cgiosucgiosu",
    )
    text = text.translate(tr_map).lower()
    text = re.sub(r"[^a-z0-9\s_]", "", text)   # Özel karakterleri kaldır
    text = re.sub(r"[\s\-–]+", "_", text)        # Boşluk/tire → alt çizgi
    text = re.sub(r"_+", "_", text).strip("_")  # Çoklu alt çizgileri birleştir
    return text[:120]  # Maksimum 120 karakter


def build_filename(data_type: str, year: str, label: str) -> str:
    """
    Standart dosya adı üretir.

    Args:
        data_type: 'tournament' | 'match' | 'roster'
        year:      '2023' gibi yıl string'i
        label:     Turnuva/takım adı veya maç etiketi

    Returns:
        Örnek: 'tournament_2023_vnl_kadin.md'
    """
    slug = _slugify(f"{label}")
    return f"{data_type}_{year}_{slug}.md"


# ════════════════════════════════════════════════════════════════════════════
# KAYDETME FONKSİYONLARI
# ════════════════════════════════════════════════════════════════════════════

def save_markdown(content: str, filename: str, subdir: str = "") -> str:
    """
    Markdown içeriğini dosyaya kaydeder.

    Args:
        content:  Yazılacak Markdown metni.
        filename: 'tournament_2023_vnl.md' gibi dosya adı.
        subdir:   İsteğe bağlı alt dizin ('tournaments/', 'matches/' vb.).

    Returns:
        Kaydedilen dosyanın tam yolu.
    """
    target_dir = os.path.join(OUTPUT_DIR, subdir) if subdir else OUTPUT_DIR
    os.makedirs(target_dir, exist_ok=True)

    filepath = os.path.join(target_dir, filename)

    try:
        with open(filepath, "w", encoding="utf-8") as fh:
            fh.write(content)
        logger.info(f"✅  Markdown kaydedildi → {filepath}")
        return filepath
    except OSError as exc:
        logger.error(f"❌  Dosya yazma hatası ({filepath}): {exc}")
        raise


def save_raw_json(data: dict[str, Any], filename: str) -> str:
    """
    Ham veriyi JSON olarak arşivler (hata ayıklama ve yeniden işleme için).

    Args:
        data:     Kaydedilecek Python sözlüğü.
        filename: 'raw_tournament_2023_vnl.json' gibi dosya adı.

    Returns:
        Kaydedilen dosyanın tam yolu.
    """
    filepath = os.path.join(RAW_DATA_DIR, filename)
    os.makedirs(RAW_DATA_DIR, exist_ok=True)

    try:
        with open(filepath, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
        logger.debug(f"Ham JSON kaydedildi → {filepath}")
        return filepath
    except OSError as exc:
        logger.error(f"Ham JSON yazma hatası ({filepath}): {exc}")
        raise


# ════════════════════════════════════════════════════════════════════════════
# İNDEKS DOSYASI ÜRETİCİ
# ════════════════════════════════════════════════════════════════════════════

def generate_index(output_dir: str = OUTPUT_DIR) -> str:
    """
    Tüm üretilen Markdown dosyalarının indeksini oluşturur.
    Bu dosya RAG sisteminde meta-arama için kullanılabilir.

    Returns:
        İndeks dosyasının yolu.
    """
    index_path = os.path.join(output_dir, "INDEX.md")
    entries: list[dict] = []

    # Tüm .md dosyalarını tara
    for root, _, files in os.walk(output_dir):
        for fname in sorted(files):
            if not fname.endswith(".md") or fname == "INDEX.md":
                continue

            fpath = os.path.join(root, fname)
            rel   = os.path.relpath(fpath, output_dir)

            # Dosyanın ilk birkaç satırını oku (başlık + metadata)
            try:
                with open(fpath, encoding="utf-8") as fh:
                    lines = [fh.readline().strip() for _ in range(3)]
                title    = lines[0].lstrip("# ").strip() if lines else fname
                metadata = lines[1].strip() if len(lines) > 1 else ""
            except OSError:
                title, metadata = fname, ""

            entries.append({
                "file":     rel.replace("\\", "/"),
                "title":    title,
                "metadata": metadata,
            })

    # Markdown indeks yaz
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    lines: list[str] = [
        "# Voleybol RAG Veri Tabanı – Dosya İndeksi",
        "",
        f"> Otomatik oluşturuldu: {now}  ",
        f"> Toplam dosya: **{len(entries)}**",
        "",
        "## Dosya Listesi",
        "",
        "| Dosya | Başlık | Metadata |",
        "|---|---|---|",
    ]

    for entry in entries:
        lines.append(
            f"| [{entry['file']}]({entry['file']}) | {entry['title']} | {entry['metadata']} |"
        )

    lines.append("")
    content = "\n".join(lines)

    with open(index_path, "w", encoding="utf-8") as fh:
        fh.write(content)

    logger.info(f"📋  İndeks dosyası güncellendi → {index_path} ({len(entries)} kayıt)")
    return index_path
