#!/usr/bin/env python3
"""Rebuild the clean Astana bus dataset and run the two pre-specified tests."""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW_ZIP = DATA / "data_raw.zip"
GTFS_ZIP = DATA / "gtfs_reference.zip"
CLEAN_CSV = DATA / "data_clean.csv"
RESULTS_JSON = ROOT / "analysis_results.json"
FIGURE_DIR = ROOT / "figures"

RAW_COLUMNS = [
    "date", "deviceid", "direction", "segment", "start_point", "end_point",
    "start_time", "run_time_in_seconds", "dwell_time_in_seconds", "arrival_time",
    "departure_time", "trip_id", "device_guid", "start_guid", "end_guid",
]
PEAK_WINDOWS = ((8 * 60 + 30, 9 * 60), (18 * 60 + 30, 19 * 60))


def read_csv_from_zip(path: Path, suffix: str, **kwargs) -> pd.DataFrame:
    with zipfile.ZipFile(path) as zf:
        names = [name for name in zf.namelist() if name.lower().endswith(suffix.lower())]
        if len(names) != 1:
            raise ValueError(f"Expected one {suffix} inside {path.name}; found {names}")
        with zf.open(names[0]) as handle:
            return pd.read_csv(handle, **kwargs)


def read_gtfs() -> tuple[pd.DataFrame, pd.DataFrame]:
    with zipfile.ZipFile(GTFS_ZIP) as zf:
        trips_name = next(n for n in zf.namelist() if n.endswith("trips.txt"))
        routes_name = next(n for n in zf.namelist() if n.endswith("routes.txt"))
        with zf.open(trips_name) as f:
            trips = pd.read_csv(f, sep="\t", dtype=str, encoding="utf-8-sig")
        with zf.open(routes_name) as f:
            routes = pd.read_csv(f, sep="\t", dtype=str, encoding="cp1251")
    return trips, routes


def in_peak_window(minutes: pd.Series) -> pd.Series:
    result = pd.Series(False, index=minutes.index)
    for start, end in PEAK_WINDOWS:
        result |= minutes.ge(start) & minutes.lt(end)
    return result


