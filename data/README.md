# Data

## Source and provenance

County-level traffic-safety figures for the ten counties of the New York
Metropolitan Transportation Council (NYMTC) planning region, covering calendar
years **2019–2024**.

The figures are derived from the **Traffic Safety Statistical Repository
(TSSR)** published by the **Institute for Traffic Safety Management and Research
(ITSMR)**. Crashes, serious injuries, and fatalities are reported as both annual
counts and rates **per 100 million vehicle miles travelled (VMT)**, the standard
federal exposure normalization.

## Availability and ethics

The committed file `raw/F_SI_C_Rates_Cleaned.csv` contains **only aggregated
county-by-year totals and rates**. It includes **no record-level crash data and
no personally identifiable information**. Aggregated public safety statistics of
this kind are appropriate to redistribute; no access-restricted or individual
-level source is included in this repository.

## File: `raw/F_SI_C_Rates_Cleaned.csv`

One row per county per year (10 counties × 6 years = 60 rows).

| Column  | Type  | Units            | Description                                            |
|---------|-------|------------------|--------------------------------------------------------|
| County  | str   | —                | County name, upper-case (e.g. `BRONX`, `KINGS`)        |
| Year    | int   | calendar year    | 2019–2024                                              |
| Cract   | float | count            | Total reported crashes                                 |
| Crart   | float | per 100M VMT     | Crash rate                                             |
| Kilct   | float | count            | Fatalities (persons killed)                            |
| Kilrt   | float | per 100M VMT     | Fatality rate                                          |
| Serct   | float | count            | Serious injuries                                       |
| Serrt   | float | per 100M VMT     | Serious-injury rate                                    |

The loader in `src/story/data.py` renames these to readable names
(`crash_count`, `crash_rate`, `fatality_count`, `fatality_rate`,
`serious_injury_count`, `serious_injury_rate`) and adds:

| Derived column      | Description                                                         |
|---------------------|---------------------------------------------------------------------|
| `fips`              | 5-digit county FIPS code (for the choropleth)                       |
| `county_label`      | Display name (e.g. `KINGS` → `Brooklyn`)                            |
| `exposure_100m_vmt` | Implied exposure in units of 100M VMT, recovered as `count / rate`  |

## Note on exposure recovery

Because each rate is `count / exposure` (per 100M VMT) and all three measures
share the same VMT denominator within a county-year, exposure is recovered
exactly: `exposure = crash_count / crash_rate`. Recovering exposure from the
crash measure (always positive) and from the fatality measure agrees to within
floating-point error, which both confirms the shared denominator and enables the
Poisson confidence intervals in `src/story/rates.py`.

## Regenerating processed outputs

There is no separate processed data file: the cleaning and derivation are
deterministic and applied in memory by `story.data.load_clean()`. Figures are
regenerated from the raw file with `make figures`.
