"""Export the interactive story to a single self-contained ``docs/index.html``.

Run locally (needs ``plotly``; the choropleth also needs network for county
GeoJSON):

    make demo
    # or
    PYTHONPATH=src python -m build_site

Then enable GitHub Pages: repo Settings -> Pages -> Source: "Deploy from a
branch", branch ``main``, folder ``/docs``. The story goes live at
``https://jessieytho.github.io/fatality-risk-data-story/``. Put that URL at the
very top of the README.

The page embeds the interactive Plotly figures inline and inlines the two static
matplotlib figures (confidence intervals, rate stability) as base64 images, so
the single HTML file is fully self-contained and has no external asset paths.
"""
from __future__ import annotations

import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
FIGS = ROOT / "reports" / "figures"

PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fatality Risk Across the NYMTC Region (2019\u20132024)</title>
<script src="https://cdn.plot.ly/plotly-2.32.0.min.js" charset="utf-8"></script>
<style>
  :root {{
    --ink:#1b2733; --muted:#7c8a99; --accent:#3a6ea5; --danger:#c8443c;
    --rule:#e6eaee; --bg:#ffffff;
  }}
  * {{ box-sizing:border-box; }}
  body {{
    margin:0; background:var(--bg); color:var(--ink);
    font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
    line-height:1.6;
  }}
  .wrap {{ max-width:880px; margin:0 auto; padding:56px 24px 96px; }}
  header h1 {{ font-size:2.1rem; line-height:1.2; margin:0 0 .4em; letter-spacing:-.01em; }}
  .standfirst {{ font-size:1.18rem; color:#33414f; margin:0 0 1.6em; }}
  .tldr {{ background:#f7f9fb; border:1px solid var(--rule); border-radius:10px; padding:18px 22px; margin:0 0 2.4em; }}
  .tldr h2 {{ font-size:.78rem; text-transform:uppercase; letter-spacing:.09em; color:var(--muted); margin:0 0 .6em; }}
  .tldr ul {{ margin:0; padding-left:1.2em; }}
  .tldr li {{ margin:.35em 0; }}
  section {{ margin:0 0 3.2em; }}
  section h2 {{ font-size:1.42rem; margin:0 0 .35em; letter-spacing:-.01em; }}
  section p {{ margin:.2em 0 1.1em; }}
  .fig {{ border:1px solid var(--rule); border-radius:10px; padding:8px; margin:0 0 .6em; }}
  .fig img {{ width:100%; display:block; border-radius:6px; }}
  .caption {{ font-size:.86rem; color:var(--muted); margin:0 0 0; }}
  .danger {{ color:var(--danger); font-weight:600; }}
  footer {{ border-top:1px solid var(--rule); padding-top:18px; color:var(--muted); font-size:.9rem; }}
  a {{ color:var(--accent); }}
</style>
</head>
<body>
<div class="wrap">
<header>
  <h1>Fatality Risk Across the NYMTC Region (2019\u20132024)</h1>
  <p class="standfirst">Turning raw county crash counts into exposure-normalized
  fatality <em>rates</em> \u2014 with confidence intervals \u2014 to find where, and how
  reliably, road risk concentrates across ten New York counties.</p>
  <div class="tldr">
    <h2>Key findings</h2>
    <ul>
      <li>In the pandemic, <strong>all 10 counties' crash rates fell while 9 of 10 fatality rates rose</strong> (the Bronx by 143%): fewer crashes, deadlier ones.</li>
      <li>By 2024 the urban core \u2014 Bronx, Manhattan, Brooklyn \u2014 sits in the high-volume / high-risk quadrant, and did <strong>not</strong> revert after traffic recovered.</li>
      <li>Rates carry 95% Poisson intervals: Putnam's 2024 rate spans <strong>[0.34, 1.42]</strong> \u2014 its rank is statistically meaningless \u2014 while Suffolk's is the most reliable in the region.</li>
    </ul>
  </div>
</header>
{sections}
<footer>
  Data: county aggregates derived from ITSMR's Traffic Safety Statistical
  Repository (TSSR). Every figure is reproducible from <code>data/raw</code> via
  the <code>story</code> package. &nbsp;|&nbsp; Author: Jessie Ho.
</footer>
</div>
</body>
</html>
"""


def _plotly_section(heading: str, paragraph_html: str, fig, div_id: str, caption: str) -> str:
    div = fig.to_html(full_html=False, include_plotlyjs=False, div_id=div_id,
                      default_width="100%", config={"displayModeBar": False})
    return (f'<section><h2>{heading}</h2><p>{paragraph_html}</p>'
            f'<div class="fig">{div}</div><p class="caption">{caption}</p></section>')


def _image_section(heading: str, paragraph_html: str, png_name: str, caption: str) -> str:
    data = base64.b64encode((FIGS / png_name).read_bytes()).decode("ascii")
    return (f'<section><h2>{heading}</h2><p>{paragraph_html}</p>'
            f'<div class="fig"><img alt="{heading}" src="data:image/png;base64,{data}"></div>'
            f'<p class="caption">{caption}</p></section>')


def assemble(sections: list[str]) -> str:
    """Pure assembly step (testable without plotly)."""
    return PAGE_TEMPLATE.format(sections="\n".join(sections))


def main() -> None:
    from story import data, viz_plotly

    df = data.load_clean()
    sections = [
        _plotly_section(
            "1. Regional fatality pulse",
            "Mapping the normalized fatality rate from 2019 to 2024 shows lethality "
            "concentrating in the dense urban cores. Advance the slider to watch the "
            "pandemic-era jump appear in 2020. The <em>fatality pulse</em> is just this "
            "animation \u2014 the year-over-year movement of the fatality rate (deaths per "
            "100M VMT) across the map.",
            viz_plotly.fatality_pulse_map(df), "fig-pulse",
            "Fatality rate per 100M VMT by county. Drag the year slider."),
        _plotly_section(
            "2. Crash volume vs. fatality risk",
            "Crash rate against fatality rate, split into quadrants by the regional "
            "means. Here <em>fatality risk</em> means the fatality rate \u2014 lethality per "
            "unit of exposure \u2014 as distinct from crash <em>volume</em>, how often crashes "
            "occur. The top-right \u2014 high volume and high lethality \u2014 is what planners "
            "watch. The Bronx starts near the averages in 2019, is thrown upward in "
            "2020, and instead of returning settles into the high-risk quadrant.",
            viz_plotly.risk_matrix_animated(df), "fig-matrix",
            "Bubble size = fatality count. Press play or drag the slider."),
        _plotly_section(
            "3. Performance against a 2019 baseline",
            "Indexing each county to its own 2019 level shows trajectory rather than "
            "starting position. Across all ten counties the crash rate fell in 2020 "
            "while nine of ten fatality rates rose \u2014 the most robust pattern in the data.",
            viz_plotly.baseline_performance(df), "fig-baseline",
            "Percent change in fatality rate relative to each county's 2019 value."),
        _plotly_section(
            "4. Ranking volatility",
            "Per-year fatality-rate rank (1 = most lethal). The tangle from 2020\u20132022 "
            "shows the pandemic reshuffled the hierarchy. The Bronx moved 5\u21921\u21923\u21921\u21922\u21921 "
            "\u2014 a sharp shock then a persistently elevated level, not a slow climb \u2014 "
            "while Putnam's wild swings (8\u219210\u219210\u21925\u219210\u21927) come from tiny counts.",
            viz_plotly.ranking_bump(df), "fig-bump",
            "Rank 1 = highest fatality rate. Hover for values."),
        _image_section(
            "5. How fragile is the ranking? Rate uncertainty",
            "A rate is only as trustworthy as the count behind it. With 95% Poisson "
            "intervals attached, Putnam (n=9) spans nearly the whole table while Suffolk "
            "(n=118) is the tightest. <span class='danger'>Rare-event rates over small "
            "exposures should not be rank-ordered without uncertainty bounds.</span>",
            "fatality_rate_ci_2024.png",
            "2024 fatality rates with 95% Poisson (Byar) confidence intervals."),
        _plotly_section(
            "6. Recovery trajectories",
            "A connected scatter traces a county through risk space year by year. The "
            "Bronx illustrates persistence: shocked upward in 2020, it does not retrace "
            "its path as volume recovers but settles into a higher fatality-rate regime.",
            viz_plotly.recovery_trajectory(df, counties=("Bronx", "Suffolk", "Westchester")),
            "fig-traj", "Each point is a year; follow the line to read direction."),
        _image_section(
            "7. The small-denominator effect",
            "Generalizing Putnam: counties with few annual fatalities show the most "
            "volatile rates. This is why naive rankings of small counties mislead.",
            "rate_stability.png",
            "Median annual fatality count vs. coefficient of variation of the rate."),
        ("<section><h2>Scope</h2><p>These data are crash, serious-injury, and fatality "
         "counts and rates by county and year \u2014 with no information on speed, road "
         "geometry, weather, vehicle mix, or behavior. They show <em>where</em> fatal "
         "outcomes concentrate and how reliably, not <em>why</em>, and do not prescribe "
         "specific countermeasures: a speed-based remedy such as traffic calming cannot "
         "be justified from data that does not observe speed. Read the findings as "
         "priorities for further, crash-level investigation.</p></section>"),
    ]
    DOCS.mkdir(parents=True, exist_ok=True)
    out = DOCS / "index.html"
    out.write_text(assemble(sections), encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}  ({out.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main()
