"""
main.py - Voleybol RAG Scraper icin giris noktasi (entry point).

Kullanim ornekleri:
  python main.py                  # Tum statik veriyi isle + canli scraping dene
  python main.py --static-only    # Sadece statik veriyi isle (internet yok)
  python main.py --type tournament
  python main.py --type match
  python main.py --type roster
  python main.py --no-live
  python main.py --index-only
"""
import sys, io
# Windows konsol UTF-8 kodlamasi
if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf_8"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import argparse
import logging
import sys
import time
from datetime import datetime

from rich.console import Console
from rich.logging import RichHandler
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.table import Table

from config import DATA_SOURCES, OUTPUT_DIR, LOGS_DIR, START_YEAR, END_YEAR, TOURNAMENTS
from file_manager import ensure_directories, generate_index
from scraper import (
    fetch_tournament_data,
    fetch_match_data,
    fetch_roster_data,
    format_to_markdown,
    save_file,
    process_all_static_data,
)
import static_data as sd

import os

console = Console()


# ════════════════════════════════════════════════════════════════════════════
# LOGLAMA KURULUMU
# ════════════════════════════════════════════════════════════════════════════

def setup_logging(level: str = "INFO") -> logging.Logger:
    """Rich-destekli loglama sistemini kurar."""
    os.makedirs(LOGS_DIR, exist_ok=True)
    log_file = os.path.join(LOGS_DIR, f"scraper_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(message)s",
        datefmt="[%X]",
        handlers=[
            RichHandler(console=console, rich_tracebacks=True, show_path=False),
            logging.FileHandler(log_file, encoding="utf-8"),
        ],
    )
    logger = logging.getLogger("volleyball_rag")
    logger.info(f"Log dosyası: {log_file}")
    return logger


# ════════════════════════════════════════════════════════════════════════════
# CLI ARGÜMANları
# ════════════════════════════════════════════════════════════════════════════

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Voleybol RAG Veri Kazıma ve Markdown Üretim Aracı",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--type",
        choices=["tournament", "match", "roster", "all"],
        default="all",
        help="İşlenecek veri tipi (varsayılan: all)",
    )
    parser.add_argument(
        "--static-only",
        action="store_true",
        help="Sadece statik veritabanını kullan, web scraping yapma",
    )
    parser.add_argument(
        "--no-live",
        action="store_true",
        help="Canlı web scraping devre dışı (--static-only ile aynı)",
    )
    parser.add_argument(
        "--index-only",
        action="store_true",
        help="Sadece INDEX.md dosyasını yeniden üret",
    )
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Loglama seviyesi (varsayılan: INFO)",
    )
    parser.add_argument(
        "--no-raw",
        action="store_true",
        help="Ham JSON arşivi oluşturma",
    )
    return parser.parse_args()


# ════════════════════════════════════════════════════════════════════════════
# CANLŞ SCRAPING İŞ AKIŞI
# ════════════════════════════════════════════════════════════════════════════

