"""Load and clean the NYMTC county safety-rate dataset.

The raw file ``F_SI_C_Rates_Cleaned.csv`` contains county-year crash, serious
injury, and fatality counts together with their rates per 100 million vehicle
miles travelled (VMT). Because every rate is ``count / exposure * 1e8`` and all
three measures share the same VMT denominator, the exposure can be recovered
exactly from any count/rate pair (see :func:`add_exposure`). That recovered
exposure is what lets :mod:`story.rates` attach Poisson confidence intervals to
each rate.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

# Raw -> human-readable column names.
RENAME_MAP = {
    "Cract": "crash_count",
    "Crart": "crash_rate",
    "Kilct": "fatality_count",
    "Kilrt": "fatality_rate",
    "Serct": "serious_injury_count",
    "Serrt": "serious_injury_rate",
}

# County -> 5-digit FIPS code, used for the choropleth map.
FIPS_MAP = {
    "BRONX": "36005", "KINGS": "36047", "NEW YORK": "36061",
    "QUEENS": "36081", "RICHMOND": "36085", "NASSAU": "36059",
    "SUFFOLK": "36103", "WESTCHESTER": "36119", "ROCKLAND": "36087",
    "PUTNAM": "36079",
}

# Friendly borough/county labels for display.
DISPLAY_NAME = {
    "BRONX": "Bronx", "KINGS": "Brooklyn", "NEW YORK": "Manhattan",
    "QUEENS": "Queens", "RICHMOND": "Staten Island", "NASSAU": "Nassau",
    "SUFFOLK": "Suffolk", "WESTCHESTER": "Westchester",
    "ROCKLAND": "Rockland", "PUTNAM": "Putnam",
}

DEFAULT_RAW = Path(__file__).resolve().parents[2] / "data" / "raw" / "F_SI_C_Rates_Cleaned.csv"


def load_raw(path: str | Path = DEFAULT_RAW) -> pd.DataFrame:
    """Read the raw CSV with no transformation other than typing.

    Parameters
    ----------
    path:
        Location of the raw CSV. Defaults to ``data/raw/F_SI_C_Rates_Cleaned.csv``.
    """
    df = pd.read_csv(path)
    df["County"] = df["County"].str.upper().str.strip()
    df["Year"] = df["Year"].astype(int)
    return df


def add_exposure(df: pd.DataFrame) -> pd.DataFrame:
    """Recover implied exposure (units of 100M VMT) from count and rate.

    ``rate = count / exposure`` (rate already expressed per 100M VMT), so
    ``exposure = count / rate``. Fatality counts can be zero, so exposure is
    recovered from the crash measure, which is always positive in this dataset.
    """
    out = df.copy()
    out["exposure_100m_vmt"] = out["crash_count"] / out["crash_rate"]
    return out


def load_clean(path: str | Path = DEFAULT_RAW) -> pd.DataFrame:
    """Return the analysis-ready frame.

    Adds readable column names, FIPS codes, display labels, and the recovered
    exposure column. This is the single entry point used by the notebook and by
    :mod:`story.rates` / :mod:`story.viz`.
    """
    df = (
        load_raw(path)
        .rename(columns=RENAME_MAP)
        .assign(
            fips=lambda d: d["County"].map(FIPS_MAP),
            county_label=lambda d: d["County"].map(DISPLAY_NAME),
        )
        .pipe(add_exposure)
        .sort_values(["County", "Year"])
        .reset_index(drop=True)
    )
    missing = df["fips"].isna()
    if missing.any():
        unknown = sorted(df.loc[missing, "County"].unique())
        raise ValueError(f"Counties without a FIPS mapping: {unknown}")
    return df


if __name__ == "__main__":
    d = load_clean()
    print(d.head())
    print(f"\n{d['County'].nunique()} counties x {d['Year'].nunique()} years = {len(d)} rows")
