#!/usr/bin/env python3
"""Validate the permission-cleared Island View Street derivative consumer."""

from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path


CONSUMER = Path("data/research/sci-002-full-backlog/island-view-street-identity-consumer.json")
SOURCE_ROOT = Path("research/sci-002-full-backlog/results/continuation/roads")
EXPECTED_SOURCE = "9cf8348035369f4a9499f7f269b07186f9601614"


def _path_for(root: Path, metadata: dict) -> Path:
    source = root / metadata["source_path"]
    if source.is_file():
        return source
    candidate = root / metadata["candidate_path"]
    if candidate.is_file():
        return candidate
    raise ValueError(f"missing derivative artifact: {metadata['source_path']}")


def validate(root: Path) -> dict:
    consumer_path = root / CONSUMER
    if not consumer_path.is_file():
        raise ValueError("missing Island View Street consumer")
    consumer = json.loads(consumer_path.read_text(encoding="utf-8"))
    if consumer.get("source_commit") != EXPECTED_SOURCE:
        raise ValueError("source commit is not the immutable SCI-002 continuation")
    if consumer.get("production_eligible") is not False or consumer.get("operational_use") != "disabled":
        raise ValueError("consumer is not explicitly research-only and operationally disabled")
    road = consumer.get("road") or {}
    if (road.get("name"), road.get("e911_objectid"), road.get("crs")) != ("Island View Street", 103539, "EPSG:26919"):
        raise ValueError("wrong road identity or CRS")
    if road.get("profile_sample_count") != 115 or road.get("valid_profile_sample_count") != 115:
        raise ValueError("profile count is not 115 valid rows")

    files = consumer.get("producer_artifacts") or {}
    if len(files) != 5:
        raise ValueError("authorized derivative file set is incomplete")
    resolved = {}
    for name, metadata in files.items():
        path = _path_for(root, metadata)
        raw = path.read_bytes()
        if len(raw) != metadata["bytes"] or hashlib.sha256(raw).hexdigest() != metadata["sha256"]:
            raise ValueError(f"byte/hash mismatch: {name}")
        resolved[name] = path

    identity_path = resolved["island-view-street-derivative-identity.json"]
    identity = json.loads(identity_path.read_text(encoding="utf-8"))
    if identity["road"]["name"] != "Island View Street" or identity["road"]["objectid"] != 103539:
        raise ValueError("identity artifact names the wrong road")
    if identity["road"]["crs"] != "EPSG:26919" or identity["profile_summary"]["valid_sample_count"] != 115:
        raise ValueError("identity artifact CRS or sample count is invalid")

    with resolved["island-view-street-longitudinal-profile.csv"].open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 115:
        raise ValueError(f"expected 115 profile rows, found {len(rows)}")
    chainage = [float(row["chainage_from_northwest_m"]) for row in rows]
    if chainage[0] != 0 or not all(b > a for a, b in zip(chainage, chainage[1:])):
        raise ValueError("profile chainage is not strictly monotonic from northwest")
    if not math.isclose(chainage[-1], 113.472934929, abs_tol=0.000001):
        raise ValueError("profile endpoint chainage is incorrect")
    roles = {row["sample_role"] for row in rows}
    if "native_raster_minimum" not in roles or "published_low_point_derivative" not in roles:
        raise ValueError("verified profile roles are missing")

    measurements = consumer["verified_measurements"]
    if not math.isclose(measurements["native_raster_minimum_m_navd88"], 3.539999962, abs_tol=0.000001):
        raise ValueError("native minimum changed")
    if not math.isclose(measurements["published_derivative_m_navd88"], 3.710000038, abs_tol=0.000001):
        raise ValueError("published derivative changed")
    distances = consumer["recomputed_distances_m"]
    if not math.isclose(distances["cell_center_to_published_point"], 107.170041674, abs_tol=0.001):
        raise ValueError("cell-center distance is not recomputed from unrounded coordinates")
    if not math.isclose(distances["centerline_sample_to_published_point"], 107.228342337, abs_tol=0.001):
        raise ValueError("centerline-sample distance is not recomputed from unrounded coordinates")
    return {"status": "passed", "profile_rows": len(rows), "files": len(files), "road": road["name"]}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path, nargs="?", default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    print(json.dumps(validate(args.root), sort_keys=True))
