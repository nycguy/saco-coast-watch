#!/usr/bin/env python3
"""Validate the permission-cleared Island View Street derivative consumer."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import struct
from pathlib import Path


CONSUMER = Path("data/research/sci-002-full-backlog/island-view-street-identity-consumer.json")
SOURCE_ROOT = Path("research/sci-002-full-backlog/results/continuation/roads")
EXPECTED_SOURCE = "9cf8348035369f4a9499f7f269b07186f9601614"
EXPECTED_CONSUMER = {"bytes": 5349, "sha256": "46ee6d8c8ad7a42befee3688812117547c810314c1e998e209a550e311722df4"}
EXPECTED_ARTIFACTS = {
    "ROAD-DERIVATIVE-IDENTITY-HANDOFF.md": {
        "source_path": "research/sci-002-full-backlog/results/continuation/roads/ROAD-DERIVATIVE-IDENTITY-HANDOFF.md",
        "candidate_path": "data/research/sci-002-full-backlog/results/continuation/roads/ROAD-DERIVATIVE-IDENTITY-HANDOFF.md",
        "git_blob_sha": "da5fa27a22ea64727bbd8e51400629a3a44c337c",
        "bytes": 3580,
        "sha256": "4b27369ffd4a366730edb3d98bd7bbe5da28d09bdccb85d0ab64680591483f48",
    },
    "island-view-street-derivative-identity.json": {
        "source_path": "research/sci-002-full-backlog/results/continuation/roads/island-view-street-derivative-identity.json",
        "candidate_path": "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-derivative-identity.json",
        "git_blob_sha": "4c61b70e219db0e1248aae8e1d48b113443881b9",
        "bytes": 4893,
        "sha256": "5ef074ca6387e4294e49263e957134be9f9a35d394321a8cd95ee889e9819936",
    },
    "island-view-street-longitudinal-profile.csv": {
        "source_path": "research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv",
        "candidate_path": "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv",
        "git_blob_sha": "eb3b8d83a46e4e41e2e3664308b3b7fc1e4b3ea3",
        "bytes": 10377,
        "sha256": "52c0b2c19411d41c1a6da8ffdd520e2f300ec08a41bdd8470124c268b015d1f4",
    },
    "island-view-street-longitudinal-profile.png": {
        "source_path": "research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.png",
        "candidate_path": "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.png",
        "git_blob_sha": "279bf64b68859f5793264bb1187a1ae8e2e88dd4",
        "bytes": 128032,
        "sha256": "2527d57dc17002dfaa2c0910d9ac6443007e9ff34518b777d6b09386190a15b4",
    },
    "island-view-street-verified-locations-map.png": {
        "source_path": "research/sci-002-full-backlog/results/continuation/roads/island-view-street-verified-locations-map.png",
        "candidate_path": "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-verified-locations-map.png",
        "git_blob_sha": "097b2383f5bdd92e66b27aff3c451788c08e54ed",
        "bytes": 109878,
        "sha256": "68fa999a56f69e92cdfd3874d3fb023d7ab7fea0adbe959696547b48f7ab07de",
    },
}


def _paths_for(root: Path, metadata: dict) -> list[Path]:
    paths = []
    for key in ("source_path", "candidate_path"):
        path = root / metadata[key]
        if path.is_file():
            paths.append(path)
    if not paths:
        raise ValueError(f"missing derivative artifact: {metadata['source_path']}")
    return paths


def _close(actual, expected, tolerance=0.000001):
    return math.isclose(float(actual), float(expected), abs_tol=tolerance)


def _png_dimensions(raw: bytes) -> tuple[int, int]:
    if not raw.startswith(b"\x89PNG\r\n\x1a\n") or len(raw) < 24:
        raise ValueError("PNG signature or IHDR is invalid")
    if raw[12:16] != b"IHDR":
        raise ValueError("PNG IHDR is missing")
    width, height = struct.unpack(">II", raw[16:24])
    if width <= 0 or height <= 0:
        raise ValueError("PNG dimensions are not positive")
    return width, height


def validate(root: Path) -> dict:
    consumer_path = root / CONSUMER
    if not consumer_path.is_file():
        raise ValueError("missing Island View Street consumer")
    consumer_raw = consumer_path.read_bytes()
    if len(consumer_raw) != EXPECTED_CONSUMER["bytes"] or hashlib.sha256(consumer_raw).hexdigest() != EXPECTED_CONSUMER["sha256"]:
        raise ValueError("consumer bytes are not the independently pinned publication")
    consumer = json.loads(consumer_raw.decode("utf-8"))
    if consumer.get("source_commit") != EXPECTED_SOURCE:
        raise ValueError("source commit is not the immutable SCI-002 continuation")
    if consumer.get("production_eligible") is not False or consumer.get("operational_use") != "disabled":
        raise ValueError("consumer is not explicitly research-only and operationally disabled")
    road = consumer.get("road") or {}
    if (road.get("name"), road.get("e911_objectid"), road.get("crs")) != ("Island View Street", 103539, "EPSG:26919"):
        raise ValueError("wrong road identity or CRS")
    if road.get("vertical_reference") != "NAVD88 with project Geoid18 context; no datum conversion" or road.get("chainage_direction") != "northwest_to_southeast":
        raise ValueError("consumer vertical datum or chainage direction is invalid")
    if road.get("profile_sample_count") != 115 or road.get("valid_profile_sample_count") != 115:
        raise ValueError("profile count is not 115 valid rows")
    roles = consumer.get("measurement_roles") or {}
    if roles.get("native_raster_minimum") != "native 1 m raster centerline sample; terrain-centerline candidate" or roles.get("published_low_point_derivative") != "producer-published terrain derivative at the E911 alignment":
        raise ValueError("measurement roles are invalid")

    files = consumer.get("producer_artifacts") or {}
    if set(files) != set(EXPECTED_ARTIFACTS):
        raise ValueError("authorized derivative file set is incomplete or unexpected")
    resolved = {}
    for name, expected in EXPECTED_ARTIFACTS.items():
        metadata = files.get(name)
        if metadata != expected:
            raise ValueError(f"independent artifact pin mismatch: {name}")
        paths = _paths_for(root, expected)
        for path in paths:
            raw = path.read_bytes()
            if len(raw) != expected["bytes"] or hashlib.sha256(raw).hexdigest() != expected["sha256"]:
                raise ValueError(f"byte/hash mismatch: {name}")
            if name.endswith(".png"):
                _png_dimensions(raw)
        resolved[name] = paths[0]

    identity_path = resolved["island-view-street-derivative-identity.json"]
    identity = json.loads(identity_path.read_text(encoding="utf-8"))
    if identity["road"]["name"] != "Island View Street" or identity["road"]["objectid"] != 103539:
        raise ValueError("identity artifact names the wrong road")
    if identity["road"].get("vertical_reference") != "NAVD88 with project Geoid18 context; no datum conversion":
        raise ValueError("identity artifact vertical datum is invalid")
    if identity["road"].get("direction_a_start_northwest") != [388088.541, 4813505.286] or identity["road"].get("direction_b_end_southeast") != [388200.685, 4813489.915]:
        raise ValueError("identity artifact endpoints or direction are invalid")
    if identity["road"].get("crs") != "EPSG:26919" or identity["profile_summary"]["valid_sample_count"] != 115:
        raise ValueError("identity artifact CRS or sample count is invalid")
    if identity["road"].get("direction_a_start_northwest") != [388088.541, 4813505.286] or identity["road"].get("direction_b_end_southeast") != [388200.685, 4813489.915]:
        raise ValueError("identity artifact endpoints or direction are invalid")
    if identity.get("selection_method", {}).get("source_code_for_both_verified_locations") != 2 or identity.get("selection_method", {}).get("source_name_for_both_verified_locations") != "NOAA_2022_2023":
        raise ValueError("identity artifact source semantics are invalid")
    identity_measurements = identity.get("verified_measurements") or []
    if len(identity_measurements) != 2:
        raise ValueError("identity artifact must retain both verified minima")
    expected_identity = {
        "native-raster-minimum": (3.5399999618530273, 11.614173103192346, [388091.46652529854, 4813504.68744064], 2.986129866539705, 110.48680506196908),
        "published-low-point-derivative": (3.7100000381469727, 12.171916135652797, [388197.71476400265, 4813490.222684416], 110.48680506196908, 2.9861298665396987),
    }
    for item in identity_measurements:
        expected = expected_identity.get(item.get("id"))
        if not expected or not _close(item.get("elevation_m_navd88"), expected[0]) or not _close(item.get("elevation_ft_navd88"), expected[1]) or not all(_close(actual, wanted) for actual, wanted in zip(item.get("profile_sample_coordinate_epsg26919", []), expected[2])) or not _close(item.get("profile_chainage_from_northwest_m"), expected[3]) or not _close(item.get("chainage_from_southeast_m"), expected[4]):
            raise ValueError("identity artifact measurement values or units are invalid")
    if not _close(identity.get("identity_reconciliation", {}).get("raster_minimum_to_published_point_distance_m"), 107.17004167408255, 0.001):
        raise ValueError("identity artifact cell-center distance is invalid")

    with resolved["island-view-street-longitudinal-profile.csv"].open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    required_headers = {"chainage_from_northwest_m", "elevation_m_navd88", "elevation_ft_navd88", "sample_x_epsg26919", "sample_y_epsg26919", "sample_role"}
    if set(rows[0]) != required_headers:
        raise ValueError("profile columns are malformed")
    if len(rows) != 115:
        raise ValueError(f"expected 115 profile rows, found {len(rows)}")
    try:
        numeric_rows = [{key: float(row[key]) for key in required_headers if key != "sample_role"} | {"sample_role": row["sample_role"]} for row in rows]
    except (TypeError, ValueError, KeyError) as exc:
        raise ValueError("profile contains malformed numeric fields") from exc
    chainage = [row["chainage_from_northwest_m"] for row in numeric_rows]
    if chainage[0] != 0 or not all(b > a for a, b in zip(chainage, chainage[1:])):
        raise ValueError("profile chainage is not strictly monotonic from northwest")
    if not _close(chainage[-1], 113.472934929):
        raise ValueError("profile endpoint chainage is incorrect")
    roles = {row["sample_role"] for row in numeric_rows}
    if "native_raster_minimum" not in roles or "published_low_point_derivative" not in roles:
        raise ValueError("verified profile roles are missing")

    measurements = consumer["verified_measurements"]
    if not _close(measurements["native_raster_minimum_m_navd88"], 3.539999962):
        raise ValueError("native minimum changed")
    if not _close(measurements["published_derivative_m_navd88"], 3.710000038):
        raise ValueError("published derivative changed")
    distances = consumer["recomputed_distances_m"]
    if not _close(distances["cell_center_to_published_point"], 107.170041674, 0.001):
        raise ValueError("cell-center distance is not recomputed from unrounded coordinates")
    if not _close(distances["centerline_sample_to_published_point"], 107.228342337, 0.001):
        raise ValueError("centerline-sample distance is not recomputed from unrounded coordinates")
    native = next((row for row in numeric_rows if row["sample_role"] == "native_raster_minimum"), None)
    published = next((row for row in numeric_rows if row["sample_role"] == "published_low_point_derivative"), None)
    if not native or not published:
        raise ValueError("required measurement rows are missing")
    expected_native = measurements["native_raster_minimum_sample_coordinate_epsg26919"]
    expected_published = measurements["published_derivative_coordinate_epsg26919"]
    if not all(_close(native[key], value, 0.000001) for key, value in zip(("sample_x_epsg26919", "sample_y_epsg26919"), expected_native)):
        raise ValueError("native minimum coordinates do not match the consumer")
    if not all(_close(published[key], value, 0.000001) for key, value in zip(("sample_x_epsg26919", "sample_y_epsg26919"), expected_published)):
        raise ValueError("published derivative coordinates do not match the consumer")
    if _close(native["sample_x_epsg26919"], published["sample_x_epsg26919"], 0.000001) and _close(native["sample_y_epsg26919"], published["sample_y_epsg26919"], 0.000001):
        raise ValueError("measurement points must remain distinct")
    if not _close(math.hypot(expected_native[0] - expected_published[0], expected_native[1] - expected_published[1]), distances["centerline_sample_to_published_point"], 0.001):
        raise ValueError("centerline distance does not derive from the pinned coordinates")
    if not _close(math.hypot(measurements["native_raster_minimum_cell_center_epsg26919"][0] - expected_published[0], measurements["native_raster_minimum_cell_center_epsg26919"][1] - expected_published[1]), distances["cell_center_to_published_point"], 0.001):
        raise ValueError("cell-center distance does not derive from the pinned coordinates")
    if not _close(distances.get("cell_center_to_alignment_offset"), 0.1769265784735297) or not _close(distances.get("sample_to_cell_center_offset"), 0.19000000000000003):
        raise ValueError("roadway offset semantics are invalid")
    if not _close(native["chainage_from_northwest_m"], measurements["native_raster_minimum_chainage_from_northwest_m"], 0.000001) or not _close(published["chainage_from_northwest_m"], measurements["published_derivative_chainage_from_northwest_m"], 0.000001):
        raise ValueError("profile chainage roles do not match the consumer")
    if measurements.get("source_code") != 2 or measurements.get("source_name") != "NOAA_2022_2023":
        raise ValueError("source code or source identity is invalid")
    publication_manifest = root / "data/publication-manifest.json"
    if publication_manifest.is_file():
        manifest = json.loads(publication_manifest.read_text(encoding="utf-8"))
        expected_manifest_entries = {
            "data/research/sci-002-full-backlog/island-view-street-identity-consumer.json": EXPECTED_CONSUMER,
            "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv": EXPECTED_ARTIFACTS["island-view-street-longitudinal-profile.csv"],
            "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.png": EXPECTED_ARTIFACTS["island-view-street-longitudinal-profile.png"],
            "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-verified-locations-map.png": EXPECTED_ARTIFACTS["island-view-street-verified-locations-map.png"],
        }
        for path, expected in expected_manifest_entries.items():
            entry = manifest.get("datasets", {}).get(path)
            if not entry or entry.get("path") != path or int(entry.get("bytes", -1)) != expected["bytes"] or entry.get("sha256") != expected["sha256"]:
                raise ValueError(f"publication manifest integrity evidence is missing or mismatched: {path}")
    return {"status": "passed", "profile_rows": len(rows), "files": len(files), "road": road["name"]}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path, nargs="?", default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    print(json.dumps(validate(args.root), sort_keys=True))
