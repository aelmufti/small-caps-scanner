"""
Yahoo Finance data fetcher.
Uses curl_cffi to impersonate a real browser, bypassing rate-limiting.
Calls Yahoo Finance APIs directly (no yfinance library for data fetching).
"""

import logging
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional

import pandas as pd
from curl_cffi import requests as cr

logger = logging.getLogger(__name__)

TICKER_SLEEP = 1.5       # seconds between per-ticker calls
CHUNK_SIZE = 10          # tickers per price chart batch
CHUNK_SLEEP = 3.0        # seconds between price chart chunks
MAX_RETRIES = 2
RETRY_DELAY = 4.0

_QUOTE_SUMMARY_URL = "https://query2.finance.yahoo.com/v10/finance/quoteSummary/{ticker}"
_CHART_URL = "https://query2.finance.yahoo.com/v8/finance/chart/{ticker}"
_CRUMB_URL = "https://query1.finance.yahoo.com/v1/test/getcrumb"

_session: Optional[cr.Session] = None
_crumb: Optional[str] = None


@dataclass
class FundamentalsData:
    ticker: str
    name: Optional[str] = None
    isin: Optional[str] = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    country: Optional[str] = None
    currency: Optional[str] = None
    market_cap: Optional[float] = None
    employees: Optional[int] = None

    price: Optional[float] = None
    price_3m_ago: Optional[float] = None
    price_6m_ago: Optional[float] = None

    pe_ratio: Optional[float] = None
    pb_ratio: Optional[float] = None
    ev_ebitda: Optional[float] = None
    price_to_fcf: Optional[float] = None

    revenue_growth_yoy: Optional[float] = None
    eps_growth_yoy: Optional[float] = None
    fcf_growth_yoy: Optional[float] = None

    roe: Optional[float] = None
    roic: Optional[float] = None
    debt_to_equity: Optional[float] = None
    interest_coverage: Optional[float] = None
    gross_margin: Optional[float] = None

    volume_avg_30d: Optional[float] = None

    error: Optional[str] = None


def _safe_float(value) -> Optional[float]:
    try:
        if value is None:
            return None
        v = float(value)
        return None if (v != v) else v  # NaN check
    except (TypeError, ValueError):
        return None


def _safe_int(value) -> Optional[int]:
    try:
        if value is None:
            return None
        return int(value)
    except (TypeError, ValueError):
        return None


def _raw(d: dict, key: str) -> Optional[float]:
    """Extract raw numeric value from Yahoo Finance's {raw: x, fmt: y} format."""
    v = d.get(key)
    if isinstance(v, dict):
        return _safe_float(v.get("raw"))
    return _safe_float(v)


def reset_session() -> None:
    """Create a fresh curl_cffi session and fetch a valid crumb from Yahoo Finance."""
    global _session, _crumb
    _session = cr.Session(impersonate="chrome120")

    # Warm up cookies by visiting finance.yahoo.com
    try:
        _session.get("https://finance.yahoo.com/", timeout=15)
        time.sleep(1)
    except Exception as e:
        logger.warning(f"Session warm-up failed: {e}")

    # Get crumb
    try:
        r = _session.get(_CRUMB_URL, timeout=10)
        if r.status_code == 200 and r.text.strip():
            _crumb = r.text.strip()
            logger.info(f"yfinance session reset. Crumb: {_crumb}")
        else:
            logger.warning(f"Crumb fetch failed: {r.status_code} {r.text[:100]}")
            _crumb = None
    except Exception as e:
        logger.warning(f"Crumb fetch exception: {e}")
        _crumb = None