def load_and_clean_events() -> tuple[pd.DataFrame, dict]:
    raw = read_csv_from_zip(
        RAW_ZIP, ".csv",
        dtype={"trip_id": "string", "deviceid": "string"},
        low_memory=False,
    )
    raw_rows = len(raw)
    if list(raw.columns) != RAW_COLUMNS:
        raise ValueError(f"Unexpected raw schema: {list(raw.columns)}")

    missing_by_column = raw.isna().sum().to_dict()
    duplicate_rows = int(raw.duplicated().sum())
    exact = raw.drop_duplicates().copy()

    trips, routes = read_gtfs()
    route_lookup = trips.merge(
        routes[["route_id", "route_short_name", "route_long_name"]],
        on="route_id", how="left", validate="many_to_one",
    )
    if route_lookup["trip_id"].duplicated().any():
        raise ValueError("GTFS trip_id is not unique; route join would duplicate records")
    events = exact.merge(
        route_lookup[["trip_id", "route_short_name", "route_long_name"]],
        on="trip_id", how="left", validate="many_to_one",
    )
    unmatched_routes = int(events["route_short_name"].isna().sum())
    if unmatched_routes:
        raise ValueError(f"{unmatched_routes} events did not match the GTFS route lookup")

    for col in ("run_time_in_seconds", "dwell_time_in_seconds", "direction", "segment", "start_point", "end_point"):
        events[col] = pd.to_numeric(events[col], errors="coerce")
    events["date"] = pd.to_datetime(events["date"], errors="coerce")
    events["start_time"] = pd.to_datetime(events["start_time"], errors="coerce")
    events["arrival_time"] = pd.to_datetime(events["arrival_time"], errors="coerce")
    events["departure_time"] = pd.to_datetime(events["departure_time"], errors="coerce")

    # Verify that supplied duration fields agree with the timestamp differences.
    run_recalc = (events["arrival_time"] - events["start_time"]).dt.total_seconds()
    dwell_recalc = (events["departure_time"] - events["arrival_time"]).dt.total_seconds()
    run_mismatch = int((run_recalc - events["run_time_in_seconds"]).abs().gt(2).sum())
    dwell_mismatch = int((dwell_recalc - events["dwell_time_in_seconds"]).abs().gt(2).sum())

    # A stop-to-stop running time must be positive and no longer than one hour.
    # The threshold is applied to the running-time target only. Long dwell values
    # are retained because terminal layovers cannot be distinguished from errors.
    zero_or_negative_run = int((events["run_time_in_seconds"] <= 0).sum())
    over_one_hour_run = int((events["run_time_in_seconds"] > 3600).sum())
    valid = (
        events["date"].notna()
        & events["start_time"].notna()
        & events["route_short_name"].notna()
        & events["run_time_in_seconds"].gt(0)
        & events["run_time_in_seconds"].le(3600)
        & events["dwell_time_in_seconds"].ge(0)
    )
    clean = events.loc[valid].copy()
    clean["service_date"] = clean["date"].dt.strftime("%Y-%m-%d")
    minutes = clean["start_time"].dt.hour * 60 + clean["start_time"].dt.minute
    clean["time_period"] = np.where(in_peak_window(minutes), "peak", "off_peak")
    clean["route_number"] = clean["route_short_name"].astype(str)
    clean["direction"] = clean["direction"].astype("int64")
    clean["segment_number"] = clean["segment"].astype("int64")
    clean["start_stop_id"] = clean["start_point"].astype("int64")
    clean["end_stop_id"] = clean["end_point"].astype("int64")
    clean["positive_dwell"] = clean["dwell_time_in_seconds"].gt(0)

    audit = {
        "raw_rows": int(raw_rows),
        "raw_columns": int(raw.shape[1]),
        "raw_exact_duplicate_rows": duplicate_rows,
        "raw_missing_by_column": {str(k): int(v) for k, v in missing_by_column.items()},
        "unmatched_route_rows": unmatched_routes,
        "run_timestamp_mismatches_over_2s": run_mismatch,
        "dwell_timestamp_mismatches_over_2s": dwell_mismatch,
        "removed_nonpositive_run_rows": zero_or_negative_run,
        "removed_run_over_3600_seconds_rows": over_one_hour_run,
        "clean_event_rows": int(len(clean)),
        "dwell_over_1800_seconds_retained": int(clean["dwell_time_in_seconds"].gt(1800).sum()),
        "date_min": clean["date"].min().strftime("%Y-%m-%d"),
        "date_max": clean["date"].max().strftime("%Y-%m-%d"),
        "date_count": int(clean["service_date"].nunique()),
        "trip_count": int(clean["trip_id"].nunique()),
        "route_numbers": sorted(clean["route_number"].unique().tolist()),
        "peak_event_rows": int(clean["time_period"].eq("peak").sum()),
        "off_peak_event_rows": int(clean["time_period"].eq("off_peak").sum()),
    }
    return clean, audit


def aggregate_clean_dataset(events: pd.DataFrame) -> pd.DataFrame:
    group_cols = [
        "service_date", "route_number", "route_long_name", "direction",
        "segment_number", "start_stop_id", "end_stop_id", "time_period",
    ]
    grouped = events.groupby(group_cols, as_index=False, observed=True).agg(
        observation_count=("trip_id", "size"),
        median_run_time_seconds=("run_time_in_seconds", "median"),
        mean_run_time_seconds=("run_time_in_seconds", "mean"),
        median_dwell_time_seconds=("dwell_time_in_seconds", "median"),
        mean_dwell_time_seconds=("dwell_time_in_seconds", "mean"),
        positive_dwell_count=("positive_dwell", "sum"),
    )
    grouped["zero_dwell_count"] = grouped["observation_count"] - grouped["positive_dwell_count"]
    grouped["positive_dwell_share"] = grouped["positive_dwell_count"] / grouped["observation_count"]
    grouped = grouped[[
        "service_date", "route_number", "route_long_name", "direction",
        "segment_number", "start_stop_id", "end_stop_id", "time_period",
        "observation_count", "median_run_time_seconds", "mean_run_time_seconds",
        "median_dwell_time_seconds", "mean_dwell_time_seconds",
        "positive_dwell_count", "zero_dwell_count", "positive_dwell_share",
    ]]
    return grouped.sort_values(group_cols, kind="mergesort").reset_index(drop=True)