def run_live_scraping(data_type: str, archive_raw: bool, logger: logging.Logger) -> dict:
    """
    Canlı web scraping iş akışını çalıştırır.
    Başarısız olursa otomatik olarak statik veriye geçer.
    """
    results = {"success": 0, "fallback": 0, "error": 0}

    # ── Canlı Turnuva Scraping ────────────────────────────────────────────
    if data_type in ("all", "tournament"):
        console.rule("[bold cyan]Turnuva Verileri")

        live_urls = [
            # Volleybox – VNL
            {
                "url":  "https://www.volleybox.net/women-nations-league/competition/131",
                "meta": {"year": "2023", "category": "Milletler Ligi",
                         "tournament_name": "FIVB Kadınlar Voleybol Milletler Ligi (VNL)"},
            },
            {
                "url":  "https://www.volleybox.net/women-nations-league/competition/160",
                "meta": {"year": "2024", "category": "Milletler Ligi",
                         "tournament_name": "FIVB Kadınlar Voleybol Milletler Ligi (VNL)"},
            },
            # Volleybox – EuroVolley
            {
                "url":  "https://www.volleybox.net/women-euro-championship/competition/137",
                "meta": {"year": "2023", "category": "Avrupa Şampiyonası",
                         "tournament_name": "CEV EuroVolley Kadınlar"},
            },
            # Volleybox – Olimpiyat
            {
                "url":  "https://www.volleybox.net/women-olympic/competition/145",
                "meta": {"year": "2024", "category": "Olimpiyat",
                         "tournament_name": "Paris 2024 Olimpiyat Oyunları Kadınlar Voleybol"},
            },
        ]

        with Progress(
            SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
            BarColumn(), TimeElapsedColumn(), console=console,
        ) as progress:
            task = progress.add_task("Turnuvalar…", total=len(live_urls))

            for item in live_urls:
                try:
                    data = fetch_tournament_data(item["url"], item["meta"])
                    if data:
                        md = format_to_markdown(data, "tournament")
                        save_file(md, data, "tournament", archive_raw=archive_raw)
                        results["success"] += 1
                    else:
                        results["fallback"] += 1
                except Exception as exc:
                    logger.error(f"Turnuva hatası: {exc}", exc_info=True)
                    results["error"] += 1
                finally:
                    progress.advance(task)

    # ── Canlı Maç Scraping ────────────────────────────────────────────────
    if data_type in ("all", "match"):
        console.rule("[bold cyan]Maç İstatistikleri")

        live_match_urls = [
            {
                "url":  "https://www.volleybox.net/match/turkey-china-vnl-2023-final",
                "meta": {"team_a": "Türkiye", "team_b": "Çin",
                         "year": "2023", "tournament": "VNL", "round_name": "Final"},
            },
            {
                "url":  "https://www.volleybox.net/match/turkey-serbia-eurovolley-2023-final",
                "meta": {"team_a": "Türkiye", "team_b": "Sırbistan",
                         "year": "2023", "tournament": "EuroVolley", "round_name": "Final"},
            },
        ]

        with Progress(
            SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
            BarColumn(), TimeElapsedColumn(), console=console,
        ) as progress:
            task = progress.add_task("Maçlar…", total=len(live_match_urls))

            for item in live_match_urls:
                try:
                    data = fetch_match_data(item["url"], item["meta"])
                    if data:
                        md = format_to_markdown(data, "match")
                        save_file(md, data, "match", archive_raw=archive_raw)
                        results["success"] += 1
                    else:
                        results["fallback"] += 1
                except Exception as exc:
                    logger.error(f"Maç hatası: {exc}", exc_info=True)
                    results["error"] += 1
                finally:
                    progress.advance(task)

    # ── Canlı Kadro Scraping ──────────────────────────────────────────────
    if data_type in ("all", "roster"):
        console.rule("[bold cyan]Takım Kadroları")

        live_roster_urls = [
            {
                "url":  "https://www.volleybox.net/turkey-women/players/",
                "meta": {"team": "Türkiye", "year": "2023", "tournament": "VNL / EuroVolley"},
            },
            {
                "url":  "https://www.volleybox.net/italy-women/players/",
                "meta": {"team": "İtalya", "year": "2024", "tournament": "VNL / Olimpiyat"},
            },
            {
                "url":  "https://www.volleybox.net/serbia-women/players/",
                "meta": {"team": "Sırbistan", "year": "2023", "tournament": "EuroVolley / VNL"},
            },
        ]

        with Progress(
            SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
            BarColumn(), TimeElapsedColumn(), console=console,
        ) as progress:
            task = progress.add_task("Kadrolar…", total=len(live_roster_urls))

            for item in live_roster_urls:
                try:
                    data = fetch_roster_data(item["url"], item["meta"])
                    if data:
                        md = format_to_markdown(data, "roster")
                        save_file(md, data, "roster", archive_raw=archive_raw)
                        results["success"] += 1
                    else:
                        results["fallback"] += 1
                except Exception as exc:
                    logger.error(f"Kadro hatası: {exc}", exc_info=True)
                    results["error"] += 1
                finally:
                    progress.advance(task)

    return results


