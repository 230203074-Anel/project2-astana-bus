from pathlib import Path
import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
nb = nbf.v4.new_notebook()
nb.metadata = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.x"},
}
nb.cells = [
    nbf.v4.new_markdown_cell(
        "# Astana bus operations: peak-period bottleneck\n\n"
        "**Business question.** For City Transportation Systems (CTS), are stop-to-stop running times on routes 10, 12 and 46 longer during the two reported rush-hour windows, and is stop dwell also different?\n\n"
        "**Data.** Real GPS-derived stop-level observations for 29 July–21 September 2024, joined to the published GTFS trip/route lookup. The source contains 785,976 rows and 19,769 trips. The public source article describes the source and the limits of this 55-day, three-route sample: [Mansurova et al. (2025)](https://www.mdpi.com/2306-5729/10/8/119).\n\n"
        "The peak windows are 08:30–09:00 and 18:30–19:00. They follow the publicly reported recurring rush-hour windows for Astana [EconomyKZ (2025)](https://economykz.org/en/solving-astanas-traffic-woes-with-shuttle-buses/). The tests are observational; peak time is a proxy for traffic exposure, not a direct traffic measurement."
    ),
    nbf.v4.new_markdown_cell(
        "## Cleaning and reproducibility\n\n"
        "The source archives are stored in `data/`. `src/build_analysis.py` rebuilds the clean table from the untouched source ZIPs, checks timestamp-duration agreement, maps each `trip_id` to its GTFS route, removes exact duplicates, and excludes non-positive or over-one-hour stop-to-stop running times. Long dwell values are retained because terminal layovers cannot be distinguished from data errors. The clean CSV is aggregated by service date, route, direction, segment and time period, so repeated events do not create a huge event-level deliverable."
    ),
    nbf.v4.new_code_cell(
        "from pathlib import Path\n"
        "import sys, json\n"
        "import pandas as pd\n"
        "from IPython.display import display, Image\n"
        "ROOT = Path.cwd()\n"
        "if not (ROOT / 'src' / 'build_analysis.py').exists():\n"
        "    ROOT = ROOT.parent\n"
        "sys.path.insert(0, str(ROOT / 'src'))\n"
        "from build_analysis import run_pipeline\n"
        "clean, results = run_pipeline(write_files=True)\n"
        "print(f\"Clean table: {len(clean):,} rows x {clean.shape[1]} columns\")\n"
        "display(clean.head())"
    ),
    nbf.v4.new_markdown_cell(
        "## Cleaning audit\n\n"
        "A record is removed only when its stop-to-stop running time is non-positive or exceeds one hour. The audit below reports missing values, duplicates, timestamp consistency, retained long dwell values, sample size and date coverage."
    ),
    nbf.v4.new_code_cell(
        "audit = results['audit']\n"
        "audit_table = pd.DataFrame([\n"
        "    ('Source rows', audit['raw_rows']),\n"
        "    ('Exact duplicate rows', audit['raw_exact_duplicate_rows']),\n"
        "    ('Source missing cells', sum(audit['raw_missing_by_column'].values())),\n"
        "    ('Runtime/timestamp mismatches >2 sec', audit['run_timestamp_mismatches_over_2s']),\n"
        "    ('Dwell/timestamp mismatches >2 sec', audit['dwell_timestamp_mismatches_over_2s']),\n"
        "    ('Removed runtime <=0 sec', audit['removed_nonpositive_run_rows']),\n"
        "    ('Removed runtime >3600 sec', audit['removed_run_over_3600_seconds_rows']),\n"
        "    ('Valid event rows before aggregation', audit['clean_event_rows']),\n"
        "    ('Long dwell values >1800 sec retained', audit['dwell_over_1800_seconds_retained']),\n"
        "    ('Unique trips', audit['trip_count']),\n"
        "    ('Observation dates', audit['date_count']),\n"
        "], columns=['Audit item', 'Value'])\n"
        "display(audit_table)\n"
        "assert results['clean_dataset_rows'] >= 1000 and results['clean_dataset_columns'] >= 10\n"
        "assert sum(audit['raw_missing_by_column'].values()) == 0\n"
        "assert audit['raw_exact_duplicate_rows'] == 0"
    ),
    nbf.v4.new_markdown_cell(
        "## Hypothesis 1: peak-period running time\n\n"
        "**H₀:** For route-direction-segment units observed in both periods, the mean daily median running time is the same in the two peak windows and all other observed operating times.\n\n"
        "**H₁:** The paired mean daily median running time differs.\n\n"
        "The unit of inference is a service date. Segment medians are matched within the same date, route, direction and segment. A paired two-sided t-test compares the daily averages across matched segment units."
    ),
    nbf.v4.new_code_cell(
        "h1 = results['hypothesis_1_running_time']\n"
        "display(pd.DataFrame([{\n"
        "    'Peak (sec)': h1['peak_daily_mean_of_segment_medians'],\n"
        "    'Off-peak (sec)': h1['off_peak_daily_mean_of_segment_medians'],\n"
        "    'Difference (sec)': h1['mean_paired_difference'],\n"
        "    'Relative difference (%)': h1['relative_difference_percent'],\n"
        "    '95% CI for difference (sec)': str(tuple(round(x, 2) for x in h1['ci95_difference'])),\n"
        "    'Matched dates': h1['n_matched_dates'],\n"
        "    'Paired t statistic': h1['t_statistic'],\n"
        "    'p value': h1['p_value'],\n"
        "}]))\n"
        "print('Decision at alpha=0.05:', 'Reject H0' if h1['p_value'] < 0.05 else 'Do not reject H0')"
    ),
    nbf.v4.new_markdown_cell(
        "## Hypothesis 2: positive dwell occurrence\n\n"
        "**H₀:** The share of stop events with any positive dwell time is the same in peak and off-peak periods.\n\n"
        "**H₁:** The share differs.\n\n"
        "A Pearson chi-square test compares the 2×2 table of time period by zero/positive dwell. Because events repeat within routes and dates, the event-level chi-square p-value may overstate precision. A paired date-level rate comparison is reported as a sensitivity check."
    ),
    nbf.v4.new_code_cell(
        "h2 = results['hypothesis_2_positive_dwell_share']\n"
        "display(pd.DataFrame([{\n"
        "    'Peak positive dwell share (%)': h2['peak_positive_dwell_share'] * 100,\n"
        "    'Off-peak positive dwell share (%)': h2['off_peak_positive_dwell_share'] * 100,\n"
        "    'Difference (percentage points)': h2['difference_percentage_points'],\n"
        "    'Chi-square': h2['chi_square'],\n"
        "    'Chi-square p value': h2['chi_square_p_value'],\n"
        "    'Paired-date sensitivity p value': h2['cluster_sensitivity_p_value'],\n"
        "    'Paired-date difference (pp)': h2['cluster_sensitivity_mean_difference_percentage_points'],\n"
        "}]))\n"
        "print('Chi-square decision at alpha=0.05:', 'Reject H0' if h2['chi_square_p_value'] < 0.05 else 'Do not reject H0')"
    ),
    nbf.v4.new_markdown_cell(
        "## Decision\n\n"
        "Both tests reject their no-difference null hypotheses. Running time rises by more in absolute terms than positive-dwell occurrence, so the first operational response should focus on peak-period running-time allowances by route and segment. The evidence is an association from a historical sample; it does not prove that road congestion alone caused the increase. Pilot any schedule adjustment and collect scheduled-versus-actual times plus passenger-load data before a fleet or infrastructure investment."
    ),
    nbf.v4.new_code_cell(
        "display(Image(filename=str(ROOT / 'figures' / 'peak_vs_offpeak.png')))"
    ),
]

notebook_path = ROOT / "analysis.ipynb"
nbf.write(nb, notebook_path)
executed = NotebookClient(nb, timeout=600, kernel_name="python3").execute(cwd=str(ROOT))
nbf.write(executed, notebook_path)
print(f"Wrote and executed {notebook_path}")
