# Peak-hour bus running time in Astana: a CTS analytics case

**Decision:** In the 2024 observations for routes 10, 12 and 46, median stop-to-stop running time was higher in the two predefined peak windows than at other observed times. The matched difference was **+12.80 seconds per segment** (95% CI: 10.00–15.59; paired t-test, 54 dates, p = 1.48×10⁻¹²). The share of stop events with positive dwell was also higher, but by only **0.68 percentage points**. These are historical associations, not proof that road congestion alone caused the increase.

## Business problem and bottleneck

Astana’s congestion creates a service-planning problem for **City Transportation Systems LLP (CTS)**, the city’s public-transport management operator. CTS states that it operates a passenger-transport dispatch centre and an intelligent transport system. Its official activity page reports a maximum passenger-flow figure of 950,000 trips and notes additional bus lanes. Public reporting also describes daily traffic queues in Astana and recurring morning and evening rush-hour windows. The Astana Times reported an Astana traffic-index score of 128.3 and a 34.3-minute average commute in 2025. [1] [2] [3] [4]

The process is: **dispatch → bus runs between stops → stop dwell/boarding → destination**. The tested bottleneck is the **stop-to-stop running step during peak windows**. It is a specific operating stage, not “the whole transport system.” The public GPS-derived dataset covers three high-frequency routes, including routes 10 and 12, and records observed running and dwell times for 19,769 trips. [5]

### Public evidence behind the case

| Public source | What it supports | What it does not establish |
|---|---|---|
| [1] CTS official activity page | CTS's passenger-transport dispatch centre, intelligent transport system, route changes and bus-lane activity: the operating context for a schedule-planning case. | It does not report the measured peak/off-peak difference in this analysis. |
| [2] The Astana Times, reporting Numbeo's traffic index | City-level congestion context: the article reports Astana's index score and average commute time. | It is not a bus-specific or stop-segment travel-time measurement. |
| [4] EconomyKZ | Reports daily traffic queues and gives the 08:30–09:00 and 18:30–19:00 rush-hour intervals used to define this analysis's peak windows. | It is a published commentary, not direct sensor evidence about routes 10, 12 or 46. |
| [3] The Astana Times | Reports rising public-transport ridership, adding demand context for service planning. | It does not identify the running-time bottleneck measured here. |

These are public sources with distinct roles; in particular, [1], [2] and [4] document the company/transport context and the city rush-hour problem. The specific **+12.80-second** estimate is this project's own calculation from the public GPS-derived records, not a figure claimed by those context sources. The dataset paper [5] and Zenodo record [6] establish provenance and availability of the underlying data; they refer to the same dataset, so they are not presented as two independent measurements of the result.

## Hypotheses and tests

The two peak windows are **08:30–09:00 and 18:30–19:00 local time**, matching the publicly reported rush-hour intervals in [4]. They are fixed for this analysis rather than optimized to maximize the observed difference. A segment event is classified by its start time; all other observed operating times form the comparison group.

| Pair | H₀ | H₁ | Test and unit |
|---|---|---|---|
| 1. Running time | The mean daily median segment running time is the same in peak and off-peak periods for route-direction-segment units observed in both periods. | The paired mean differs. | Two-sided paired t-test across 54 service dates; segment medians matched within the same date, route, direction and segment. |
| 2. Stop dwell occurrence | The share of stop events with dwell time greater than zero is the same in peak and off-peak periods. | The share differs. | Pearson chi-square on the 2×2 period-by-dwell table. A paired day-level rate test is reported as a clustering sensitivity check. |

Both hypotheses are **two-sided** and evaluated at **α = 0.05**. Formally, pair 1 tests H₀: μ_d = 0 versus H₁: μ_d ≠ 0, where d is the service-date peak-minus-off-peak difference; pair 2 tests H₀: p_peak = p_off_peak versus H₁: p_peak ≠ p_off_peak. For pair 1, the inferential unit is the service date, not each individual bus event: within each date, peak and off-peak medians are matched on route, direction and segment, then averaged across the matched units. The paired t-test uses the 54 dates with both periods represented. It assumes the date-level paired differences are independent and approximately normally distributed; adjacent service dates may still have temporal dependence, which this analysis does not model with a time-series covariance estimator.

For pair 2, the Pearson chi-square is an event-level comparison of the share of events with positive dwell. Its independent-row assumption is imperfect because events repeat by date, route and segment; therefore its very small event-level p-value is not treated as the only evidence. The sensitivity check first computes one peak-minus-off-peak share difference per service date and tests those 55 paired daily differences. This reduces within-day pseudo-replication but does not fully model every route/segment or temporal dependence. The effect size and this limitation are reported alongside the p-values. Neither test identifies a causal effect of road congestion.

At α = 0.05, H₀ is rejected for both pairs. For pair 1, the daily mean of matched segment medians was 100.53 seconds at peak and 87.73 seconds off-peak. The estimated difference was +12.80 seconds, or +14.6%, with a 95% confidence interval of 10.00–15.59 seconds (t = 9.19, p = 1.48×10⁻¹²). For pair 2, positive dwell occurred in 94.79% of peak events and 94.11% of off-peak events (difference +0.68 pp; χ² = 38.58, df = 1, p = 5.25×10⁻¹⁰). A one-sample t-test on the 55 paired daily rate differences also found +0.60 pp (95% CI: 0.22–0.98; p = 0.0024).

The dwell-share difference is statistically detectable but small (less than one percentage point); statistical significance should not be read as a large operational effect.

![Peak and off-peak running-time and positive-dwell comparison](figures/peak_vs_offpeak.png)

## Recommendation

