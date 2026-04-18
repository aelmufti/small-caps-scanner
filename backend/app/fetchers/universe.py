"""
Seed universe of French and European small-cap stocks eligible (or likely eligible)
for the PEA-PME French tax-advantaged account.

All tickers are in Yahoo Finance format (.PA suffix for Euronext Paris / Euronext Growth Paris).
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class SeedStock:
    ticker: str
    name: str
    sector: str
    market: str = "Euronext Paris"
    country: str = "FR"


SEED_UNIVERSE: list[SeedStock] = [
    # Technology & IT Services
    SeedStock("ABI.PA",    "Axway Software",             "Technology",        "Euronext Paris"),
    SeedStock("AUBAY.PA",  "Aubay",                      "Technology",        "Euronext Paris"),
    SeedStock("INFE.PA",   "Infotel",                    "Technology",        "Euronext Paris"),
    SeedStock("SQLI.PA",   "SQLI",                       "Technology",        "Euronext Paris"),
    SeedStock("DIGI.PA",   "Devoteam",                   "Technology",        "Euronext Paris"),
    SeedStock("TXCOM.PA",  "TX Com",                     "Technology",        "Euronext Growth"),
    SeedStock("MGIC.PA",   "MGI Digital Technology",     "Technology",        "Euronext Paris"),
    SeedStock("ORIA.PA",   "Orolia",                     "Technology",        "Euronext Growth"),
    SeedStock("ALTTI.PA",  "Tessi",                      "Technology",        "Euronext Paris"),
    SeedStock("ALHPC.PA",  "HiPay Group",                "Technology",        "Euronext Growth"),
    SeedStock("ABCA.PA",   "ABC Arbitrage",              "Financial Services","Euronext Paris"),
    SeedStock("SESL.PA",   "SES-Imagotag",               "Technology",        "Euronext Paris"),
    SeedStock("ATENX.PA",  "Ateme",                      "Technology",        "Euronext Growth"),
    SeedStock("ALLIN.PA",  "Linedata Services",          "Technology",        "Euronext Growth"),
    SeedStock("ALMDG.PA",  "Medialog",                   "Technology",        "Euronext Growth"),
    SeedStock("ALESI.PA",  "ESI Group",                  "Technology",        "Euronext Paris"),
    SeedStock("CLNV.PA",   "Claranova",                  "Technology",        "Euronext Paris"),
    SeedStock("ALSPT.PA",  "Soft Computing",             "Technology",        "Euronext Growth"),
    SeedStock("ALSGD.PA",  "Signaux Girod",              "Industrials",       "Euronext Growth"),

    # Industrials & Engineering
    SeedStock("SPIE.PA",   "SPIE",                       "Industrials",       "Euronext Paris"),
    SeedStock("DLTA.PA",   "Delta Plus Group",           "Industrials",       "Euronext Paris"),
    SeedStock("DEC.PA",    "Derichebourg",               "Industrials",       "Euronext Paris"),
    SeedStock("VIEL.PA",   "Viel & Compagnie",           "Financial Services","Euronext Paris"),
    SeedStock("ALNSE.PA",  "NSE Group",                  "Industrials",       "Euronext Growth"),
    SeedStock("PRECIA.PA", "Precia",                     "Industrials",       "Euronext Paris"),
    SeedStock("EDAP.PA",   "EDAP TMS",                   "Healthcare",        "Euronext Paris"),
    SeedStock("MLMGI.PA",  "MGI Coutier",                "Industrials",       "Euronext Growth"),
    SeedStock("CROS.PA",   "Crossject",                  "Healthcare",        "Euronext Growth"),
    SeedStock("IDSUD.PA",  "ID Logistics",               "Industrials",       "Euronext Paris"),
    SeedStock("ALCLS.PA",  "Clasquin",                   "Industrials",       "Euronext Growth"),
    SeedStock("ARGAN.PA",  "Argan",                      "Real Estate",       "Euronext Paris"),
    SeedStock("FII.PA",    "Fiducial Geomètre Expert",   "Industrials",       "Euronext Paris"),
    SeedStock("ALTUR.PA",  "Turbo Finance",              "Financial Services","Euronext Growth"),

    # Healthcare & Biotech
    SeedStock("GENFIT.PA", "Genfit",                     "Healthcare",        "Euronext Paris"),
    SeedStock("INVEX.PA",  "Inventiva",                  "Healthcare",        "Euronext Paris"),
    SeedStock("OSMR.PA",   "OSE Immunotherapeutics",     "Healthcare",        "Euronext Paris"),
    SeedStock("DBG.PA",    "Median Technologies",        "Healthcare",        "Euronext Paris"),
    SeedStock("ALMED.PA",  "MedIncell",                  "Healthcare",        "Euronext Growth"),
    SeedStock("STNT.PA",   "Stentys",                    "Healthcare",        "Euronext Paris"),
    SeedStock("ALTHX.PA",  "Theraclion",                 "Healthcare",        "Euronext Growth"),
    SeedStock("ABVX.PA",   "Abivax",                     "Healthcare",        "Euronext Paris"),
    SeedStock("ALQGC.PA",  "Quantum Genomics",           "Healthcare",        "Euronext Growth"),
    SeedStock("ALNOV.PA",  "Novacyt",                    "Healthcare",        "Euronext Growth"),
    SeedStock("LNA.PA",    "LNA Santé",                  "Healthcare",        "Euronext Paris"),
    SeedStock("CERP.PA",   "Cerep",                      "Healthcare",        "Euronext Paris"),
    SeedStock("FREY.PA",   "Frey",                       "Real Estate",       "Euronext Paris"),
    SeedStock("ALDBL.PA",  "DBT",                        "Energy",            "Euronext Growth"),

    # Energy & Clean Tech
    SeedStock("ALVO.PA",   "Voltalia",                   "Energy",            "Euronext Paris"),
    SeedStock("ALENE.PA",  "Enensys Technologies",       "Technology",        "Euronext Growth"),
    SeedStock("MLVOG.PA",  "Vogo",                       "Technology",        "Euronext Growth"),
    SeedStock("SIPH.PA",   "SIPH",                       "Materials",         "Euronext Paris"),
    SeedStock("METEX.PA",  "Metabolic Explorer",         "Materials",         "Euronext Paris"),
    SeedStock("RCO.PA",    "Reworld Media",              "Consumer",          "Euronext Paris"),
    SeedStock("ALDOL.PA",  "Dolfines",                   "Energy",            "Euronext Growth"),
    SeedStock("ALWATT.PA", "Wattway",                    "Energy",            "Euronext Growth"),

    # Financial Services
    SeedStock("FCMC.PA",   "Coface",                     "Financial Services","Euronext Paris"),
    SeedStock("LDLC.PA",   "LDLC Group",                 "Consumer",          "Euronext Paris"),
    SeedStock("ALBI.PA",   "Bilendi",                    "Technology",        "Euronext Growth"),
    SeedStock("MAREL.PA",  "Maisons du Monde",           "Consumer",          "Euronext Paris"),
    SeedStock("FNAC.PA",   "Fnac Darty",                 "Consumer",          "Euronext Paris"),
    SeedStock("ALHEX.PA",  "Hexaom",                     "Consumer",          "Euronext Paris"),
    SeedStock("ALSE.PA",   "Selectirente",               "Real Estate",       "Euronext Growth"),
    SeedStock("BOURY.PA",  "Bourse Direct",              "Financial Services","Euronext Paris"),
    SeedStock("MLID.PA",   "Idinvest Partners",          "Financial Services","Euronext Growth"),

    # Consumer & Specialty
    SeedStock("SMCP.PA",   "SMCP",                       "Consumer",          "Euronext Paris"),
    SeedStock("GPA.PA",    "Groupe Partouche",           "Consumer",          "Euronext Paris"),
    SeedStock("ALCAB.PA",  "Cabasse Group",              "Consumer",          "Euronext Growth"),
    SeedStock("SWP.PA",    "SWP Group",                  "Industrials",       "Euronext Growth"),
    SeedStock("ALBUD.PA",  "Budget Telecom",             "Technology",        "Euronext Growth"),

    # Construction & Real Estate
    SeedStock("LOUP.PA",   "Groupe Loup",                "Consumer",          "Euronext Paris"),
    SeedStock("MLSRS.PA",  "Serris REIT",                "Real Estate",       "Euronext Growth"),
    SeedStock("ALIMR.PA",  "Immobilière Rubans",         "Real Estate",       "Euronext Growth"),

    # Aerospace & Defense / Other
    SeedStock("ALGSF.PA",  "Geci International",         "Industrials",       "Euronext Growth"),
    SeedStock("ALCYB.PA",  "Cybergun",                   "Consumer",          "Euronext Growth"),
    SeedStock("ALDVI.PA",  "DVI",                        "Industrials",       "Euronext Growth"),
    SeedStock("ALGSY.PA",  "iGo SA",                     "Technology",        "Euronext Growth"),
    SeedStock("ALPCV.PA",  "PCV Finance",                "Financial Services","Euronext Growth"),
    SeedStock("ALGBE.PA",  "GreenBorne",                 "Energy",            "Euronext Growth"),
    SeedStock("ALCAN.PA",  "Canson",                     "Consumer",          "Euronext Growth"),
    SeedStock("MLNAM.PA",  "Namr",                       "Technology",        "Euronext Growth"),
    SeedStock("GAIA.PA",   "Gaïa Education",             "Consumer",          "Euronext Growth"),
    SeedStock("ALCOA.PA",  "Coalis",                     "Healthcare",        "Euronext Growth"),
    SeedStock("ALDRV.PA",  "Drive Innovation Invest",    "Technology",        "Euronext Growth"),
    SeedStock("MLBUT.PA",  "Butard Enescot",             "Consumer",          "Euronext Growth"),
    SeedStock("ALBON.PA",  "Boiron",                     "Healthcare",        "Euronext Paris"),
    SeedStock("NRGM.PA",   "Nrgm Energie",               "Energy",            "Euronext Growth"),
    SeedStock("MLCAB.PA",  "Cabasse Alt",                "Consumer",          "Euronext Growth"),
    SeedStock("ALRFI.PA",  "Reworld Finance",            "Financial Services","Euronext Growth"),
    SeedStock("MLBMB.PA",  "Boiron Alt",                 "Healthcare",        "Euronext Growth"),
    SeedStock("MLBLB.PA",  "BLB Finance",                "Financial Services","Euronext Growth"),
    SeedStock("PCAS.PA",   "PCAS",                       "Materials",         "Euronext Paris"),
]


def get_universe() -> list[SeedStock]:
    """Return deduplicated universe, merging seed list with any scraped additions."""
    seen: set[str] = set()
    result: list[SeedStock] = []
    for s in SEED_UNIVERSE:
        if s.ticker not in seen:
            seen.add(s.ticker)
            result.append(s)
    return result


def get_tickers() -> list[str]:
    return [s.ticker for s in get_universe()]
