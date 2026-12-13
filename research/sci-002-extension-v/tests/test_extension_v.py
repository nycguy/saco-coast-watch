import gzip
import json
from pathlib import Path

from shapely.geometry import Polygon

from scripts.derive_exposure_metrics import arcgis_polygon_union
from scripts.parse_hyd93_a93 import parse
from scripts.qualify_operational_sources import summarize_rows


def test_arcgis_shell_and_hole_are_not_double_counted():
    response = {"features": [{"geometry": {"rings": [
        [[0, 0], [0, 10], [10, 10], [10, 0], [0, 0]],
        [[2, 2], [8, 2], [8, 8], [2, 8], [2, 2]],
    ]}}]}
    result = arcgis_polygon_union(response, Polygon([[-1, -1], [11, -1], [11, 11], [-1, 11]]))
    assert round(result.area, 6) == 64


def test_missing_operational_values_are_counted_explicitly():
    result = summarize_rows(["time", "height"], [["2026-01-01", 1], ["2026-01-02", None]])
    assert result["missing_by_column"] == {"time": 0, "height": 1}
    assert result["first_time"] == "2026-01-01"


def test_noaa_a93_parser_uses_only_known_soundings(tmp_path):
    source = tmp_path / "sample.a93.gz"
    def row(value):
        return f"{'H08258':<8}{43460000:9d}{-70370000:10d}{value:6d}0711\n".encode()
    source.write_bytes(gzip.compress(
        row(10) + row(999999)
    ))
    result = parse(source)
    assert result["record_count"] == 2
    assert result["known_soundings"] == 1
    assert result["value_median_m"] == 1.0


def test_reconciled_exposure_totals_and_row_count_are_closed():
    result_path = Path(__file__).parents[1] / "results" / "aoi-wide-exposure-comparison.json"
    result = json.loads(result_path.read_text())
    assert len(result["segments"]) == 76
    assert len(result["by_named_road"]) == 30
    totals = {
        name: round(sum(row[f"{name}_length_m"] for row in result["segments"]), 3)
        for name in ("HAT", "HAT_plus_1_6", "HAT_plus_3_9")
    }
    assert totals == {"HAT": 3.174, "HAT_plus_1_6": 163.851, "HAT_plus_3_9": 2383.505}
    assert result["reconciliation"]["promotion"].startswith("Use the authoritative")
