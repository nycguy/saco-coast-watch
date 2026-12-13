import json
import csv
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.validate_island_view_street_identity import validate


ROOT = Path(__file__).resolve().parents[1]


class Campaign8IslandViewStreetIdentityTests(unittest.TestCase):
    def test_immutable_compact_consumer_and_assets_are_exact(self):
        result = validate(ROOT)
        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["profile_rows"], 115)
        self.assertEqual(result["files"], 5)

    def test_identity_roles_distances_and_research_gates_are_preserved(self):
        consumer = json.loads((ROOT / "data/research/sci-002-full-backlog/island-view-street-identity-consumer.json").read_text())
        self.assertEqual(consumer["source_commit"], "9cf8348035369f4a9499f7f269b07186f9601614")
        self.assertEqual(consumer["road"]["e911_objectid"], 103539)
        self.assertEqual(consumer["road"]["crs"], "EPSG:26919")
        self.assertFalse(consumer["production_eligible"])
        self.assertEqual(consumer["operational_use"], "disabled")
        self.assertAlmostEqual(consumer["verified_measurements"]["native_raster_minimum_m_navd88"], 3.539999962, places=6)
        self.assertAlmostEqual(consumer["verified_measurements"]["published_derivative_m_navd88"], 3.710000038, places=6)
        self.assertAlmostEqual(consumer["recomputed_distances_m"]["cell_center_to_published_point"], 107.170041674, places=3)
        self.assertAlmostEqual(consumer["recomputed_distances_m"]["centerline_sample_to_published_point"], 107.228342337, places=3)

    def test_prior_avenue_and_eagle_values_remain_unchanged(self):
        qc = json.loads((ROOT / "data/research/gis-005/road-elevation-qc.json").read_text())
        targets = {item["road_name"]: item for item in qc["targets"]}
        self.assertEqual(targets["Eagle Avenue"]["elevation_m_navd88"], 2.680000066757202)
        self.assertEqual(targets["Island View Avenue"]["elevation_m_navd88"], 2.9000000953674316)

    def assert_fixture_rejects(self, mutate):
        with tempfile.TemporaryDirectory(prefix="eng009-island-invalid-") as directory:
            root = Path(directory)
            consumer_path = root / "data/research/sci-002-full-backlog/island-view-street-identity-consumer.json"
            consumer_path.parent.mkdir(parents=True)
            consumer_path.write_text((ROOT / "data/research/sci-002-full-backlog/island-view-street-identity-consumer.json").read_text())
            source_root = root / "research/sci-002-full-backlog/results/continuation/roads"
            source_root.mkdir(parents=True)
            source_files = ROOT / "research/sci-002-full-backlog/results/continuation/roads"
            for source in source_files.iterdir():
                shutil.copy2(source, source_root / source.name)
            mutate(root, consumer_path, source_root)
            with self.assertRaises(ValueError):
                validate(root)

    def test_registered_invalid_inputs_fail_closed(self):
        def missing_consumer(root, consumer_path, source_root):
            consumer_path.unlink()

        def missing_profile(root, consumer_path, source_root):
            (source_root / "island-view-street-longitudinal-profile.csv").unlink()

        def missing_image(root, consumer_path, source_root):
            (source_root / "island-view-street-longitudinal-profile.png").unlink()

        def corrupt_bytes(root, consumer_path, source_root):
            path = source_root / "island-view-street-verified-locations-map.png"
            path.write_bytes(path.read_bytes() + b"corrupt")

        def malformed_metadata(root, consumer_path, source_root):
            document = json.loads(consumer_path.read_text())
            document["producer_artifacts"]["island-view-street-derivative-identity.json"]["sha256"] = "not-a-sha256"
            consumer_path.write_text(json.dumps(document))

        def wrong_road(root, consumer_path, source_root):
            document = json.loads(consumer_path.read_text())
            document["road"]["name"] = "Island View Avenue"
            consumer_path.write_text(json.dumps(document))

        def wrong_datum(root, consumer_path, source_root):
            document = json.loads(consumer_path.read_text())
            document["road"]["vertical_reference"] = "MLLW"
            consumer_path.write_text(json.dumps(document))

        def swapped_coordinates(root, consumer_path, source_root):
            path = source_root / "island-view-street-longitudinal-profile.csv"
            rows = list(csv.DictReader(path.read_text().splitlines()))
            rows[4]["sample_x_epsg26919"], rows[4]["sample_y_epsg26919"] = rows[4]["sample_y_epsg26919"], rows[4]["sample_x_epsg26919"]
            with path.open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)

        def wrong_direction(root, consumer_path, source_root):
            document = json.loads(consumer_path.read_text())
            document["road"]["chainage_direction"] = "southeast_to_northwest"
            consumer_path.write_text(json.dumps(document))

        def unexpected_chainage(root, consumer_path, source_root):
            path = source_root / "island-view-street-longitudinal-profile.csv"
            rows = list(csv.DictReader(path.read_text().splitlines()))
            rows[10]["chainage_from_northwest_m"] = rows[9]["chainage_from_northwest_m"]
            with path.open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)

        def unexpected_rows(root, consumer_path, source_root):
            path = source_root / "island-view-street-longitudinal-profile.csv"
            lines = path.read_text().splitlines()
            path.write_text("\n".join(lines[:-1]) + "\n")

        def production_eligible(root, consumer_path, source_root):
            document = json.loads(consumer_path.read_text())
            document["production_eligible"] = True
            consumer_path.write_text(json.dumps(document))

        def wrong_numeric_measurement(root, consumer_path, source_root):
            document = json.loads(consumer_path.read_text())
            document["verified_measurements"]["native_raster_minimum_m_navd88"] = 99.0
            consumer_path.write_text(json.dumps(document))

        def wrong_profile_reading(root, consumer_path, source_root):
            path = source_root / "island-view-street-longitudinal-profile.csv"
            rows = list(csv.DictReader(path.read_text().splitlines()))
            rows[3]["elevation_m_navd88"] = "99.000000000"
            with path.open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)

        cases = {
            "missing consumer": missing_consumer,
            "missing profile": missing_profile,
            "missing image": missing_image,
            "corrupt bytes": corrupt_bytes,
            "malformed metadata": malformed_metadata,
            "wrong road": wrong_road,
            "wrong datum": wrong_datum,
            "swapped coordinates": swapped_coordinates,
            "wrong direction": wrong_direction,
            "unexpected chainage": unexpected_chainage,
            "unexpected row count": unexpected_rows,
            "asserted production eligibility": production_eligible,
            "wrong numeric measurement": wrong_numeric_measurement,
            "wrong profile reading": wrong_profile_reading,
        }
        for name, mutate in cases.items():
            with self.subTest(name=name):
                self.assert_fixture_rejects(mutate)


if __name__ == "__main__":
    unittest.main()