def paired_daily_comparison(events: pd.DataFrame, metric: str) -> dict:
    keys = ["service_date", "route_number", "direction", "segment_number", "time_period"]
    segment_day = events.groupby(keys, as_index=False, observed=True).agg(
        target=(metric, "median"),
    )
    wide = segment_day.pivot(
        index=["service_date", "route_number", "direction", "segment_number"],
        columns="time_period", values="target",
    )
    wide = wide.dropna(subset=["peak", "off_peak"]).reset_index()
    date_pairs = wide.groupby("service_date", as_index=False).agg(
        peak=("peak", "mean"), off_peak=("off_peak", "mean"),
    )
    differences = date_pairs["peak"] - date_pairs["off_peak"]
    test = stats.ttest_rel(date_pairs["peak"], date_pairs["off_peak"])
    ci = stats.t.interval(
        0.95, len(differences) - 1,
        loc=float(differences.mean()),
        scale=float(stats.sem(differences)),
    )
    return {
        "n_matched_dates": int(len(date_pairs)),
        "n_matched_segment_days": int(len(wide)),
        "peak_daily_mean_of_segment_medians": float(date_pairs["peak"].mean()),
        "off_peak_daily_mean_of_segment_medians": float(date_pairs["off_peak"].mean()),
        "mean_paired_difference": float(differences.mean()),
        "relative_difference_percent": float(differences.mean() / date_pairs["off_peak"].mean() * 100),
        "ci95_difference": [float(ci[0]), float(ci[1])],
        "t_statistic": float(test.statistic),
        "p_value": float(test.pvalue),
        "daily_pairs": date_pairs,
    }


def dwell_share_tests(events: pd.DataFrame) -> dict:
    contingency = pd.crosstab(events["time_period"], events["positive_dwell"])
    contingency = contingency.reindex(index=["peak", "off_peak"], columns=[False, True], fill_value=0)
    chi2, p_value, dof, expected = stats.chi2_contingency(contingency, correction=False)
    n_by_period = events.groupby("time_period").size()
    positive_by_period = events.groupby("time_period")["positive_dwell"].sum()
    share_peak = float(positive_by_period["peak"] / n_by_period["peak"])
    share_off = float(positive_by_period["off_peak"] / n_by_period["off_peak"])

    # Cluster-aware sensitivity check: compute one paired rate difference per service date.
    day = events.groupby(["service_date", "time_period"], as_index=False, observed=True).agg(
        positive=("positive_dwell", "sum"), total=("positive_dwell", "size"),
    )
    day["share"] = day["positive"] / day["total"]
    day_wide = day.pivot(index="service_date", columns="time_period", values="share").dropna()
    day_diff = day_wide["peak"] - day_wide["off_peak"]
    day_test = stats.ttest_1samp(day_diff, 0)
    day_ci = stats.t.interval(
        0.95, len(day_diff) - 1,
        loc=float(day_diff.mean()), scale=float(stats.sem(day_diff)),
    )
    return {
        "peak_positive_dwell_share": share_peak,
        "off_peak_positive_dwell_share": share_off,
        "difference_percentage_points": float((share_peak - share_off) * 100),
        "contingency_table": {
            "peak_zero": int(contingency.loc["peak", False]),
            "peak_positive": int(contingency.loc["peak", True]),
            "off_peak_zero": int(contingency.loc["off_peak", False]),
            "off_peak_positive": int(contingency.loc["off_peak", True]),
        },
        "chi_square": float(chi2),
        "degrees_of_freedom": int(dof),
        "chi_square_p_value": float(p_value),
        "minimum_expected_cell_count": float(expected.min()),
        "cluster_sensitivity_n_dates": int(len(day_diff)),
        "cluster_sensitivity_mean_difference_percentage_points": float(day_diff.mean() * 100),
        "cluster_sensitivity_ci95_percentage_points": [float(day_ci[0] * 100), float(day_ci[1] * 100)],
        "cluster_sensitivity_p_value": float(day_test.pvalue),
    }


