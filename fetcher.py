"""
fetcher.py – HTTP ve Playwright tabanlı sayfa çekme katmanı.

Sorumluluklar:
  - Statik sayfalar için requests + BeautifulSoup
  - JavaScript tabanlı sayfalar için Playwright
  - Retry / backoff mantığı
  - Kullanıcı-agent rotasyonu
"""

import time
import random
import logging
import json
from typing import Optional

import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
)

from config import (
    REQUEST_TIMEOUT,
    REQUEST_DELAY_MIN,
    REQUEST_DELAY_MAX,
    MAX_RETRIES,
    PLAYWRIGHT_WAIT,
    HTTP_HEADERS,
)

logger = logging.getLogger(__name__)

# ────────────────────────────────────────────────────────────────────────────
# USER-AGENT YÖNETİCİSİ
# ────────────────────────────────────────────────────────────────────────────
try:
    _ua = UserAgent()

    def _get_user_agent() -> str:
        return _ua.random

except Exception:
    _FALLBACK_UAS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 "
        "(KHTML, like Gecko) Version/17.4.1 Safari/605.1.15",
        "Mozilla/5.0 (X11; Linux x86_64; rv:126.0) Gecko/20100101 Firefox/126.0",
    ]

    def _get_user_agent() -> str:
        return random.choice(_FALLBACK_UAS)


# ────────────────────────────────────────────────────────────────────────────
# STATİK SAYFA ÇEKİCİ (requests)
# ────────────────────────────────────────────────────────────────────────────
def _build_session() -> requests.Session:
    """Yapılandırılmış bir requests.Session döndürür."""
    session = requests.Session()
    session.headers.update(HTTP_HEADERS)
    return session


@retry(
    stop=stop_after_attempt(MAX_RETRIES),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type((requests.RequestException, ConnectionError)),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)
def fetch_static_page(url: str, session: Optional[requests.Session] = None) -> Optional[BeautifulSoup]:
    """
    Verilen URL'den statik HTML içeriğini çeker ve BeautifulSoup nesnesi döndürür.

    Args:
        url:     Hedef URL.
        session: Varsa yeniden kullanılacak requests.Session nesnesi.

    Returns:
        BeautifulSoup nesnesi veya hata durumunda None.
    """
    _session = session or _build_session()
    _session.headers.update({"User-Agent": _get_user_agent()})

    #礼貌 (kibar) gecikme
    time.sleep(random.uniform(REQUEST_DELAY_MIN, REQUEST_DELAY_MAX))

    logger.info(f"[HTTP] GET → {url}")
    response = _session.get(url, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")
    logger.info(f"[HTTP] OK ({response.status_code}) ← {url}")
    return soup


# ────────────────────────────────────────────────────────────────────────────
# DİNAMİK SAYFA ÇEKİCİ (Playwright)
# ────────────────────────────────────────────────────────────────────────────
def fetch_dynamic_page(
    url: str,
    wait_ms: int = PLAYWRIGHT_WAIT,
    selector: Optional[str] = None,
) -> Optional[BeautifulSoup]:
    """
    JavaScript gerektiren sayfalar için Playwright kullanır.

    Args:
        url:      Hedef URL.
        wait_ms:  Sayfa yüklendikten sonra bekleme süresi (ms).
        selector: İsteğe bağlı; bu CSS seçicisi görünene kadar bekler.

    Returns:
        BeautifulSoup nesnesi veya hata durumunda None.
    """
    try:
        from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
    except ImportError:
        logger.error("Playwright yüklü değil. 'pip install playwright && playwright install' komutunu çalıştırın.")
        return None

    logger.info(f"[Playwright] Başlatılıyor → {url}")

    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                headless=True,
                args=["--no-sandbox", "--disable-dev-shm-usage"],
            )
            context = browser.new_context(
                user_agent=_get_user_agent(),
                locale="en-US",
            )
            page = context.new_page()

            # İstek engelleyici (analytics/reklamlar)
            page.route(
                "**/{analytics,ads,doubleclick,facebook,google-analytics}/**",
                lambda route: route.abort(),
            )

            page.goto(url, wait_until="domcontentloaded", timeout=30_000)

            if selector:
                try:
                    page.wait_for_selector(selector, timeout=wait_ms)
                except PWTimeout:
                    logger.warning(f"[Playwright] Seçici bulunamadı: {selector}")
            else:
                page.wait_for_timeout(wait_ms)

            html = page.content()
            browser.close()

        soup = BeautifulSoup(html, "lxml")
        logger.info(f"[Playwright] Başarılı ← {url}")
        return soup

    except Exception as exc:
        logger.error(f"[Playwright] Hata ({url}): {exc}", exc_info=True)
        return None


# ────────────────────────────────────────────────────────────────────────────
# AKILLI ÇEKİCİ (Önce statik dene, gerekirse dinamiğe geç)
# ────────────────────────────────────────────────────────────────────────────
def fetch_page(
    url: str,
    dynamic: bool = False,
    session: Optional[requests.Session] = None,
    playwright_selector: Optional[str] = None,
) -> Optional[BeautifulSoup]:
    """
    Birleşik çekici. `dynamic=True` ise Playwright kullanır.

    Args:
        url:                Hedef URL.
        dynamic:            True ise JavaScript render gerektirir.
        session:            Statik istekler için paylaşılan session.
        playwright_selector: Dinamik sayfada beklenen CSS seçici.

    Returns:
        BeautifulSoup nesnesi veya None.
    """
    if dynamic:
        return fetch_dynamic_page(url, selector=playwright_selector)

    try:
        return fetch_static_page(url, session=session)
    except requests.RequestException as exc:
        logger.warning(f"Statik çekim başarısız ({url}): {exc}. Playwright'a geçiliyor…")
        return fetch_dynamic_page(url, selector=playwright_selector)
