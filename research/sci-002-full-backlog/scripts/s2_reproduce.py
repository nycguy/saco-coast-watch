#!/usr/bin/env python3
"""Reproduce SCI-002 S2 station/QC/NDBC evidence from normalized archives.

No datum conversion is performed.  Portland remains ft MLLW and Camp Ellis
remains native ft above NAVD88.  The NDBC input is a profile/metadata archive,
not a record-level NetCDF file; this script reports what can and cannot be
reproduced from that evidence rather than manufacturing QC counts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr


UTC = "UTC"
EXPECTED_6MIN = pd.Timedelta(minutes=6)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def clean(value: Any) -> Any:
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        return None if not math.isfinite(float(value)) else round(float(value), 9)
    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat().replace("+00:00", "Z")
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    return value


def corr(x: pd.Series, y: pd.Series) -> dict[str, Any]:
    z = pd.concat([x, y], axis=1).dropna()
    if len(z) < 3 or z.iloc[:, 0].nunique() < 2 or z.iloc[:, 1].nunique() < 2:
        return {"n": int(len(z)), "pearson_r": None, "spearman_rho": None, "r2": None}
    r = float(pearsonr(z.iloc[:, 0], z.iloc[:, 1]).statistic)
    rho = float(spearmanr(z.iloc[:, 0], z.iloc[:, 1]).statistic)
    return {"n": int(len(z)), "pearson_r": r, "spearman_rho": rho, "r2": r * r}


def read_inputs(base: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, Any]]:
    analysis = base / "analysis"
    p_path = analysis / "portland-water-levels.csv.gz"
    c_path = analysis / "camp-ellis-native.csv.gz"
    n_path = analysis / "ndbc-profiles.json"
    j_path = analysis / "january-2024-reconstruction.json"
    p = pd.read_csv(p_path, parse_dates=["timestamp_utc"])
    c = pd.read_csv(
        c_path,
        parse_dates=["timestamp_utc"],
        dtype={"parameter_code": "string", "statistic_id": "string"},
        low_memory=False,
    )
    for frame in (p, c):
        frame["timestamp_utc"] = pd.to_datetime(frame["timestamp_utc"], utc=True)
    ndbc = json.loads(n_path.read_text())
    jan = json.loads(j_path.read_text())
    return p, c, ndbc, jan


def annual_coverage(c: pd.DataFrame) -> dict[str, Any]:
    unique = c.drop_duplicates("timestamp_utc").sort_values("timestamp_utc")
    out: dict[str, Any] = {}
    for year, group in unique.groupby(unique.timestamp_utc.dt.year):
        lo = group.timestamp_utc.min()
        hi = group.timestamp_utc.max()
        expected = pd.date_range(lo.floor("6min"), hi.floor("6min"), freq="6min", tz=UTC)
        present = pd.DatetimeIndex(group.timestamp_utc)
        missing = expected.difference(present)
        diffs = present.to_series().diff().dropna()
        large = diffs[diffs > EXPECTED_6MIN]
        out[str(year)] = {
            "unique_records": len(group),
            "coverage_start_utc": lo,
            "coverage_end_utc": hi,
            "expected_slots_within_observed_year_span": len(expected),
            "missing_6min_slots": len(missing),
            "coverage_fraction": len(group) / len(expected) if len(expected) else None,
            "gaps_gt_6min": len(large),
            "longest_gap_minutes": float(diffs.max().total_seconds() / 60) if len(diffs) else 0,
        }
    return out


def gap_summary(c: pd.DataFrame) -> dict[str, Any]:
    unique = c.drop_duplicates("timestamp_utc").sort_values("timestamp_utc")
    times = pd.DatetimeIndex(unique.timestamp_utc)
    diffs = times.to_series().diff().dropna()
    large = diffs[diffs > EXPECTED_6MIN]
    expected = pd.date_range(times.min().floor("6min"), times.max().floor("6min"), freq="6min", tz=UTC)
    return {
        "raw_rows": len(c),
        "unique_timestamps": len(unique),
        "duplicate_rows": len(c) - len(unique),
        "archive_start_utc": times.min(),
        "archive_end_utc": times.max(),
        "expected_slots_full_archive_span": len(expected),
        "missing_slots_full_archive_span": len(expected.difference(times)),
        "coverage_fraction_full_archive_span": len(times) / len(expected),
        "gaps_gt_6min": len(large),
        "longest_gap_minutes": float(diffs.max().total_seconds() / 60),
    }


def quality_summary(p: pd.DataFrame, c: pd.DataFrame) -> dict[str, Any]:
    p_flags = p["source_quality_flag"].fillna("").astype(str)
    p_codes = p["source_quality_code"].fillna("").astype(str)
    p_qualified = (p_codes == "v") & p_flags.str.fullmatch(r"0,0,0,0")
    approval = c["approval_status"].fillna("(missing)").astype(str)
    qualifier = c["qualifier"].fillna("").astype(str).replace("nan", "")
    c_approved = approval.str.casefold().eq("approved")
    c_provisional = approval.str.casefold().eq("provisional")
    c_strict = c_approved & qualifier.eq("")
    return {
        "portland": {
            "raw_rows": len(p),
            "source_quality_code_counts": p_codes.value_counts(dropna=False).to_dict(),
            "all_flags_zero_rows": int(p_flags.eq("0,0,0,0").sum()),
            "qualified_qv_all_flags_zero_rows": int(p_qualified.sum()),
            "qualified_fraction": float(p_qualified.mean()),
            "units": "ft MLLW",
            "station": "NOAA 8418150",
        },
        "camp_ellis": {
            "raw_rows": len(c),
            "approval_status_counts": approval.value_counts(dropna=False).to_dict(),
            "qualifier_counts": qualifier.value_counts(dropna=False).to_dict(),
            "approved_rows": int(c_approved.sum()),
            "provisional_rows": int(c_provisional.sum()),
            "strict_approved_no_qualifier_rows": int(c_strict.sum()),
            "parameter_codes": sorted(c.parameter_code.dropna().astype(str).unique().tolist()),
            "statistic_ids": sorted(c.statistic_id.dropna().astype(str).unique().tolist()),
            "units": "native ft above NAVD88; no conversion",
            "station": "USGS 432742070225401",
        },
    }


def slot_anomaly(frame: pd.DataFrame, value: str, mask: pd.Series | None = None) -> pd.Series:
    x = frame.copy()
    if mask is not None:
        x = x.loc[mask].copy()
    x["slot"] = x.timestamp_utc.dt.strftime("%m-%d %H:%M")
    med = x.groupby("slot", sort=False)[value].median()
    return frame["timestamp_utc"].dt.strftime("%m-%d %H:%M").map(med).rsub(frame[value])


def pair_data(p: pd.DataFrame, c: pd.DataFrame, strict_camp: bool = True) -> pd.DataFrame:
    p_mask = p.source_quality_code.eq("v") & p.source_quality_flag.eq("0,0,0,0")
    p2 = p.loc[p_mask, ["timestamp_utc", "observed_ft_mllw", "departure_ft"]].copy()
    c2 = c.drop_duplicates("timestamp_utc").copy()
    if strict_camp:
        c2 = c2.loc[c2.approval_status.eq("Approved") & c2.qualifier.fillna("").eq("")]
    c2 = c2[["timestamp_utc", "native_gage_height_ft"]]
    c2["camp_anomaly_ft_native"] = slot_anomaly(c2, "native_gage_height_ft")
    joined = p2.merge(c2, on="timestamp_utc", how="inner", validate="one_to_one")
    return joined.sort_values("timestamp_utc").set_index("timestamp_utc")


def relationships(p: pd.DataFrame, c: pd.DataFrame) -> dict[str, Any]:
    strict = pair_data(p, c, True)
    all_numeric = pair_data(p, c, False)
    def rel(frame: pd.DataFrame) -> dict[str, Any]:
        base = corr(frame["departure_ft"], frame["camp_anomaly_ft_native"])
        centered = corr(frame["observed_ft_mllw"], frame["native_gage_height_ft"])
        return {"departure_vs_camp_anomaly": base, "observed_vs_native_level": centered}

    lags: list[dict[str, Any]] = []
    p_series = strict["departure_ft"]
    c_series = strict["camp_anomaly_ft_native"]
    for steps in range(-20, 21):
        # Positive lag means Camp Ellis is sampled later than Portland.
        shifted = c_series.reindex(p_series.index + steps * EXPECTED_6MIN)
        r = corr(p_series, shifted)
        lags.append({"lag_minutes_camp_minus_portland": steps * 6, **r})
    best = max((x for x in lags if x["pearson_r"] is not None), key=lambda x: abs(x["pearson_r"]))

    season_names = {12: "DJF", 1: "DJF", 2: "DJF", 3: "MAM", 4: "MAM", 5: "MAM", 6: "JJA", 7: "JJA", 8: "JJA", 9: "SON", 10: "SON", 11: "SON"}
    strict = strict.copy()
    strict["season"] = strict.index.month.map(season_names)
    strict["year"] = strict.index.year
    seasonal = {s: rel(group) for s, group in strict.groupby("season", sort=True)}
    holdout = {
        "development_2016_2023": rel(strict.loc[strict.year.between(2016, 2023)]),
        "holdout_2024_2026": rel(strict.loc[strict.year.between(2024, 2026)]),
    }
    daily = strict[["departure_ft", "camp_anomaly_ft_native"]].resample("D").mean().dropna()
    counts = strict.resample("D").size()
    complete = daily.loc[counts.reindex(daily.index).fillna(0).eq(240)]
    return {
        "strict_approved_no_qualifier": {"pairs": len(strict), **rel(strict)},
        "all_numeric_camp_sensitivity": {"pairs": len(all_numeric), **rel(all_numeric)},
        "lag_scan_6min_steps_minus_120_to_plus_120": {"best_absolute_pearson": best, "all_lags": lags},
        "seasonal": seasonal,
        "holdout": holdout,
        "daily_mean": corr(daily["departure_ft"], daily["camp_anomaly_ft_native"]),
        "complete_240_observation_days": {"days": len(complete), **corr(complete["departure_ft"], complete["camp_anomaly_ft_native"])},
        "interpretation_constraints": [
            "Portland values remain ft MLLW; Camp Ellis values remain native ft above NAVD88.",
            "No datum conversion or threshold transfer was performed.",
            "Anomaly relationships are descriptive associations, not causality or forecast skill.",
            "Lag scans are exploratory sensitivity diagnostics and do not establish propagation time.",
        ],
    }


def episode_reproduction(p: pd.DataFrame, c: pd.DataFrame, jan: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for episode in jan.get("episodes", []):
        start = pd.Timestamp(episode["start_utc"])
        end = pd.Timestamp(episode["end_utc"])
        pp = p.loc[p.timestamp_utc.between(start, end)].copy()
        cc = c.drop_duplicates("timestamp_utc").loc[lambda x: x.timestamp_utc.between(start, end)].copy()
        pmax = pp.loc[pp.observed_ft_mllw.idxmax()] if len(pp) else None
        cmax = cc.loc[cc.native_gage_height_ft.idxmax()] if len(cc) else None
        out.append({
            "episode_id": episode["episode_id"],
            "window_start_utc": start,
            "window_end_utc": end,
            "source_reconstruction_peak": episode.get("portland_peak_utc"),
            "recomputed_portland_peak_utc": pmax.timestamp_utc if pmax is not None else None,
            "recomputed_portland_peak_ft_mllw": pmax.observed_ft_mllw if pmax is not None else None,
            "recomputed_camp_peak_utc": cmax.timestamp_utc if cmax is not None else None,
            "recomputed_camp_peak_ft_native_navd88": cmax.native_gage_height_ft if cmax is not None else None,
            "camp_records_in_window": len(cc),
            "datum_comparison_allowed": False,
        })
    return out


def ndbc_reconcile(profiles: dict[str, Any], jan: dict[str, Any]) -> dict[str, Any]:
    entries = [x for x in profiles.get("files", []) if x.get("file") == "NDBC_44007_202401_D6_v00.nc"]
    if not entries:
        return {"status": "missing_profile_entry"}
    f = entries[0]
    vars_ = f.get("variables", {})
    wave_names = [
        "sea_surface_wave_significant_height",
        "sea_surface_wave_period_at_variance_spectral_density_maximum",
        "sea_surface_wave_mean_period_from_variance_spectral_density_second_frequency_moment",
        "sea_surface_wave_from_direction",
    ]
    wave = {}
    for name in wave_names:
        v = vars_.get(name, {})
        wave[name] = {k: v.get(k) for k in ("dimensions", "shape", "dtype", "units", "_FillValue", "nonmissing_count", "masked_count")}
    qc_names = [x for x in f.get("qc_variables", []) if any(x.startswith(w) for w in wave_names)]
    windows = {}
    for label, record in jan.get("ndbc_44007", {}).items():
        day = "2024-01-10" if label == "january_10" else "2024-01-13" if label == "january_13" else None
        slots = pd.date_range(f"{day}T00:10:00Z", f"{day}T23:40:00Z", freq="30min") if day else []
        windows[label] = {
            "interpreted_calendar_day_window_utc": [slots[0] if len(slots) else None, slots[-1] if len(slots) else None],
            "expected_half_hour_slots": len(slots),
            "profiled_wave_records": record.get("wave_records"),
            "profiled_meteorological_records": record.get("meteorological_records"),
            "record_level_timestamps_available": False,
            "missing_slot_timestamps_reproducible": False,
        }
    return {
        "status": "profile_metadata_reconciled_record_level_qc_not_reproducible",
        "source_file": f.get("path"),
        "bytes": f.get("bytes"),
        "profile_sha256_not_available": True,
        "global_time_coverage": f.get("time_coverages", {}).get("time"),
        "wave_time_coverage": f.get("time_coverages", {}).get("time_waves"),
        "wave_variables": wave,
        "wave_qc_variables_present": qc_names,
        "qc_code_counts": "not present in ndbc-profiles.json or january-2024-reconstruction.json",
        "qc1_vs_qc3_exact_record_counts": "not independently reproducible without NDBC_44007_202401_D6_v00.nc",
        "units_reconciled": {
            "significant_wave_height": wave.get("sea_surface_wave_significant_height", {}).get("units"),
            "peak_period": wave.get("sea_surface_wave_period_at_variance_spectral_density_maximum", {}).get("units"),
            "mean_period": wave.get("sea_surface_wave_mean_period_from_variance_spectral_density_second_frequency_moment", {}).get("units"),
            "wave_direction": wave.get("sea_surface_wave_from_direction", {}).get("units"),
            "meteorological_context": "profile variables identify m/s, degrees clockwise from North, and Pa where present",
        },
        "windows": windows,
        "limitations": [
            "The input profile preserves dimensions, coverage, variable metadata, and nonmissing/masked totals but not individual timestamps or QC-code frequency tables.",
            "The two reconstruction windows provide aggregate wave-record counts and min/max values, not record-level QC flags.",
            "No QC1 or QC3 classification was inferred from min/max values.",
        ],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, default=Path("/tmp/sacocast-longrun"))
    ap.add_argument("--output", type=Path, default=Path("/tmp/sacocast-full-s2/results/s2-reproduction.json"))
    args = ap.parse_args()
    p, c, profiles, jan = read_inputs(args.input)
    paths = {
        "portland": args.input / "analysis/portland-water-levels.csv.gz",
        "camp_ellis": args.input / "analysis/camp-ellis-native.csv.gz",
        "ndbc_profiles": args.input / "analysis/ndbc-profiles.json",
        "january_reconstruction": args.input / "analysis/january-2024-reconstruction.json",
    }
    result = {
        "schema_version": 1,
        "analysis": "SCI-002 S2 archive-wide quantitative validation",
        "inputs": {k: {"path": str(v), "bytes": v.stat().st_size, "sha256": sha256(v)} for k, v in paths.items()},
        "archive_rows": {"portland": len(p), "camp_ellis": len(c)},
        "quality_and_denominators": quality_summary(p, c),
        "camp_ellis_coverage": {"overall": gap_summary(c), "annual": annual_coverage(c)},
        "cross_station_relationships": relationships(p, c),
        "january_event_reproduction": episode_reproduction(p, c, jan),
        "ndbc_qc_window_unit_reconciliation": ndbc_reconcile(profiles, jan),
        "scientific_constraints": [
            "No datum conversion was performed.",
            "No forecast skill or causality claim is made.",
            "Portland thresholds and Camp Ellis native values are not transferred between stations.",
            "All correlations and lag scans are descriptive and sensitivity diagnostics.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(clean(result), indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": str(args.output), "sha256": sha256(args.output), "bytes": args.output.stat().st_size, "pairs": result["cross_station_relationships"]["strict_approved_no_qualifier"]["pairs"]}, indent=2))


if __name__ == "__main__":
    main()
