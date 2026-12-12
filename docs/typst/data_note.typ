#import "report-theme.typ": report-accent, report-theme

#show: report-theme.with(
  title: "Data note: Astana bus segment operations",
  author: "Anel Zinullayeva",
  rhythm: "longform",
  body-size: 10.5pt,
  paragraph-spacing: 4.5pt,
  running-header: false,
)
#set page(margin: (top: 1.2cm, bottom: 1.1cm, x: 1.5cm), numbering: none, header: none)
#set text(font: ("Libertinus Serif", "Noto Sans"), lang: "en", region: "us")
#set par(leading: 1.08em, spacing: 5pt, justify: false, first-line-indent: 0pt)

#align(left)[
  #text(font: "Noto Sans", size: 19pt, weight: "bold", fill: report-accent)[Data note: Astana bus segment operations]
  #v(2pt)
  #text(size: 8pt, fill: luma(85))[Prepared 13 December 2026  |  Project 2, Task 2  |  CTS decision case]
]
#line(length: 100%, stroke: 0.8pt + report-accent)
#v(4pt)

#text(font: "Noto Sans", size: 11pt, weight: "bold", fill: report-accent)[Source and coverage]

The public Zenodo release contains a segment-level CSV and a GTFS route/trip lookup. The CSV is a research-prepared, GTFS-derived table built from actual bus GPS traces; it is not the original raw GPS stream. The paper describes 19,769 trips on Astana routes 10, 12 and 46 over 55 days, 29 July–21 September 2024. The source CSV has 785,976 rows and 15 columns. The archives were downloaded on 13 December 2026. The project keeps the original CSV archive as `data_raw.zip` and the route lookup as `gtfs_reference.zip`. The dataset license is CC BY 4.0. [1] [2]

#text(font: "Noto Sans", size: 11pt, weight: "bold", fill: report-accent)[What the clean table contains]

`data/data_clean.csv` has 86,042 rows and 16 columns. Each row summarizes observations for one service date, route, direction, stop-to-stop segment and time period. It includes counts, mean and median running/dwell durations, and the number and share of events with positive dwell. The two targets are `median_run_time_seconds` and `positive_dwell_share`. Peak windows are 08:30–09:00 and 18:30–19:00 local time; other observed operating times are `off_peak`. The complete dictionary for every raw, clean and GTFS lookup field—including meaning, type, units, allowed values and missing-value code—is `data/data_dictionary.csv`.

#text(font: "Noto Sans", size: 11pt, weight: "bold", fill: report-accent)[Cleaning and missing values]

The source has no missing cells, exact duplicate rows or route-lookup failures. Duration fields agree with timestamp differences within two seconds. The pipeline removes 925 non-positive running-time rows and 105 rows above 3,600 seconds. It retains 2,681 dwell observations above 1,800 seconds because the source does not distinguish terminal layovers from recording errors. The clean analytic table omits device IDs and UUIDs. Rebuild it with `python src/build_analysis.py`; the executed steps and tests are in `analysis.ipynb`.

#text(font: "Noto Sans", size: 11pt, weight: "bold", fill: report-accent)[What is missing and bias]

The data omit passenger loads, weather, road-traffic speeds, incident records and scheduled-versus-actual arrival times. They cover three high-frequency routes during summer only. Their peak effects may differ from lower-frequency routes; missing winter conditions may understate seasonal disruption. Peak time is a traffic-exposure proxy, not a direct measurement of congestion.

#text(font: "Noto Sans", size: 11pt, weight: "bold", fill: report-accent)[What these data must not be used for]

Do not use this sample as a current citywide service KPI, a schedule guarantee, or causal evidence that one road or traffic intervention caused a delay. It does not represent every Astana route or season and cannot separate road congestion from passenger boarding, dispatching, roadworks or other causes.

#text(size: 7.5pt, fill: luma(85))[Sources: [1] #link("https://doi.org/10.5281/zenodo.15769359")[Zenodo dataset record, v1, 29 Jun 2025]. [2] #link("https://www.mdpi.com/2306-5729/10/8/119")[Mansurova et al., Data, 2025, DOI 10.3390/data10080119]. Context: #link("https://cts.gov.kz/company/activities/")[CTS official activities]; #link("https://astanatimes.com/2025/10/kazakhstan-ranks-44th-globally-in-traffic-congestion-index/")[The Astana Times, traffic index, 21 Oct 2025]; #link("https://economykz.org/en/solving-astanas-traffic-woes-with-shuttle-buses/")[EconomyKZ, 6 Dec 2025].]
