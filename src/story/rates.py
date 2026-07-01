"""Exposure-normalized rates, Poisson confidence intervals, and rate stability.

This is the analytical layer of the project. A fatality *rate* is a ratio of a
rare count to an exposure, so two counties with identical point estimates can
carry very different amounts of uncertainty. The functions here make that
uncertainty explicit:

* :func:`byar_poisson_ci` attaches an exact-ish Poisson confidence interval to a
  count, which propagates to a rate confidence interval.
* :func:`rate_stability` summarizes how noisy each county's rate is, and ties
  that noise back to the size of its typical count (the small-denominator
  problem behind Putnam's volatile ranking).

Counts are treated as Poisson because crashes/fatalities are rare events
accumulating over a fixed exposure window, which is the standard basis for
exposure-normalized rate estimation.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# Two-sided 95% normal quantile.
Z_95 = 1.959963984540054


def byar_poisson_ci(
    count: np.ndarray | pd.Series | float,
    exposure: np.ndarray | pd.Series | float,
    scale: float = 1.0,
    z: float = Z_95,
) -> tuple[np.ndarray, np.ndarray]:
    """Byar's approximation to the exact Poisson confidence interval for a rate.

    Byar's method is a closed-form, highly accurate approximation to the exact
    (gamma) Poisson interval, standard in epidemiology for rare-event rates. It
    behaves sensibly for small counts, where a normal approximation would be
    badly off (and can produce negative lower bounds).

    Parameters
    ----------
    count:
        Observed event count (e.g. fatalities).
    exposure:
        Exposure denominator in the same units the ``scale`` expresses
        (here, 100M VMT).
    scale:
        Multiplier applied to ``count / exposure``. Use ``1.0`` when the
        exposure is already in 100M-VMT units (rates come out per 100M VMT).
    z:
        Normal quantile for the desired two-sided level (default 95%).

    Returns
    -------
    (low, high):
        Lower and upper confidence bounds on the rate.

    Notes
    -----
    For ``count == 0`` the lower bound is defined as 0.
    """
    count = np.asarray(count, dtype=float)
    exposure = np.asarray(exposure, dtype=float)

    with np.errstate(divide="ignore", invalid="ignore"):
        low_count = count * (1.0 - 1.0 / (9.0 * count) - z / (3.0 * np.sqrt(count))) ** 3
    low_count = np.where(count == 0, 0.0, low_count)
    high_count = (count + 1.0) * (
        1.0 - 1.0 / (9.0 * (count + 1.0)) + z / (3.0 * np.sqrt(count + 1.0))
    ) ** 3

    low = scale * low_count / exposure
    high = scale * high_count / exposure
    return low, high


def with_fatality_ci(df: pd.DataFrame, scale: float = 1.0) -> pd.DataFrame:
    """Add ``fatality_rate_lo``/``fatality_rate_hi``/``fatality_ci_width`` columns.

    Expects the cleaned frame from :func:`story.data.load_clean` (needs
    ``fatality_count`` and ``exposure_100m_vmt``).
    """
    out = df.copy()
    lo, hi = byar_poisson_ci(out["fatality_count"], out["exposure_100m_vmt"], scale=scale)
    out["fatality_rate_lo"] = lo
    out["fatality_rate_hi"] = hi
    out["fatality_ci_width"] = hi - lo
    return out


def fatality_rank(df: pd.DataFrame) -> pd.DataFrame:
    """Add a per-year fatality-rate rank (1 = highest/most lethal)."""
    out = df.copy()
    out["fatality_rank"] = (
        out.groupby("Year")["fatality_rate"].rank(method="min", ascending=False).astype(int)
    )
    return out


def rate_stability(df: pd.DataFrame) -> pd.DataFrame:
    """Per-county rate-stability summary: median count vs. coefficient of variation.

    The coefficient of variation (CV = std / mean) of a county's fatality rate
    over the panel measures how much the rate bounces around. Counties with
    small typical counts have noisier rates; this function returns both so the
    relationship is visible.
    """
    g = (
        df.groupby("county_label")
        .agg(
            median_fatality_count=("fatality_count", "median"),
            mean_fatality_rate=("fatality_rate", "mean"),
            std_fatality_rate=("fatality_rate", "std"),
        )
        .assign(cv_fatality_rate=lambda d: d["std_fatality_rate"] / d["mean_fatality_rate"])
        .sort_values("median_fatality_count")
    )
    return g.reset_index()


def pandemic_shift(df: pd.DataFrame, base_year: int = 2019, shock_year: int = 2020) -> pd.DataFrame:
    """Percent change in crash rate and fatality rate from ``base_year`` to ``shock_year``.

    Quantifies the "empty roads, deadlier crashes" inversion: crash rate down,
    fatality rate up.
    """
    wide = df[df["Year"].isin([base_year, shock_year])].pivot(
        index="county_label", columns="Year", values=["crash_rate", "fatality_rate"]
    )
    out = pd.DataFrame(index=wide.index)
    out["crash_rate_pct_change"] = (
        wide[("crash_rate", shock_year)] / wide[("crash_rate", base_year)] - 1.0
    ) * 100.0
    out["fatality_rate_pct_change"] = (
        wide[("fatality_rate", shock_year)] / wide[("fatality_rate", base_year)] - 1.0
    ) * 100.0
    return out.reset_index().sort_values("fatality_rate_pct_change", ascending=False)


if __name__ == "__main__":
    from story.data import load_clean

    d = with_fatality_ci(fatality_rank(load_clean()))
    cols = ["county_label", "Year", "fatality_count", "fatality_rate",
            "fatality_rate_lo", "fatality_rate_hi", "fatality_rank"]
    print(d[d["Year"] == 2024][cols].round(3).to_string(index=False))
