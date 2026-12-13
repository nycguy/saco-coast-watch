import importlib.util
import json
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "s2_reproduce.py"
spec = importlib.util.spec_from_file_location("s2_reproduce", SCRIPT)
mod = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mod)


def test_archive_qualification_and_denominators():
    p, c, profiles, jan = mod.read_inputs(Path("/tmp/sacocast-longrun"))
    q = mod.quality_summary(p, c)
    assert len(p) == 937688
    assert len(c) == 932420
    assert q["portland"]["qualified_qv_all_flags_zero_rows"] == 921179
    assert q["camp_ellis"]["approved_rows"] == 916925
    assert q["camp_ellis"]["provisional_rows"] == 15495
    assert q["camp_ellis"]["strict_approved_no_qualifier_rows"] == 916865
    coverage = mod.gap_summary(c)
    assert coverage["missing_slots_full_archive_span"] == 308
    assert coverage["gaps_gt_6min"] == 31
    assert coverage["longest_gap_minutes"] == 612.0


def test_relationship_lag_season_holdout_reproduction():
    p, c, _, _ = mod.read_inputs(Path("/tmp/sacocast-longrun"))
    r = mod.relationships(p, c)
    assert r["strict_approved_no_qualifier"]["pairs"] == 910300
    assert round(r["strict_approved_no_qualifier"]["departure_vs_camp_anomaly"]["pearson_r"], 6) == 0.111988
    assert r["lag_scan_6min_steps_minus_120_to_plus_120"]["best_absolute_pearson"]["lag_minutes_camp_minus_portland"] == 0
    assert set(r["seasonal"]) == {"DJF", "MAM", "JJA", "SON"}
    assert r["holdout"]["development_2016_2023"]["departure_vs_camp_anomaly"]["n"] == 667863
    assert r["holdout"]["holdout_2024_2026"]["departure_vs_camp_anomaly"]["n"] == 242437


def test_ndbc_profile_and_reconstruction_limits_are_explicit():
    _, _, profiles, jan = mod.read_inputs(Path("/tmp/sacocast-longrun"))
    n = mod.ndbc_reconcile(profiles, jan)
    assert n["status"] == "profile_metadata_reconciled_record_level_qc_not_reproducible"
    assert n["wave_time_coverage"]["records"] == 1485
    assert n["wave_variables"]["sea_surface_wave_significant_height"]["units"] == "m"
    assert n["windows"]["january_10"]["expected_half_hour_slots"] == 48
    assert n["windows"]["january_13"]["profiled_wave_records"] == 47
    assert n["qc1_vs_qc3_exact_record_counts"].startswith("not independently reproducible")