First, use the observed peak-period running-time distributions to add **route- and segment-specific schedule allowance** on routes 10, 12 and 46. This is a low-cost scheduling change, not a request to purchase vehicles or build infrastructure. Pilot the new allowance on a limited route/time block and retain a matched control. During the pilot, collect scheduled-versus-actual arrival times and passenger loads. Compare punctuality before and after the change before expanding it or approving capital spending.

## Data and cleaning

The files in `data/` are original public source archives downloaded on **13 December 2026**. The source CSV archive is preserved unchanged as `data/data_raw.zip`; it contains a 167.7 MB CSV after extraction, so the original ZIP is retained to keep every repository file below GitHub’s 100 MB per-file limit. `data/gtfs_reference.zip` is the source GTFS lookup used to map each trip to its published route number and route name. The GTFS join matched all 19,769 trip IDs. The source CSV is already a research-prepared, GTFS-derived segment-level file; it is “raw” only relative to this project’s cleaning pipeline, not the original 61-million-point GPS stream described by the paper. The dataset is released under CC BY 4.0. [5] [6]

The source has **785,976 rows and 15 columns** over 55 days. It contains no missing cells and no exact duplicate rows. Running and dwell durations match the corresponding timestamps within two seconds. The analysis excludes 925 rows with non-positive running time and 105 rows with running time over 3,600 seconds. A stop-to-stop run over one hour is treated as an impossible interval for this study. Dwell values over 1,800 seconds are retained because the source does not distinguish terminal layovers from recording errors; medians are used for the primary running-time comparison. Device and stop UUID fields are omitted from the clean analytic table.

`data/data_clean.csv` has **86,042 rows and 16 columns**. Each row aggregates observations by service date, route, direction, segment, and time period. It includes count, mean and median running/dwell durations, and counts/shares for positive dwell. The complete dictionary for every source, clean and GTFS lookup field is in `data/data_dictionary.csv`. Cleaning and test code are in `src/build_analysis.py`; the executed notebook is `analysis.ipynb`.

## Bias and use limits

The dataset covers only three routes and 55 summer days from 29 July to 21 September 2024. It omits winter weather, the school-year season, passenger loads, road-traffic speed, incidents, and scheduled-versus-actual arrival times. The routes were selected for high frequency and may run on busier corridors than the city average. These gaps could make the estimated peak effect larger than the network-wide effect, while the summer-only window could miss winter disruption. Peak periods are a proxy for traffic exposure; the data do not isolate congestion from passenger boarding, dispatching, roadworks or other causes. Do not use the results as a current citywide service KPI, a schedule commitment, or causal evidence for a specific road intervention.

## Reproduce

From the repository root, install the dependencies and rebuild the clean table, results and chart:

```bash
python -m pip install -r requirements.txt
python src/build_analysis.py
```

Open and run `analysis.ipynb` from the repository root to see the cleaning audit, hypotheses, tests and chart. The notebook and script use only the included public source archives.

To regenerate the executed notebook as well, run `python src/create_notebook.py` after installing the requirements.

## Repository contents

```text
project2-astana-bus/
├── .gitignore
├── README.md
├── data/
│   ├── data_raw.zip
│   ├── gtfs_reference.zip
│   ├── data_clean.csv
│   └── data_dictionary.csv
├── docs/
│   ├── data_note.pdf
│   ├── memo.pdf
│   └── typst/                     # memo.typ, data_note.typ, shared report-theme.typ
├── figures/peak_vs_offpeak.png
├── analysis.ipynb
├── analysis_results.json
├── requirements.txt
└── src/
    ├── build_analysis.py
    └── create_notebook.py
```

## References

1. [City Transportation Systems LLP — Company Activities](https://cts.gov.kz/company/activities/)
2. [The Astana Times — Kazakhstan Ranks 44th Globally in Traffic Congestion Index](https://astanatimes.com/2025/10/kazakhstan-ranks-44th-globally-in-traffic-congestion-index/)
3. [The Astana Times — Astana Sees Record Growth in Public Transport Use](https://astanatimes.com/2025/12/astana-sees-record-growth-in-public-transport-use-reaching-1-1-million-daily-trips/)
4. [EconomyKZ — Solving Astana's Traffic Woes with Shuttle Buses](https://economykz.org/en/solving-astanas-traffic-woes-with-shuttle-buses/)
5. [Mansurova et al. — From Raw GPS to GTFS: A Real-World Open Dataset for Bus Travel Time Prediction](https://www.mdpi.com/2306-5729/10/8/119)
6. [Zenodo — Astana bus segment-level and GTFS data, version 1](https://doi.org/10.5281/zenodo.15769359)

[1]: https://cts.gov.kz/company/activities/ "City Transportation Systems LLP, Company Activities"
[2]: https://astanatimes.com/2025/10/kazakhstan-ranks-44th-globally-in-traffic-congestion-index/ "The Astana Times, Kazakhstan Ranks 44th Globally in Traffic Congestion Index"
[3]: https://astanatimes.com/2025/12/astana-sees-record-growth-in-public-transport-use-reaching-1-1-million-daily-trips/ "The Astana Times, Astana Sees Record Growth in Public Transport Use"
[4]: https://economykz.org/en/solving-astanas-traffic-woes-with-shuttle-buses/ "EconomyKZ, Solving Astana's Traffic Woes with Shuttle Buses"
[5]: https://www.mdpi.com/2306-5729/10/8/119 "Mansurova et al., From Raw GPS to GTFS: A Real-World Open Dataset for Bus Travel Time Prediction"
[6]: https://doi.org/10.5281/zenodo.15769359 "Zenodo, Astana bus segment-level and GTFS data, version 1"