def write_plot(run_result: dict, dwell_result: dict) -> None:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    colors = ["#1f5a85", "#d9822b"]
    run_vals = [
        run_result["off_peak_daily_mean_of_segment_medians"],
        run_result["peak_daily_mean_of_segment_medians"],
    ]
    axes[0].bar(["Off-peak", "Peak"], run_vals, color=colors, width=0.62)
    axes[0].set_ylabel("Median running time per segment (seconds)")
    axes[0].set_title("Running time")
    for i, val in enumerate(run_vals):
        axes[0].text(i, val + 1.2, f"{val:.1f}s", ha="center", fontsize=9)
    axes[0].text(0.5, 0.93, f"Paired difference: +{run_result['mean_paired_difference']:.1f}s",
                 transform=axes[0].transAxes, ha="center", va="top", fontsize=9)

    dwell_vals = [dwell_result["off_peak_positive_dwell_share"] * 100,
                  dwell_result["peak_positive_dwell_share"] * 100]
    axes[1].bar(["Off-peak", "Peak"], dwell_vals, color=colors, width=0.62)
    axes[1].set_ylabel("Events with positive dwell (%)")
    axes[1].set_title("Stop dwell occurrence")
    axes[1].set_ylim(90, 100)
    for i, val in enumerate(dwell_vals):
        axes[1].text(i, val + 0.15, f"{val:.2f}%", ha="center", fontsize=9)
    axes[1].text(0.5, 0.08, f"Difference: +{dwell_result['difference_percentage_points']:.2f} pp",
                 transform=axes[1].transAxes, ha="center", va="bottom", fontsize=9)

    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#dddddd", linewidth=0.6)
        ax.set_axisbelow(True)
    fig.suptitle("Astana bus routes 10, 12 and 46 | 29 Jul–21 Sep 2024", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(FIGURE_DIR / "peak_vs_offpeak.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def run_pipeline(write_files: bool = True) -> tuple[pd.DataFrame, dict]:
    events, audit = load_and_clean_events()
    clean_table = aggregate_clean_dataset(events)
    run_result = paired_daily_comparison(events, "run_time_in_seconds")
    dwell_result = dwell_share_tests(events)
    results = {
        "case": "Astana bus peak-period running-time bottleneck",
        "analysis_window": [audit["date_min"], audit["date_max"]],
        "peak_windows_local_time": ["08:30-09:00", "18:30-19:00"],
        "audit": audit,
        "clean_dataset_rows": int(len(clean_table)),
        "clean_dataset_columns": int(clean_table.shape[1]),
        "hypothesis_1_running_time": {k: v for k, v in run_result.items() if k != "daily_pairs"},
        "hypothesis_2_positive_dwell_share": dwell_result,
        "interpretation": (
            "Peak windows are associated with longer running time on matched route-direction-segment units. "
            "Positive dwell occurrence is also higher, but the difference is small in absolute terms. "
            "These observational associations do not identify road traffic as the sole cause."
        ),
    }
    if write_files:
        DATA.mkdir(parents=True, exist_ok=True)
        clean_table.to_csv(CLEAN_CSV, index=False, float_format="%.6f")
        RESULTS_JSON.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
        write_plot(run_result, dwell_result)
    return clean_table, results


if __name__ == "__main__":
    table, result = run_pipeline(write_files=True)
    print(json.dumps(result, indent=2, ensure_ascii=False))
