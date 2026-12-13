import json
import sys
from pathlib import Path

import pytest

SCRIPT_DIR = Path("/tmp/sacocast-full-s34/scripts")
RESULT = Path("/tmp/sacocast-full-s34/results/s34-audit.json")
sys.path.insert(0, str(SCRIPT_DIR))
import audit_s34  # noqa: E402


@pytest.fixture(scope="module")
def audit():
    if not RESULT.exists():
        pytest.fail("run audit_s34.py before the audit tests")
    return json.loads(RESULT.read_text())


def test_source_hashes_and_bytes_are_recorded(audit):
    ledger = {row["name"]: row for row in audit["source_ledger"]}
    assert ledger["roads"]["bytes"] == 28238
    assert ledger["roads"]["sha256"] == audit_s34.EXPECTED["road_geojson_sha256"]
    assert ledger["primary_aoi"]["sha256"] == audit_s34.EXPECTED["aoi_geojson_sha256"]
    assert ledger["enc_protective_geometry"]["sha256"] == audit_s34.EXPECTED["protective_geometry_sha256"]
    assert all(row["raw_persisted"] is False for row in ledger.values())


def test_road_geometry_reproduces_recorded_counts(audit):
    road = audit["road_geometry_recomputation"]
    assert road["crs"] == "EPSG:26919"
    assert road["aoi_crs"] == "EPSG:26919"
    assert road["aoi_valid"] is True
    assert road["source_features"] == 78
    assert road["clipped_line_features"] == 76
    assert road["clipped_geometry_parts"] == 85
    assert abs(road["total_clipped_centerline_length_m"] - 7231.825) < 0.001


def test_disputed_centerline_values_and_profile_gap_are_visible(audit):
    rows = {r["road_name"]: r for r in audit["road_value_comparisons"]}
    assert abs(rows["Eagle Avenue"]["ledger_m_navd88"] - 2.68) < 1e-6
    assert abs(rows["Island View Avenue"]["ledger_m_navd88"] - 2.90) < 1e-6
    assert rows["Island View Street"]["status"] == "discrepancy"
    assert audit["road_profile_metadata"]["selected_profiles"] == []


def test_protective_geometry_reprojects_and_preserves_vertical_nulls(audit):
    protective = audit["protective_geometry_recomputation"]
    assert protective["crs"] == "EPSG:4326"
    assert protective["analysis_crs"] == "EPSG:26919"
    assert protective["reprojection"] == "EPSG:4326 to EPSG:26919, always_xy"
    assert len(protective["aoi_intersections"]) == 1
    item = protective["aoi_intersections"][0]
    assert abs(item["intersection_area_m2"] - 157.505) < 0.01
    assert abs(item["intersection_length_m"] - 52.014) < 0.01
    assert protective["vertical_fields_observed"] == {
        "HEIGHT": [None], "VERDAT": [None], "VERACC": [None], "VERLEN": [None]
    }


def test_public_mgs_exhibit_is_not_mistaken_for_full_archive(audit):
    mgs = audit["mgs_point_cloud_recomputation"]
    assert mgs["records"] == 4906
    assert mgs["artifact_class"].startswith("published compact")
    assert mgs["required_fields_present"] is False
    assert mgs["missing_required_field_row_sample"] == [2325]
    assert any(g["gate"] == "private-mgs-raw" for g in audit["gaps"])


def test_digest_is_stable():
    assert audit_s34.digest(b"SacoCast") == {
        "bytes": 8,
        "sha256": "17a606f12e5ca742ca95ed0b42274ccca7d5e9b3643ee5d6257f3e6f9fafe95f",
    }
