import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path

import unittest

sys.path.insert(0, str(Path(__file__).parents[1]))

from research.issue15_forecast_archive.forecast_archive import (  # noqa: E402
    append_forecast,
    append_observation,
    metrics,
    new_archive,
    select_latest_available,
    verify_event,
    validate_forecast_run,
)


STATION = "8418150"
VARIABLE = "water_level"
UNIT = "ft"
DATUM = "MLLW"
PEAK = "2024-01-10T12:00:00Z"


def run(issue_hour: int, value: float, product: str = "RR9-20240110"):
    issued = f"2024-01-09T{issue_hour:02d}:00:00Z"
    payload = f"{issued}:{value}"
    return {
        "source": "NWS-GYX-RR9",
        "source_role": "operational_forecast",
        "product_id": product,
        "station_id": STATION,
        "variable": VARIABLE,
        "unit": UNIT,
        "datum": DATUM,
        "issued_at": issued,
        "fetched_at": "2024-01-09T23:00:00Z",
        "values": [{"valid_at": PEAK, "value": value}],
        "raw_payload": payload,
        "raw_payload_sha256": hashlib.sha256(payload.encode()).hexdigest(),
    }


def obs(value=13.0, observed_at=PEAK):
    return {
        "station_id": STATION,
        "variable": VARIABLE,
        "unit": UNIT,
        "datum": DATUM,
        "observed_at": observed_at,
        "value": value,
        "quality": "verified",
    }


def populated_archive():
    archive = new_archive()
    for issue_hour, value in ((0, 12.0), (4, 12.2), (6, 12.6), (8, 12.8), (10, 12.9)):
        append_forecast(archive, run(issue_hour, value))
    append_observation(archive, obs(12.8, "2024-01-10T11:00:00Z"))
    append_observation(archive, obs())
    return archive


def test_utc_and_issue_valid_contract_rejects_naive_and_preissue_values():
    bad = run(0, 12.0)
    bad["issued_at"] = "2024-01-09T00:00:00"
    with unittest.TestCase().assertRaisesRegex(ValueError, "UTC offset"):
        validate_forecast_run(bad)
    bad = run(0, 12.0)
    bad["values"][0]["valid_at"] = "2024-01-08T23:00:00Z"
    with unittest.TestCase().assertRaisesRegex(ValueError, "before issuance"):
        validate_forecast_run(bad)


def test_duplicate_is_suppressed_and_changed_payload_is_versioned():
    archive = new_archive()
    first = run(0, 12.0)
    assert append_forecast(archive, first) != "duplicate"
    assert append_forecast(archive, first) == "duplicate"
    revised = run(0, 12.1)
    key = append_forecast(archive, revised)
    assert key != "duplicate"
    assert len(archive["forecasts"]) == 2
    assert archive["forecasts"][1]["revision"] == 1
    assert archive["forecasts"][1]["revision_of"] == archive["forecasts"][0]["archive_key"]


def test_non_operational_forecast_roles_are_rejected():
    bad = run(0, 12.0)
    bad["source_role"] = "astronomical_prediction"
    with unittest.TestCase().assertRaisesRegex(ValueError, "source_role"):
        validate_forecast_run(bad)


def test_malformed_forecast_records_are_ignored_by_selection():
    malformed = run(0, 12.0)
    malformed["values"] = [{"valid_at": PEAK, "value": "not-a-number"}]
    assert select_latest_available(
        [{}, malformed], cutoff="2024-01-09T23:00:00Z", station_id=STATION,
        variable=VARIABLE, unit=UNIT, datum=DATUM,
        window_start="2024-01-10T00:00:00Z", window_end="2024-01-10T23:59:59Z",
    ) is None


def test_selection_rejects_preissue_values_and_fetches_before_issue():
    preissue = run(0, 12.0)
    preissue["values"] = [{"valid_at": "2024-01-08T23:00:00Z", "value": 12.0}]
    preissue["raw_payload"] = "preissue"
    preissue["raw_payload_sha256"] = hashlib.sha256(b"preissue").hexdigest()
    early_fetch = run(0, 12.1)
    early_fetch["fetched_at"] = "2024-01-08T23:00:00Z"
    early_fetch["raw_payload"] = "early-fetch"
    early_fetch["raw_payload_sha256"] = hashlib.sha256(b"early-fetch").hexdigest()
    assert select_latest_available(
        [preissue, early_fetch], cutoff="2024-01-09T23:00:00Z", station_id=STATION,
        variable=VARIABLE, unit=UNIT, datum=DATUM,
        window_start="2024-01-10T00:00:00Z", window_end="2024-01-10T23:59:59Z",
    ) is None


