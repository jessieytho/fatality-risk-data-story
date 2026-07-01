# Fatality Risk Across the NYMTC Region (2019–2024)

**Turning raw county crash counts into exposure-normalized fatality *rates* — with confidence intervals — to find where, and how reliably, road risk concentrates across ten New York counties.**

▶ **[View the live interactive story](https://jessieytho.github.io/fatality-risk-data-story/)**

![Crash volume vs. fatality risk](reports/figures/headline_risk_matrix.png)

## TL;DR

- During the pandemic, **all 10 counties saw crash rates fall while 9 of 10 saw fatality rates rise** (the Bronx by 143% from 2019→2020): fewer crashes, but markedly deadlier ones.
- By 2024 the dense urban core — **Bronx, Manhattan, Brooklyn** — occupies the high-volume / high-risk quadrant, and the elevated rates did **not** revert after traffic recovered.
- Rates carry **95% Poisson confidence intervals**. Putnam's 2024 fatality rate (0.75) has an interval of roughly **[0.34, 1.42]** — wide enough that its rank is statistically meaningless — while Suffolk's large counts give it the most reliable estimate in the region.
- Across counties, **fewer annual fatalities → noisier rate** (the rare-event / small-denominator problem), which is why naïve rankings of small counties mislead.

## Problem and approach

Standard safety reporting leans on raw crash counts, which mostly track how many vehicles are on the road. This project instead asks a *risk* question: once exposure is accounted for, where are crashes most lethal, and how confident can we be in that ordering?

The data are county-year crash, serious-injury, and fatality counts and rates per 100 million vehicle miles travelled (VMT), published in the Traffic Safety Statistical Repository (TSSR) by ITSMR, for the ten counties of the NYMTC planning region, 2019–2024. Two methodological choices do the analytical work:

1. **Exposure recovery.** Every rate equals `count / exposure` (per 100M VMT), and all three measures share one VMT denominator, so the exposure is reconstructed exactly from any count/rate pair.
2. **Uncertainty on rates.** Fatalities are rare counts, so each rate is treated as Poisson and given a Byar 95% confidence interval. This turns a point-estimate ranking into an honest one that shows which differences are real.

### Key terms

- **Fatality rate** — persons killed per 100 million vehicle miles travelled (VMT). Normalizing by VMT (exposure) makes counties comparable regardless of how much driving each one has.
- **Fatality risk** — shorthand for the fatality rate: how *lethal* travel is per unit of exposure, as opposed to crash *volume* (how *often* crashes occur). In the risk matrix the vertical axis is fatality risk and the horizontal axis is crash volume.
- **Regional fatality pulse** — the animated map of the county fatality rate across 2019–2024; "pulse" names watching that rate rise and fall across the region year by year.

### Scope and limitations

These data are crash, serious-injury, and fatality **counts and rates by county and year** — nothing more. There is no information on speed, road type or geometry, weather, vehicle mix, demographics, or driver behavior. The analysis can therefore show *where* fatal outcomes concentrate and how reliably, but **not *why***, and it does not prescribe specific countermeasures: a speed-based remedy such as traffic calming cannot be justified from data that does not observe speed. Findings are best read as priorities for further, crash-level investigation.

## Results

**The pandemic inversion — the most robust finding.**

![Pandemic inversion](reports/figures/pandemic_inversion.png)

Every county's crash rate dropped in 2020; nearly every fatality rate climbed. Emptier roads produced fewer but deadlier crashes.

**The ranking is fragile — uncertainty matters.**

![Fatality rate confidence intervals](reports/figures/fatality_rate_ci_2024.png)

Sorting 2024 fatality rates with their confidence intervals shows how much the intervals overlap. Putnam (n = 9 deaths) has the widest interval and an essentially undefined rank; Suffolk (n = 118) the tightest and most trustworthy.

**Why small counties mislead.**

![Rate stability](reports/figures/rate_stability.png)

Counties with few annual fatalities show the most volatile rates — the small-denominator effect behind Putnam's apparent year-to-year swings.

A fuller, interactive walk-through — including the animated choropleth pulse map, the animated risk matrix, the ranking bump chart, and county recovery trajectories — is in [`notebooks/01_data_story.ipynb`](notebooks/01_data_story.ipynb).

## Reproduce this

From a clean clone (Python 3.11 or 3.12):

```bash
make all          # setup + regenerate every static figure
```

or step by step:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src python -m make_figures      # writes reports/figures/*.png
jupyter lab notebooks/01_data_story.ipynb  # interactive Plotly story
```

The static figure pipeline (`make figures`) is deterministic and needs **no network**. The interactive choropleth map in the notebook fetches county GeoJSON from a public CDN, so it needs network access; every other figure is offline.

### Publish the live demo

```bash
make demo     # writes a self-contained docs/index.html
```

Then in the repo's **Settings → Pages**, set the source to "Deploy from a branch," branch `main`, folder `/docs`. The story goes live at `https://jessieytho.github.io/fatality-risk-data-story/` (already linked at the top of this README).

## Repository structure

```
fatality-risk-data-story/
├── README.md
├── LICENSE                      # MIT
├── requirements.txt             # pinned
├── Makefile                     # one-command reproduction
├── data/
│   ├── raw/F_SI_C_Rates_Cleaned.csv   # public TSSR-derived county-year panel
│   └── README.md                # data dictionary + provenance + availability
├── src/
│   ├── make_figures.py          # regenerates reports/figures/*.png
│   ├── build_site.py            # exports the interactive story to docs/index.html
│   └── story/
│       ├── data.py              # load, clean, recover exposure
│       ├── rates.py             # Poisson CIs, rank, rate-stability  (analytical layer)
│       ├── viz.py               # static matplotlib figures (canonical)
│       └── viz_plotly.py        # interactive Plotly figures (notebook / live demo)
├── notebooks/
│   └── 01_data_story.ipynb      # the narrative, top to bottom, calls into src/
├── reports/
│   └── figures/                 # exported PNGs used above
└── docs/
    ├── index.html               # the live demo (GitHub Pages, built by build_site.py)
    └── methods.md               # rate + confidence-interval derivation
```

## Data

County-level aggregates derived from the **Traffic Safety Statistical Repository (TSSR)**, ITSMR (Institute for Traffic Safety Management and Research). Counts and rates per 100M VMT, 2019–2024, ten NYMTC-region counties. The committed file contains **only aggregated county-year figures — no record-level or personally identifiable data.** See [`data/README.md`](data/README.md) for the full data dictionary, provenance, and availability statement.

## Tech stack

Python 3.11–3.12 · pandas · numpy · matplotlib · plotly. Formatted with **black** and linted with **ruff**.

## Author

**Jessie Ho** — Transportation data analyst · forecasting & predictive modeling
Contact: [@jessieytho](https://github.com/jessieytho)
