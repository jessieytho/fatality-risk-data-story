"""Regenerate every static figure used in the README.

Run from the repo root with the package on the path:

    PYTHONPATH=src python -m make_figures

or via ``make figures``. Deterministic and network-free.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless, reproducible

from story import data, viz  # noqa: E402

FIG_DIR = Path(__file__).resolve().parents[1] / "reports" / "figures"

FIGURES = {
    "headline_risk_matrix.png": lambda df: viz.risk_matrix(df, year=2024),
    "pandemic_inversion.png": lambda df: viz.pandemic_inversion(df),
    "fatality_rate_ci_2024.png": lambda df: viz.fatality_rate_ci(df, year=2024),
    "rate_stability.png": lambda df: viz.stability_scatter(df),
}


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    df = data.load_clean()
    for name, builder in FIGURES.items():
        fig = builder(df)
        out = FIG_DIR / name
        fig.savefig(out, dpi=150, bbox_inches="tight")
        print(f"wrote {out.relative_to(FIG_DIR.parents[1])}")


if __name__ == "__main__":
    main()