def test_raw_payload_hash_must_match_payload():
    bad = run(0, 12.0)
    bad["raw_payload_sha256"] = hashlib.sha256(b"different").hexdigest()
    with unittest.TestCase().assertRaisesRegex(ValueError, "does not match"):
        validate_forecast_run(bad)


def test_malformed_observations_are_ignored_by_verification():
    archive = new_archive()
    append_observation(archive, obs())
    archive["observations"].append({"station_id": STATION, "quality": "verified", "value": "bad"})
    result = verify_event(
        archive, event_id="malformed-observation", station_id=STATION,
        variable=VARIABLE, unit=UNIT, datum=DATUM,
        event_start="2024-01-10T00:00:00Z", event_end="2024-01-10T23:59:59Z",
    )
    assert result["status"] == "insufficient_sample"


def test_unhashable_quality_and_missing_collections_are_safe():
    archive = new_archive()
    archive["observations"].append({"station_id": STATION, "quality": [], "value": 12.0})
    result = verify_event(
        archive, event_id="unhashable-quality", station_id=STATION,
        variable=VARIABLE, unit=UNIT, datum=DATUM,
        event_start="2024-01-10T00:00:00Z", event_end="2024-01-10T23:59:59Z",
    )
    assert result["status"] == "missing_observation"
    assert verify_event({"observations": []}, event_id="missing-forecasts", station_id=STATION,
                        variable=VARIABLE, unit=UNIT, datum=DATUM,
                        event_start="2024-01-10T00:00:00Z", event_end="2024-01-10T23:59:59Z")["status"] == "missing_observation"


def test_naive_datetime_objects_are_rejected():
    bad = obs()
    bad["observed_at"] = datetime(2024, 1, 10, 12)
    with unittest.TestCase().assertRaisesRegex(ValueError, "UTC offset"):
        append_observation(new_archive(), bad)


def test_fixed_lead_cutoff_selects_latest_available_without_lookahead():
    archive = populated_archive()
    selected = select_latest_available(
        archive["forecasts"], cutoff="2024-01-09T06:00:00Z", station_id=STATION,
        variable=VARIABLE, unit=UNIT, datum=DATUM, window_start="2024-01-10T00:00:00Z", window_end="2024-01-10T23:59:59Z",
    )
    assert selected["issued_at"] == "2024-01-09T06:00:00Z"
    assert selected["forecast_value"] == 12.6
    assert select_latest_available(
        archive["forecasts"], cutoff="2024-01-09T05:59:59Z", station_id=STATION,
        variable=VARIABLE, unit=UNIT, datum=DATUM, window_start="2024-01-10T00:00:00Z", window_end="2024-01-10T23:59:59Z",
    )["issued_at"] == "2024-01-09T04:00:00Z"


def test_verification_has_24_12_6_3_cutoffs_and_no_synthetic_fill():
    empty_forecast_archive = new_archive()
    append_observation(empty_forecast_archive, obs(12.8, "2024-01-10T11:00:00Z"))
    append_observation(empty_forecast_archive, obs())
    result = verify_event(empty_forecast_archive, event_id="jan-10", station_id=STATION, variable=VARIABLE, unit=UNIT, datum=DATUM, event_start="2024-01-10T00:00:00Z", event_end="2024-01-10T23:59:59Z")
    assert result["status"] == "ok"
    assert [row["lead_hours"] for row in result["lead_results"]] == [24, 12, 6, 3]
    assert all(row["status"] == "missing_forecast" for row in result["lead_results"])

    archive = new_archive()
    append_observation(archive, obs(12.8, "2024-01-10T11:00:00Z"))
    append_observation(archive, obs())
    # Only a 6-hour capture exists. It is valid for the 6-hour and 3-hour
    # cutoffs, but must not be backfilled into the 24-hour or 12-hour rows.
    for issue_at, value in (("2024-01-10T06:00:00Z", 12.9),):
        item = run(0, value, product=issue_at)
        item["issued_at"] = issue_at
        item["fetched_at"] = "2024-01-10T12:01:00Z"
        item["raw_payload"] = issue_at
        item["raw_payload_sha256"] = hashlib.sha256(issue_at.encode()).hexdigest()
        item["values"] = [{"valid_at": PEAK, "value": value}]
        append_forecast(archive, item)
    result = verify_event(archive, event_id="jan-10", station_id=STATION, variable=VARIABLE, unit=UNIT, datum=DATUM, event_start="2024-01-10T00:00:00Z", event_end="2024-01-10T23:59:59Z")
    statuses = {row["lead_hours"]: row["status"] for row in result["lead_results"]}
    assert statuses[24] == "missing_forecast"
    assert statuses[12] == "missing_forecast"
    assert statuses[6] == "eligible"
    assert statuses[3] == "eligible"


