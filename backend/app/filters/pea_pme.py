"""
PEA-PME eligibility filter based on French tax law (Article 163 quinquies D CGI).

Key criteria:
1. Company domiciled in EU/EEA
2. Market cap ≤ €2 billion at time of investment
3. Fewer than 5,000 employees OR annual turnover ≤ €1.5 billion
4. Listed on a regulated EU market or SME growth market
5. Not in excluded sectors (banks, insurance underwriters, pure holding companies)
"""

from dataclasses import dataclass
from typing import Optional

# EU + EEA country codes (ISO 3166-1 alpha-2)
ELIGIBLE_COUNTRY_CODES = {
    # EU27
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR",
    "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL",
    "PL", "PT", "RO", "SK", "SI", "ES", "SE",
    # EEA (non-EU)
    "IS", "LI", "NO",
}

# Full country names as returned by Yahoo Finance assetProfile
ELIGIBLE_COUNTRY_NAMES = {
    "Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czech Republic",
    "Denmark", "Estonia", "Finland", "France", "Germany", "Greece", "Hungary",
    "Ireland", "Italy", "Latvia", "Lithuania", "Luxembourg", "Malta",
    "Netherlands", "Poland", "Portugal", "Romania", "Slovakia", "Slovenia",
    "Spain", "Sweden", "Iceland", "Liechtenstein", "Norway",
}

# Combined: accept both ISO codes and full names
ELIGIBLE_COUNTRIES = ELIGIBLE_COUNTRY_CODES | {n.upper() for n in ELIGIBLE_COUNTRY_NAMES}

# Sectors not eligible for PEA-PME
EXCLUDED_SECTORS = {
    "Banks",
    "Insurance",
    "Diversified Financials",
    "Real Estate Investment Trusts (REITs)",
    "Thrifts & Mortgage Finance",
}

# Max market cap for PEA-PME eligibility (€2 billion)
MAX_MARKET_CAP_EUR = 2_000_000_000

# Max employees for SME definition
MAX_EMPLOYEES = 5_000

# Max annual turnover for SME definition (€1.5 billion)
MAX_TURNOVER_EUR = 1_500_000_000


@dataclass
class EligibilityResult:
    eligible: bool
    reason: str


def check_pea_pme_eligible(
    country: Optional[str],
    market_cap: Optional[float],
    employees: Optional[int],
    sector: Optional[str],
    market: Optional[str] = None,
) -> EligibilityResult:
    """
    Check if a stock is eligible for the PEA-PME account.

    Args:
        country: ISO 3166-1 alpha-2 country code (e.g. "FR", "DE")
        market_cap: Market capitalization in EUR
        employees: Number of full-time employees
        sector: Yahoo Finance sector string
        market: Exchange market name

    Returns:
        EligibilityResult with eligible bool and human-readable reason
    """
    # 1. Country check (accepts ISO codes like "FR" and full names like "France")
    if country and country.strip().upper() not in ELIGIBLE_COUNTRIES:
        return EligibilityResult(
            eligible=False,
            reason=f"Country '{country}' not in EU/EEA"
        )

    # 2. Sector exclusions
    if sector and sector in EXCLUDED_SECTORS:
        return EligibilityResult(
            eligible=False,
            reason=f"Sector '{sector}' is excluded from PEA-PME"
        )

    # 3. Market cap check (must be ≤ €2B)
    if market_cap is not None and market_cap > MAX_MARKET_CAP_EUR:
        cap_b = market_cap / 1e9
        return EligibilityResult(
            eligible=False,
            reason=f"Market cap €{cap_b:.1f}B exceeds PEA-PME limit of €2B"
        )

    # 4. SME size check (employees)
    # If we have employee data and it exceeds threshold, note it but don't necessarily exclude
    # (company may still qualify if turnover is within limits — but we don't have turnover data from yfinance easily)
    # We apply a soft rule: if >5000 employees AND market cap >€1B, likely ineligible
    if employees is not None and employees > MAX_EMPLOYEES:
        if market_cap is not None and market_cap > 1_000_000_000:
            return EligibilityResult(
                eligible=False,
                reason=f"{employees:,} employees and market cap > €1B — likely exceeds SME definition"
            )

    return EligibilityResult(eligible=True, reason="Eligible for PEA-PME")
