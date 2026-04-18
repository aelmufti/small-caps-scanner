"""
Euronext scraper — builds the full universe from live Euronext market listings.
Covers Euronext Paris (XPAR), Euronext Growth (ALXP), and Euronext Access (XMLI).
"""

import logging
import time
from dataclasses import dataclass
from typing import Optional

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
    "Referer": "https://live.euronext.com/",
}

EURONEXT_STOCKS_URL = "https://live.euronext.com/en/pd/data/stocks"

MARKET_MICS = {
    "XPAR": "Euronext Paris",
    "ALXP": "Euronext Growth",
    "XMLI": "Euronext Access",
}

# Markets to include in the universe (ALXP and XMLI are small-cap focused)
SCAN_MICS = {"ALXP", "XMLI"}

# EU/EEA ISIN country prefixes eligible for PEA-PME
EU_ISIN_PREFIXES = {
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR",
    "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL",
    "PL", "PT", "RO", "SK", "SI", "ES", "SE", "IS", "LI", "NO",
}

# Keywords in company name indicating non-equity instruments
NON_EQUITY_NAME_KEYWORDS = (
    "WARRANT", " BSA", "BON SOUSCRIPT", "CERTIFICAT", " TRACKER",
    " ETF ", "OPCVM", " OCA ", " OB ", "OBLIGATION",
)


@dataclass
class EuronextListing:
    ticker: str
    isin: str
    name: str
    market: str
    country: str


def _is_equity(mnemo: str, isin: str, name: str) -> bool:
    """Filter out warrants, BSAs, ETFs and other non-equity instruments."""
    name_upper = name.upper()
    if any(kw in name_upper for kw in NON_EQUITY_NAME_KEYWORDS):
        return False
    # ISIN must start with a 2-letter alpha country code
    if len(isin) < 2 or not isin[:2].isalpha():
        return False
    return True


def _fetch_page(mic: str, start: int) -> tuple[list, int]:
    """Fetch one page of listings for a given market MIC. Returns (rows, total)."""
    try:
        r = requests.post(
            EURONEXT_STOCKS_URL,
            data={"mics": mic, "iDisplayLength": 100, "iDisplayStart": start},
            headers=HEADERS,
            timeout=15,
        )
        r.raise_for_status()
        data = r.json()
        return data.get("aaData", []), data.get("iTotalRecords", 0)
    except Exception as e:
        logger.warning(f"Euronext fetch failed for {mic} start={start}: {e}")
        return [], 0


def scrape_euronext_listings() -> list[EuronextListing]:
    """
    Fetch all equity listings from Euronext Paris, Growth, and Access.
    Returns deduplicated list of EuronextListing objects.
    """
    listings: list[EuronextListing] = []
    seen_isins: set[str] = set()

    for mic, market_name in MARKET_MICS.items():
        if mic not in SCAN_MICS:
            continue
        logger.info(f"Scraping {market_name} ({mic})...")
        start = 0
        total = None

        while True:
            rows, total_records = _fetch_page(mic, start)
            if total is None:
                total = total_records
            if not rows:
                break

            for row in rows:
                try:
                    cells = [BeautifulSoup(str(c), "html.parser").get_text(strip=True) for c in row]
                    if len(cells) < 3:
                        continue

                    name  = cells[0]
                    isin  = cells[1]
                    mnemo = cells[2]
                    mic_col = cells[3] if len(cells) > 3 else mic

                    if not isin or not mnemo or mnemo.lower() == "none":
                        continue
                    if isin in seen_isins:
                        continue
                    if not _is_equity(mnemo, isin, name):
                        continue

                    country = isin[:2].upper()
                    ticker = f"{mnemo}.PA"
                    actual_market = MARKET_MICS.get(mic_col, market_name)

                    listings.append(EuronextListing(
                        ticker=ticker,
                        isin=isin,
                        name=name,
                        market=actual_market,
                        country=country,
                    ))
                    seen_isins.add(isin)

                except Exception as e:
                    logger.debug(f"Row parse error: {e}")

            start += len(rows)
            if total and start >= total:
                break
            if not rows:
                break
            time.sleep(1.0)

        logger.info(f"  {market_name}: scraped {start}/{total or '?'} rows")
        time.sleep(1.5)

    logger.info(f"Euronext scraper found {len(listings)} equity listings")
    return listings


def enrich_universe_with_euronext(seed_tickers: list[str]) -> dict[str, EuronextListing]:
    """Return a dict keyed by ticker with ISIN/market data (best-effort)."""
    try:
        listings = scrape_euronext_listings()
        return {l.ticker: l for l in listings}
    except Exception as e:
        logger.warning(f"Euronext enrichment failed: {e}")
        return {}


def build_universe_from_euronext() -> list[EuronextListing]:
    """
    Fetch PEA-PME candidate universe from Euronext:
    - Euronext Growth (ALXP) — dedicated SME market, core PEA-PME candidates
    - Euronext Access (XMLI) — micro caps
    Filtered to EU/EEA countries only.
    Falls back to empty list on failure.
    """
    try:
        all_listings = scrape_euronext_listings()
        filtered = [
            l for l in all_listings
            if l.country in EU_ISIN_PREFIXES
            and l.market in ("Euronext Growth", "Euronext Access")
        ]
        logger.info(f"Universe after EU + Growth/Access filter: {len(filtered)} tickers")
        return filtered
    except Exception as e:
        logger.warning(f"Euronext universe build failed: {e}")
        return []
