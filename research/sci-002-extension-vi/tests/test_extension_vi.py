import json
from pathlib import Path


ROOT = Path(__file__).parents[1]


def load(name):
    return json.loads((ROOT / "results" / name).read_text())


def test_usgs_operational_addendum_is_native_navd88_and_provisional():
    result = load("operational-usgs-camp-ellis-addendum.json")
    assert result["observations"]["record_count"] == 1
    record = result["observations"]["records"][0]
    assert record["vertical_reference"] == "NAVD88"
    assert record["qualifier"] == "P"
    assert result["qualification"]["operational_use"] == "not_authorized"


def test_historical_validation_preserves_two_official_event_anchors():
    result = load("historical-usgs-sir-2020-5048-validation.json")
    records = result["station_evidence"]["records"]
    assert [r["peak_total_water_level_ft_navd88"] for r in records] == [8.10, 7.81]
    assert all(r["event"] for r in records)
    assert result["validation_use"]["production_eligible"] is False


def test_noaa_h08258_preserves_native_mean_low_water_wording():
    result = load("noaa-h08258-datum-wording-audit.json")
    native = result["native_metadata"]
    assert native["landing_page_vertical_datum_text"] == "Mean Low Water"
    assert native["H93_vertical_datum_text"] == "Mean Low Water"
    assert native["metadata_contains_literal_MLLW"] is False


def test_aoi_infrastructure_derivative_separates_envelope_and_exact_aoi():
    result = load("aoi-infrastructure-exposure.json")
    buildings = result["building_footprints_vulnerability"]
    assert buildings["source_features_returned_by_envelope"] == 446
    assert buildings["exact_aoi_intersecting_features"] == 361
    assert buildings["envelope_false_positive_features_excluded"] == 85
    assert result["implementation_contract"]["production_eligible"] is False

