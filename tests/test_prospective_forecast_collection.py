import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path

from scripts import prospective_forecast_collection as collection


UTC = dt.timezone.utc


class Response:
    def __init__(self, body, headers=None):
        self.body = body
        self.headers = headers or {}

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return None

    def read(self, size=-1):
        if not self.body:
            return b""
        chunk, self.body = self.body[:size], self.body[size:]
        return chunk


def grid_body():
    return json.dumps({
        "properties": {
            "updateTime": "2026-12-12T12:00:00+00:00",
            "waveHeight": {"uom": "wmoUnit:m", "values": [
                {"validTime": "2026-12-12T13:00:00+00:00/PT1H", "value": 0.4},
                {"validTime": "2026-12-12T14:00:00+00:00/PT1H", "value": 0.5},
            ]},
        }
    }).encode()


def rr9_body():
    return json.dumps({
        "id": "https://api.weather.gov/products/rr9-test",
        "properties": {
            "issuanceTime": "2026-12-12T12:12:00+00:00",
            "productText": "\n.E CAMP_ELLIS_SPLASHOVER 1212 Z DH12/DC2612121211/HMIFEZ/DIH1/\n.E1  2.6/ 3.2/ 4.6/\n.E2  1.1/ 2.0/\n",
        },
    }).encode()


def coops_body():
    return json.dumps({
        "metadata": {"id": "8418150", "name": "Portland"},
        "data": [
            {"t": "2026-12-12 13:00", "v": "2.50", "q": "p", "f": "0,0,0,0"},
            {"t": "2026-12-12 13:06", "v": "2.52", "q": "p", "f": "0,0,0,0"},
        ],
    }).encode()


class ProspectiveCollectionTests(unittest.TestCase):
    def test_rr9_preserves_issue_native_interval_and_hash(self):
        raw = rr9_body()
        run = collection.parse_rr9(json.loads(raw), raw, collection.NWS_RR9_URL, dt.datetime(2026, 12, 12, 12, 15, tzinfo=UTC))
        self.assertEqual(run["issued_at"], "2026-12-12T12:12:00Z")
        self.assertEqual(run["points"][0]["valid_at"], "2026-12-12T12:00:00Z")
        self.assertEqual(run["unit"], "ft")
        self.assertEqual(run["vertical_datum"], "MLLW")
        self.assertEqual(len(run["raw_sha256"]), 64)

    def test_noaa_parser_preserves_provisional_quality_and_native_datum(self):
        raw = coops_body()
        rows = collection.parse_noaa_coops(json.loads(raw), raw, "https://example.gov/coops", dt.datetime(2026, 12, 12, 13, 10, tzinfo=UTC))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["quality_status"], "provisional")
        self.assertEqual(rows[0]["vertical_datum"], "MLLW")
        self.assertEqual(rows[0]["station_id"], "8418150")

    def test_fetch_is_https_bounded_and_retries_once(self):
        calls = []

        def opener(*_args, **_kwargs):
            calls.append(True)
            if len(calls) == 1:
                raise OSError("temporary")
            return Response(b"ok")

        raw, _retrieved, attempts = collection.fetch_bounded("https://example.gov/source", opener=opener)
        self.assertEqual(raw, b"ok")
        self.assertEqual(attempts, 2)
        self.assertEqual(len(calls), 2)
        with self.assertRaisesRegex(collection.CollectionError, "byte cap"):
            collection.fetch_bounded("https://example.gov/source", max_bytes=2, opener=lambda *_a, **_k: Response(b"toolong"))

    def test_run_writes_atomic_bounded_evidence_and_rejects_incompatible_pair(self):
        bodies = {
            collection.NWS_GRID_URL: grid_body(),
            collection.NWS_RR9_URL: rr9_body(),
            collection.NOAA_COOPS_URL: coops_body(),
        }

        def opener(request, **_kwargs):
            url = request.full_url
            if url.startswith(collection.NOAA_COOPS_URL):
                return Response(bodies[collection.NOAA_COOPS_URL])
            return Response(bodies[url])

        with tempfile.TemporaryDirectory() as directory:
            result = collection.run_collection(Path(directory), opener=opener, now=dt.datetime(2026, 12, 12, 13, 30, tzinfo=UTC))
            self.assertTrue(result["manifest"]["actual_capture"])
            self.assertEqual(result["manifest"]["status"], "completed")
            self.assertEqual(result["manifest"]["scientific_gate"]["eligible_pair_count"], 0)
            self.assertEqual(result["verification"]["status"], "verified")
            self.assertTrue((Path(directory) / "checksums.json").is_file())
            evidence = json.loads((Path(directory) / "evidence.json").read_text())
            self.assertEqual(len(evidence["forecasts"]), 2)
            self.assertGreaterEqual(len(evidence["observations"]), 1)
            self.assertTrue(any(pair["reason"] == "geographic_id_mismatch" for pair in evidence["pair_inventory"]["pairs"]))

    def test_three_source_failures_stop_without_fabricating_data(self):
        def opener(*_args, **_kwargs):
            raise OSError("blocked")

        with tempfile.TemporaryDirectory() as directory:
            result = collection.run_collection(Path(directory), opener=opener, now=dt.datetime(2026, 12, 12, 13, 30, tzinfo=UTC))
            self.assertEqual(result["manifest"]["status"], "stopped")
            self.assertEqual(result["manifest"]["stop_reason"], "consecutive_source_failures")
            self.assertFalse(result["manifest"]["actual_capture"])
            self.assertEqual(result["manifest"]["forecast_run_count"], 0)
            self.assertEqual(result["verification"]["status"], "verified")

if __name__ == "__main__":
    unittest.main()