def test_exact_identity_blocks_cross_station_variable_unit_or_datum_matches():
    archive = populated_archive()
    wrong = run(2, 12.5)
    wrong["station_id"] = "CAMPE"
    assert select_latest_available(
        [wrong], cutoff="2024-01-09T23:00:00Z", station_id=STATION, variable=VARIABLE, unit=UNIT, datum=DATUM,
        window_start="2024-01-10T00:00:00Z", window_end="2024-01-10T23:59:59Z",
    ) is None
    assert verify_event(
        {"forecasts": archive["forecasts"], "observations": [{**obs(), "datum": "NAVD88"}]},
        event_id="datum-mismatch", station_id=STATION, variable=VARIABLE, unit=UNIT, datum=DATUM,
        event_start="2024-01-10T00:00:00Z", event_end="2024-01-10T23:59:59Z",
    )["status"] == "missing_observation"


def test_out_of_window_peak_is_rejected():
    archive = new_archive()
    append_observation(archive, obs(12.8, "2024-01-10T11:00:00Z"))
    append_observation(archive, obs())
    with unittest.TestCase().assertRaisesRegex(ValueError, "event window"):
        verify_event(
            archive, event_id="out-of-window", station_id=STATION, variable=VARIABLE,
            unit=UNIT, datum=DATUM, event_start="2024-01-10T00:00:00Z",
            event_end="2024-01-10T23:59:59Z", peak_at="2024-01-11T00:00:00Z",
        )


def test_supplied_peak_must_match_deterministic_observed_peak():
    archive = new_archive()
    append_observation(archive, obs(12.8, "2024-01-10T11:00:00Z"))
    append_observation(archive, obs(12.7, "2024-01-10T10:00:00Z"))
    with unittest.TestCase().assertRaisesRegex(ValueError, "deterministic observed peak"):
        verify_event(
            archive, event_id="peak-mismatch", station_id=STATION, variable=VARIABLE,
            unit=UNIT, datum=DATUM, event_start="2024-01-10T00:00:00Z",
            event_end="2024-01-10T23:59:59Z", peak_at="2024-01-10T12:00:00Z",
        )


def test_revision_number_breaks_issue_and_fetch_ties():
    archive = new_archive()
    first = run(0, 12.0)
    revised = run(0, 12.1)
    revised["raw_payload"] = "revision-1"
    revised["raw_payload_sha256"] = hashlib.sha256(b"revision-1").hexdigest()
    first_key = append_forecast(archive, first)
    revised_key = append_forecast(archive, revised)
    assert revised_key != first_key
    selected = select_latest_available(
        archive["forecasts"], cutoff="2024-01-09T23:00:00Z", station_id=STATION,
        variable=VARIABLE, unit=UNIT, datum=DATUM,
        window_start="2024-01-10T00:00:00Z", window_end="2024-01-10T23:59:59Z",
    )
    assert selected["forecast_value"] == 12.1


def test_single_observation_is_explicitly_insufficient():
    archive = new_archive()
    append_observation(archive, obs())
    result = verify_event(
        archive, event_id="insufficient", station_id=STATION, variable=VARIABLE,
        unit=UNIT, datum=DATUM, event_start="2024-01-10T00:00:00Z",
        event_end="2024-01-10T23:59:59Z",
    )
    assert result["status"] == "insufficient_sample"
    assert result["lead_results"] == []


def test_metrics_are_deterministic_and_do_not_report_missing_rows():
    archive = new_archive()
    append_observation(archive, obs(12.8, "2024-01-10T11:00:00Z"))
    append_observation(archive, obs())
    result = verify_event(archive, event_id="jan-10", station_id=STATION, variable=VARIABLE, unit=UNIT, datum=DATUM, event_start="2024-01-10T00:00:00Z", event_end="2024-01-10T23:59:59Z")
    assert metrics([result]) == {"schema_version": 1, "leads": {}}
    eligible = {"lead_results": [{"status": "eligible", "lead_hours": 24, "signed_error": -1.0, "absolute_error": 1.0, "timing_error_seconds": -3600}]}
    assert metrics([eligible])["leads"]["24"] == {
        "sample_count": 1, "bias": -1.0, "mae": 1.0, "rmse": 1.0, "mean_timing_error_seconds": -3600.0
    }


def load_tests(loader, tests, pattern):
    names = [name for name, value in globals().items() if name.startswith("test_") and callable(value)]
    return unittest.TestSuite(unittest.FunctionTestCase(globals()[name]) for name in sorted(names))
