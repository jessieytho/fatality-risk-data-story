"""Interactive Plotly figures: the animated, explorable version of the story.

These power ``notebooks/01_data_story.ipynb`` and the exported HTML live demo.
They are kept separate from the static matplotlib figures in :mod:`story.viz`
so the README/reports pipeline stays dependency-light and network-free, while
the interactive narrative keeps the Plotly tooling the project was built on.

The choropleth map (:func:`fatality_pulse_map`) fetches county GeoJSON from the
Plotly datasets CDN and therefore needs network access; every other figure is
offline.
"""
from __future__ import annotations

import json
import urllib.request

import plotly.express as px
import plotly.graph_objects as go

from story import rates

GEOJSON_URL = "https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json"

# One color per county, reused across every figure for visual continuity.
COUNTY_COLORS = {
    "Bronx": "#c8443c", "Putnam": "#e07b39", "Brooklyn": "#3a6ea5",
    "Manhattan": "#5aa9c9", "Suffolk": "#e0a92e", "Queens": "#6a8caf",
    "Nassau": "#8aa9b8", "Staten Island": "#9aa7b5",
    "Rockland": "#b5b5b5", "Westchester": "#2f7d5b",
}

_TEMPLATE = "plotly_white"


def _load_geojson() -> dict:
    with urllib.request.urlopen(GEOJSON_URL, timeout=30) as resp:
        return json.load(resp)


def fatality_pulse_map(df) -> go.Figure:
    """Animated choropleth of fatality rate by county, 2019-2024. Needs network.

    The color range is pinned to the global min/max across all years so the scale
    is identical in every frame (otherwise the animation re-anchors the color
    axis per year and the same rate reads as a different color). The map is framed
    by ``fitbounds="locations"`` alone \u2014 no ``scope="usa"``, which would impose the
    whole-country USA-Albers extent and mis-frame this small regional set.
    """
    counties = _load_geojson()
    cmin, cmax = float(df["fatality_rate"].min()), float(df["fatality_rate"].max())
    fig = px.choropleth(
        df, geojson=counties, locations="fips", color="fatality_rate",
        animation_frame="Year", hover_name="county_label",
        color_continuous_scale="OrRd", range_color=(cmin, cmax),
        labels={"fatality_rate": "Fatality rate (per 100M VMT)"},
        title="Regional fatality pulse: fatality rate by county (2019\u20132024)",
    )
    # Belt-and-suspenders: also pin cmin/cmax on every animation frame's trace,
    # so no plotly version can rescale color per frame.
    fig.update_coloraxes(cmin=cmin, cmax=cmax)
    for fr in fig.frames:
        for tr in fr.data:
            tr.update(zmin=cmin, zmax=cmax)
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(template=_TEMPLATE, margin=dict(l=0, r=0, t=60, b=0))
    return fig


def risk_matrix_animated(df) -> go.Figure:
    """Animated crash-rate vs fatality-rate quadrant matrix, sized by fatality count."""
    avg_crash = df["crash_rate"].mean()
    avg_fat = df["fatality_rate"].mean()
    fig = px.scatter(
        df, x="crash_rate", y="fatality_rate", animation_frame="Year",
        animation_group="county_label", size="fatality_count", color="county_label",
        color_discrete_map=COUNTY_COLORS, hover_name="county_label",
        size_max=42, template=_TEMPLATE,
        labels={"crash_rate": "Crash rate (per 100M VMT)",
                "fatality_rate": "Fatality rate (per 100M VMT)", "county_label": "County"},
        title="Crash volume vs. fatality risk (drag the slider to watch counties migrate)",
    )
    fig.add_hline(y=avg_fat, line_dash="dash", line_color="#7c8a99")
    fig.add_vline(x=avg_crash, line_dash="dash", line_color="#7c8a99")
    return fig


def baseline_performance(df, base_year: int = 2019) -> go.Figure:
    """Annual fatality rate as percent change from a pre-pandemic baseline year."""
    base = df[df["Year"] == base_year].set_index("county_label")["fatality_rate"]
    d = df.copy()
    d["pct_vs_base"] = (d["fatality_rate"] / d["county_label"].map(base) - 1.0) * 100.0
    fig = px.line(
        d, x="Year", y="pct_vs_base", color="county_label",
        color_discrete_map=COUNTY_COLORS, markers=True, template=_TEMPLATE,
        labels={"pct_vs_base": f"% change in fatality rate vs. {base_year}", "county_label": "County"},
        title=f"Performance against a {base_year} baseline",
    )
    fig.add_hline(y=0, line_color="#7c8a99")
    return fig


def ranking_bump(df) -> go.Figure:
    """Bump chart of fatality-rate rank over time (rank 1 = most lethal)."""
    d = rates.fatality_rank(df).sort_values(["Year", "fatality_rank"])
    order_2024 = (
        d[d["Year"] == 2024].sort_values("fatality_rank")["county_label"].tolist()
    )
    fig = px.line(
        d, x="Year", y="fatality_rank", color="county_label", markers=True,
        color_discrete_map=COUNTY_COLORS, category_orders={"county_label": order_2024},
        template=_TEMPLATE, hover_name="county_label",
        labels={"fatality_rank": "Rank (1 = most lethal)", "county_label": "County"},
        title="Safety ranking volatility (2019\u20132024)",
    )
    fig.update_yaxes(autorange="reversed", dtick=1)
    return fig


def recovery_trajectory(df, counties=("Bronx", "Suffolk", "Westchester")) -> go.Figure:
    """Connected scatter (phase plot) tracing selected counties through risk space."""
    avg_crash = df["crash_rate"].mean()
    avg_fat = df["fatality_rate"].mean()
    d = df[df["county_label"].isin(counties)].sort_values(["county_label", "Year"])
    fig = px.line(
        d, x="crash_rate", y="fatality_rate", color="county_label", text="Year",
        markers=True, color_discrete_map=COUNTY_COLORS, template=_TEMPLATE,
        labels={"crash_rate": "Crash rate (per 100M VMT)",
                "fatality_rate": "Fatality rate (per 100M VMT)", "county_label": "County"},
        title="Recovery trajectories through risk space (2019\u20132024)",
    )
    fig.update_traces(textposition="top center")
    fig.add_hline(y=avg_fat, line_dash="dash", line_color="#7c8a99")
    fig.add_vline(x=avg_crash, line_dash="dash", line_color="#7c8a99")
    return fig