# ════════════════════════════════════════════════════════════════════════════
# ÖZET TABLOSU
# ════════════════════════════════════════════════════════════════════════════

def print_summary(static_counts: dict, live_counts: dict, index_path: str, elapsed: float) -> None:
    """Islem sonuclarini Rich tablosuyla ekrana basar."""
    table = Table(title="Islem Ozeti", show_header=True, header_style="bold magenta")
    table.add_column("Kategori",         style="cyan",  justify="left")
    table.add_column("Statik",           style="green", justify="center")
    table.add_column("Canli (Basarili)", style="green", justify="center")
    table.add_column("Canli (Fallback)", style="yellow",justify="center")
    table.add_column("Hata",             style="red",   justify="center")

    table.add_row(
        "Turnuvalar",
        str(static_counts.get("tournaments", 0)),
        "-", "-", "-",
    )
    table.add_row(
        "Maclar",
        str(static_counts.get("matches", 0)),
        "-", "-", "-",
    )
    table.add_row(
        "Kadrolar",
        str(static_counts.get("rosters", 0)),
        "-", "-", "-",
    )
    table.add_row(
        "Canli Scraping",
        "-",
        str(live_counts.get("success", 0)),
        str(live_counts.get("fallback", 0)),
        str(live_counts.get("error", 0)),
    )

    console.print(table)
    console.print(f"\n[bold]Toplam sure:[/bold] {elapsed:.1f} saniye")
    console.print(f"[bold]Cikti dizini:[/bold] {OUTPUT_DIR}")
    console.print(f"[bold]Indeks:[/bold] {index_path}")


# ════════════════════════════════════════════════════════════════════════════
# ANA FONKSİYON
# ════════════════════════════════════════════════════════════════════════════

def main() -> None:
    args   = parse_args()
    logger = setup_logging(args.log_level)
    start  = time.perf_counter()

    mod_str = "Sadece Statik" if (args.static_only or args.no_live) else "Statik + Canli"
    console.print(Panel(
        f"[bold cyan]Voleybol RAG Veri Kazima Araci[/bold cyan]\n"
        f"Zaman araligi: {START_YEAR}-{END_YEAR} | Mod: {mod_str}",
        border_style="cyan",
        expand=False,
    ))

    # Dizinleri hazırla
    ensure_directories()

    # Sadece indeks yenile
    if args.index_only:
        idx = generate_index()
        console.print(f"✅ İndeks yenilendi: {idx}")
        return

    archive_raw = not args.no_raw
    live_counts = {"success": 0, "fallback": 0, "error": 0}

    # ADIM 1: Statik veriyi her zaman isle
    console.rule("[bold green]Adim 1: Statik Veritabani Isleniyor")
    logger.info("Statik veritabani isleniyor...")
    static_counts = process_all_static_data()
    console.print(
        f"[green]OK[/green] Statik veri: "
        f"{static_counts['tournaments']} turnuva | "
        f"{static_counts['matches']} mac | "
        f"{static_counts['rosters']} kadro"
    )

    # ── ADIM 2: Canlı scraping (isteğe bağlı) ────────────────────────────
    if not args.static_only and not args.no_live:
        console.rule("[bold green]Adim 2: Canli Web Scraping")
        logger.info("Canli scraping basliyor...")
        try:
            live_counts = run_live_scraping(args.type, archive_raw, logger)
        except KeyboardInterrupt:
            console.print("\n[yellow]UYARI:[/yellow] Kullanici tarafindan durduruldu.")
        except Exception as exc:
            logger.error(f"Beklenmedik hata: {exc}", exc_info=True)
    else:
        console.print("[blue]INFO:[/blue] Canli scraping devre disi.")

    # ADIM 3: Indeks uret
    console.rule("[bold green]Adim 3: Indeks Olusturuluyor")
    index_path = generate_index()

    # ── Özet ──────────────────────────────────────────────────────────────
    elapsed = time.perf_counter() - start
    print_summary(static_counts, live_counts, index_path, elapsed)


if __name__ == "__main__":
    main()
