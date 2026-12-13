import datetime as dt
import importlib.util
from pathlib import Path


MODULE_PATH = Path(__file__).parents[1] / "scripts" / "archive_wide_analysis.py"
SPEC = importlib.util.spec_from_file_location("archive_wide_analysis", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_percentile_is_deterministic_and_interpolated():
    assert MODULE.percentile([1, 2, 3, 4], 0.5) == 2.5
    assert MODULE.percentile([], 0.5) is None


def test_annual_coverage_uses_six_minute_span_denominator():
    base = dt.datetime(2024, 1, 1, tzinfo=dt.timezone.utc)
    rows = [
        {"timestamp": base, "eligible": True},
        {"timestamp": base + dt.timedelta(minutes=6), "eligible": False},
        {"timestamp": base + dt.timedelta(minutes=12), "eligible": True},
    ]
    result = MODULE.annual_coverage(rows)["2024"]
    assert result["raw_rows"] == 3
    assert result["qualified_rows"] == 2
    assert result["span_expected_6min_samples"] == 3
    assert result["qualified_span_coverage_fraction"] == 0.666667


def test_episode_summary_keeps_peak_and_departure_separate():
    episodes = [
        {"episode_id": "a", "portland_peak_ft_mllw": 12.8, "portland_departure_at_peak_ft": 3.1, "duration_above_12h": 0.5},
        {"episode_id": "b", "portland_peak_ft_mllw": 14.2, "portland_departure_at_peak_ft": 1.0, "duration_above_12h": 2.0},
    ]
    result = MODULE.episode_summary(episodes)
    assert result["maximum_peak_episode_id"] == "b"
    assert result["maximum_departure_episode_id"] == "a"
    assert result["episodes_above_13ft"] == 1
    assert result["episodes_above_14ft"] == 1
