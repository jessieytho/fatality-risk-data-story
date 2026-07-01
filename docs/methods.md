# Methods

A plain-language description of the two analytical steps that take this project
beyond charting: recovering exposure, and attaching uncertainty to rare-event
rates.

## 1. Exposure-normalized rates

A raw fatality count mostly reflects how much driving happens in a county, not
how dangerous that driving is. To compare risk, counts are normalized by
exposure — vehicle miles travelled (VMT):

```
rate = (count / exposure) × 100,000,000      # deaths per 100 million VMT
```

The dataset already provides these rates. Crucially, the crash, serious-injury,
and fatality rates within a county-year all use the **same** VMT denominator, so
the exposure can be reconstructed:

```
exposure_100m_vmt = crash_count / crash_rate = fatality_count / fatality_rate
```

Computing exposure from the crash measure and from the fatality measure agrees
to ~1e-14, confirming the shared denominator. Recovering exposure is what makes
the next step possible.

## 2. Poisson confidence intervals (Byar's method)

Fatalities are rare events accumulating over a fixed exposure, which is well
modeled as a Poisson process. The uncertainty in a rate therefore comes almost
entirely from the uncertainty in the count. A county with 9 deaths and a county
with 118 deaths can report the same rate while carrying very different
reliability.

We use **Byar's approximation** to the exact Poisson interval — a closed-form,
highly accurate method standard in epidemiology for rare-event rates. For an
observed count `c` and exposure `E`, the two-sided `(1 − α)` bounds on the count
are

```
lower_count = c · (1 − 1/(9c) − z/(3√c))³
upper_count = (c+1) · (1 − 1/(9(c+1)) + z/(3√(c+1)))³
```

where `z` is the standard-normal quantile (1.96 for 95%). Dividing by exposure
gives the rate bounds. For `c = 0` the lower bound is defined as 0.

Byar's method is preferred over a normal (Wald) approximation here because, at
the small counts seen in Putnam (4–12 deaths/year), the Wald interval is badly
miscalibrated and can even go negative. See `src/story/rates.py::byar_poisson_ci`.

## 3. Rate stability and the small-denominator effect

To generalize the Putnam observation, each county's rate volatility is summarized
by the coefficient of variation (CV = std / mean) of its fatality rate over the
six years, plotted against its median annual fatality count. Counties with small
typical counts show systematically higher CV — a direct, visual statement of why
ranking rare-event rates without uncertainty is unsafe.

## Why this matters for the ranking

The headline consequence: a per-year *rank* of fatality rates looks decisive but
hides overlapping confidence intervals. In 2024, Putnam's interval spans roughly
[0.34, 1.42] per 100M VMT, overlapping most of the region, so its rank carries
essentially no information. Reporting intervals — or pooling small counties
across years — is the correct remedy, and is the same exposure-normalization
discipline that underlies small-area crash-rate estimation generally.
