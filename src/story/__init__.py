"""Reusable analysis code for the NYMTC fatality-risk data story.

Modules
-------
data
    Load and clean the county-year safety-rate panel; recover VMT exposure.
rates
    Exposure-normalized rates, Poisson confidence intervals, rank, and
    rate-stability diagnostics (the analytical layer).
viz
    Static matplotlib figures for the README (canonical, dependency-light).
viz_plotly
    Interactive Plotly versions that power the notebook and live demo.
"""

__all__ = ["data", "rates", "viz"]
__version__ = "1.0.0"
