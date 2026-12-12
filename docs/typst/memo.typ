#import "report-theme.typ": report-accent, report-theme

#show: report-theme.with(
  title: "Astana bus peak-time bottleneck",
  author: "Anel Zinullayeva",
  rhythm: "longform",
  body-size: 10.5pt,
  paragraph-spacing: 4pt,
  running-header: false,
)
#set page(margin: (top: 1.3cm, bottom: 1.2cm, x: 1.55cm), numbering: none, header: none)
#set text(font: ("Libertinus Serif", "Noto Sans"), lang: "en", region: "us")
#set par(leading: 1.08em, spacing: 5pt, justify: false, first-line-indent: 0pt)

#align(left)[
  #text(font: "Noto Sans", size: 20pt, weight: "bold", fill: report-accent)[Decision memo: Astana bus peak-time reliability]
  #v(3pt)
  #text(size: 8.5pt, fill: luma(85))[To: Transport operations manager, City Transportation Systems LLP (CTS)  |  13 December 2026]
]
#line(length: 100%, stroke: 0.8pt + report-accent)
#v(5pt)

#block(fill: rgb("#F3F6FA"), inset: 8pt, radius: 4pt)[
  *Problem.* Astana traffic congestion is a public mobility concern. In 2025, The Astana Times reported a city traffic-index score of 128.3 and a 34.3-minute average commute. CTS coordinates the city transport system and reports a maximum passenger-flow figure of 950,000 trips. [1] [2]
]

#block(fill: rgb("#FFFFFF"), inset: 8pt, radius: 4pt)[
  *Bottleneck.* The candidate constraint is *running between stops during rush-hour windows* on routes 10, 12 and 46. The process step is narrower than “the bus system”: vehicle dispatch → segment running → stop dwell → destination. The dataset contains 19,769 trips from 29 July to 21 September 2024. [3]
]

#block(fill: rgb("#F3F6FA"), inset: 8pt, radius: 4pt)[
  *H₁.* Peak-period segment running time differs from other operating times. The share of stop events with positive dwell also differs.
]

#block(fill: rgb("#FFFFFF"), inset: 8pt, radius: 4pt)[
  *H₀.* For each pair, there is no difference: matched segment running time is the same in peak and off-peak periods; the positive-dwell share is the same. Peak windows were fixed at 08:30–09:00 and 18:30–19:00 before testing. The tests use 54 matched dates for running time, a Pearson χ² test for dwell occurrence, and a paired date-level sensitivity check.
]

#block(fill: rgb("#F3F6FA"), inset: 8pt, radius: 4pt)[
  *Result.* Reject both H₀s at α = 0.05. The daily mean of matched segment medians is 100.53 seconds at peak versus 87.73 seconds off-peak: *+12.80 seconds per segment* (95% CI 10.00–15.59; t = 9.19; p = 1.48×10⁻¹²). Positive dwell occurs in 94.79% versus 94.11% of events: *+0.68 percentage points* (χ² = 38.58; p = 5.25×10⁻¹⁰). The paired day-level dwell-rate check also finds a difference (p = 0.0024).
]

#block(fill: rgb("#FFFFFF"), inset: 8pt, radius: 4pt)[
  *Advice.* First add route- and segment-specific peak running-time allowance to schedules, using existing observations rather than buying vehicles. Pilot the change with a matched control and collect scheduled-versus-actual arrivals and passenger loads. Expand only if measured punctuality improves. These observational data point to a peak-time association; they do not prove that traffic congestion alone caused it.
]

#v(4pt)
#text(size: 7.5pt, fill: luma(85))[Sources: [1] #link("https://astanatimes.com/2025/10/kazakhstan-ranks-44th-globally-in-traffic-congestion-index/")[The Astana Times, 21 Oct 2025]. [2] #link("https://cts.gov.kz/company/activities/")[CTS official activity page]. [3] #link("https://doi.org/10.5281/zenodo.15769359")[Zenodo dataset] and #link("https://www.mdpi.com/2306-5729/10/8/119")[source paper]. Data cover only three routes and 55 summer days in 2024.]