def _fetch_quote_summary(ticker: str) -> dict:
    """Fetch quoteSummary for one ticker. Returns merged dict of all modules."""
    modules = "summaryDetail,defaultKeyStatistics,financialData,assetProfile,cashflowStatementHistory"
    for attempt in range(MAX_RETRIES):
        try:
            params = {"modules": modules, "crumb": _crumb}
            r = _session.get(
                _QUOTE_SUMMARY_URL.format(ticker=ticker),
                params=params,
                timeout=15,
            )
            # Don't retry on 404 — ticker simply doesn't exist on Yahoo Finance
            if r.status_code == 404:
                logger.warning(f"quoteSummary 404 for {ticker} — skipping retries")
                return {}
            if r.status_code != 200:
                raise ValueError(f"HTTP {r.status_code}: {r.text[:200]}")
            data = r.json()
            result = data.get("quoteSummary", {}).get("result")
            if not result:
                raise ValueError(f"Empty result: {data}")
            merged = {}
            for section in result[0].values():
                if isinstance(section, dict):
                    merged.update(section)
            return merged
        except Exception as e:
            logger.warning(f"quoteSummary attempt {attempt + 1} failed for {ticker}: {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
    return {}


def _fetch_chart(ticker: str, period: str = "8mo") -> pd.DataFrame:
    """Fetch OHLCV history for one ticker via v8/finance/chart."""
    # Convert period string to range param Yahoo understands
    range_map = {"8mo": "1y", "6mo": "6mo", "1y": "1y", "5d": "5d", "1mo": "1mo"}
    yf_range = range_map.get(period, "1y")
    try:
        r = _session.get(
            _CHART_URL.format(ticker=ticker),
            params={"interval": "1d", "range": yf_range, "crumb": _crumb},
            timeout=15,
        )
        if r.status_code != 200:
            return pd.DataFrame()
        data = r.json()
        result = data.get("chart", {}).get("result")
        if not result:
            return pd.DataFrame()
        timestamps = result[0].get("timestamp", [])
        quotes = result[0].get("indicators", {}).get("quote", [{}])[0]
        closes = quotes.get("close", [])
        if not timestamps or not closes:
            return pd.DataFrame()
        df = pd.DataFrame({
            "Close": closes,
        }, index=pd.to_datetime(timestamps, unit="s", utc=True).tz_convert(None))
        return df.dropna(subset=["Close"])
    except Exception as e:
        logger.warning(f"Chart fetch failed for {ticker}: {e}")
        return pd.DataFrame()


def _extract_prices(df: pd.DataFrame) -> tuple[Optional[float], Optional[float], Optional[float]]:
    closes = df["Close"].dropna()
    if closes.empty:
        return None, None, None
    current = _safe_float(closes.iloc[-1])
    p3m = _safe_float(closes.iloc[max(0, len(closes) - 65)])
    p6m = _safe_float(closes.iloc[max(0, len(closes) - 130)])
    return current, p3m, p6m


def _build_fundamentals(ticker: str, info: dict) -> FundamentalsData:
    """Map Yahoo Finance quoteSummary fields to FundamentalsData."""
    result = FundamentalsData(ticker=ticker)

    result.name = info.get("longName") or info.get("shortName")
    result.sector = info.get("sector")
    result.industry = info.get("industry")
    result.country = info.get("country")
    result.currency = info.get("currency", "EUR")
    result.employees = _safe_int(info.get("fullTimeEmployees"))

    result.market_cap = _raw(info, "marketCap")
    result.price = _raw(info, "currentPrice") or _raw(info, "regularMarketPrice")

    result.pe_ratio = _raw(info, "trailingPE") or _raw(info, "forwardPE")
    result.pb_ratio = _raw(info, "priceToBook")
    result.ev_ebitda = _raw(info, "enterpriseToEbitda")

    free_cf = _raw(info, "freeCashflow")
    shares = _raw(info, "sharesOutstanding")
    if free_cf and shares and shares > 0 and free_cf > 0 and result.price:
        result.price_to_fcf = result.price / (free_cf / shares)

    result.revenue_growth_yoy = _raw(info, "revenueGrowth")
    result.eps_growth_yoy = _raw(info, "earningsGrowth")

    # FCF growth from cashflow statement
    try:
        cf_history = info.get("cashflowStatements", [])
        if len(cf_history) >= 2:
            fcf_curr = _raw(cf_history[0], "freeCashflow") or (
                (_raw(cf_history[0], "operatingCashflow") or 0) +
                (_raw(cf_history[0], "capitalExpenditures") or 0)
            )
            fcf_prev = _raw(cf_history[1], "freeCashflow") or (
                (_raw(cf_history[1], "operatingCashflow") or 0) +
                (_raw(cf_history[1], "capitalExpenditures") or 0)
            )
            if fcf_curr and fcf_prev and fcf_prev != 0:
                result.fcf_growth_yoy = (fcf_curr - fcf_prev) / abs(fcf_prev)
    except Exception:
        pass

    result.roe = _raw(info, "returnOnEquity")
    result.gross_margin = _raw(info, "grossMargins")

    de = _raw(info, "debtToEquity")
    result.debt_to_equity = de / 100 if de else None

    ebit = _raw(info, "ebit")
    total_debt = _raw(info, "totalDebt")
    total_equity = _raw(info, "totalStockholderEquity") or _raw(info, "bookValue")
    tax_rate = _raw(info, "effectiveTaxRate") or 0.25
    if ebit and total_equity and total_equity > 0:
        invested_capital = (total_debt or 0) + total_equity
        if invested_capital > 0:
            result.roic = (ebit * (1 - tax_rate)) / invested_capital

    interest_exp = _raw(info, "interestExpense")
    if ebit and interest_exp:
        result.interest_coverage = ebit / abs(interest_exp)

    result.volume_avg_30d = _raw(info, "averageVolume")

    return result


def _fetch_single(ticker: str) -> FundamentalsData:
    """Fetch fundamentals + price history for one ticker."""
    # Fundamentals
    info = _fetch_quote_summary(ticker)
    if not info:
        result = FundamentalsData(ticker=ticker, error="No data from quoteSummary")
    else:
        result = _build_fundamentals(ticker, info)

    # Price history
    hist = _fetch_chart(ticker)
    if not hist.empty:
        current, p3m, p6m = _extract_prices(hist)
        result.price = result.price or current
        result.price_3m_ago = p3m
        result.price_6m_ago = p6m

    return result


def batch_fetch(tickers: list[str]) -> dict[str, FundamentalsData]:
    """
    Fetch fundamentals + price history for all tickers sequentially.
    One ticker at a time with TICKER_SLEEP delay between calls.
    """
    results: dict[str, FundamentalsData] = {}
    for i, ticker in enumerate(tickers):
        logger.info(f"Fetching {i + 1}/{len(tickers)}: {ticker}")
        data = _fetch_single(ticker)
        if data.error:
            logger.warning(f"Error for {ticker}: {data.error}")
        results[ticker] = data
        if i < len(tickers) - 1:
            time.sleep(TICKER_SLEEP)
    return results


def get_market_reference_return(period_months: int = 6) -> Optional[float]:
    """Fetch CAC Small index return for relative momentum calculation."""
    try:
        df = _fetch_chart("^CACSML", period="8mo")
        if df is not None and not df.empty and len(df) > period_months * 20:
            closes = df["Close"].dropna()
            idx = max(0, len(closes) - period_months * 21)
            start = float(closes.iloc[idx])
            end = float(closes.iloc[-1])
            if start > 0:
                return (end - start) / start
    except Exception as e:
        logger.warning(f"Could not fetch CAC Small reference: {e}")
    return None
