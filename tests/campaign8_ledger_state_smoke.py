#!/usr/bin/env python3
"""Campaign VIII Ledger integrity and verified-empty state smoke."""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
from urllib.parse import urljoin

from playwright.sync_api import Browser, Page, sync_playwright

from browser_runtime import launch_configured_browser


SCRIPT_ROOT = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPT_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPT_ROOT))
from build_full_historical_intelligence import build as build_full_historical
from build_platform_artifact import build as build_platform


LEDGER_PATHS = {
    "catalog": "data/historical-catalog.json",
    "statistics": "data/historical-statistics.json",
}


def body_and_manifest(candidate_dir: Path) -> tuple[dict, dict, dict]:
    manifest = json.loads((candidate_dir / "data/publication-manifest.json").read_text(encoding="utf-8"))
    catalog = json.loads((candidate_dir / LEDGER_PATHS["catalog"]).read_text(encoding="utf-8"))
    statistics = json.loads((candidate_dir / LEDGER_PATHS["statistics"]).read_text(encoding="utf-8"))
    return manifest, catalog, statistics


def encoded_json(value: dict) -> bytes:
    return (json.dumps(value, indent=2) + "\n").encode("utf-8")


def pin_bodies(manifest: dict, bodies: dict[str, bytes]) -> None:
    for key, body in bodies.items():
        path = LEDGER_PATHS[key]
        manifest["datasets"][path]["bytes"] = len(body)
        manifest["datasets"][path]["sha256"] = hashlib.sha256(body).hexdigest()


def producer_empty_fixture(manifest: dict) -> tuple[dict, dict[str, bytes]]:
    """Return the unchanged bytes emitted by the full historical producer."""
    empty_manifest = copy.deepcopy(manifest)
    with tempfile.TemporaryDirectory(prefix="eng009-ledger-producer-") as directory:
        root = Path(directory)
        noaa_root = root / "noaa"
        noaa_archive = noaa_root / "raw-archive/2026/01"
        noaa_archive.mkdir(parents=True)
        timestamps = [dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc) + dt.timedelta(minutes=6 * index) for index in range(4)]
        noaa_payload = {"data": [{"t": stamp.strftime("%Y-%m-%d %H:%M"), "v": f"{11.0 + index / 10:.1f}", "q": "v", "f": "0,0,0,0"} for index, stamp in enumerate(timestamps)]}
        prediction_payload = {"predictions": [{"t": stamp.strftime("%Y-%m-%d %H:%M"), "v": "4.0"} for stamp in timestamps]}
        (noaa_archive / "water_level.json").write_text(json.dumps(noaa_payload), encoding="utf-8")
        (noaa_archive / "predictions.json").write_text(json.dumps(prediction_payload), encoding="utf-8")

        camp_root = root / "camp"
        camp_archive = camp_root / "raw-archive"
        camp_archive.mkdir(parents=True)
        camp_payload = {"features": [{"properties": {"time": "2026-01-01T00:00:00Z", "value": 2.0, "approval_status": "Approved", "qualifier": None, "parameter_code": "62610", "statistic_id": "00003", "unit_of_measure": "ft", "monitoring_location_id": "USGS-432742070225401", "time_series_id": "62610"}}]}
        (camp_archive / "2026.json").write_text(json.dumps(camp_payload), encoding="utf-8")
        ndbc_root = root / "ndbc"
        (ndbc_root / "raw-archive").mkdir(parents=True)
        output = root / "output"
        result = build_full_historical(argparse.Namespace(noaa_root=noaa_root, camp_root=camp_root, ndbc_root=ndbc_root, output=output, generated_at="2026-12-12T00:00:00Z", noaa_sha256="692bac8b369e1a0853112103bee0d0cbb522e14643f43b8d0c1480e6f26ff69b", camp_sha256="ee1c70f8f5a2995597a04da3e84785055de6851e84f87662a3c057d8bf3452d7", ndbc_sha256="49294e65fe3cf1628bfcc3bb85eea9e008ee2f47daa503a3f2b498ee33ba20e8"))
        assert result["episodes"] == 0 and result["clusters"] == 0 and result["portland_qualified"] == 4
        bodies = {key: (output / Path(LEDGER_PATHS[key]).name).read_bytes() for key in LEDGER_PATHS}
    assert json.loads(bodies["catalog"])["episodes"] == []
    assert json.loads(bodies["catalog"])["clusters"] == []
    pin_bodies(empty_manifest, bodies)
    empty_manifest["publication_id"] = "eng009-ledger-empty-offline"
    return empty_manifest, bodies


def missing_source_v1_fixture(manifest: dict) -> tuple[dict, dict[str, bytes]]:
    """Return the unchanged v1 fallback bytes from the platform builder."""
    fallback_manifest = copy.deepcopy(manifest)
    with tempfile.TemporaryDirectory(prefix="eng009-ledger-fallback-") as directory:
        root = Path(directory)
        shutil.copytree(Path(__file__).resolve().parents[1] / "platform", root / "platform")
        shutil.copy2(Path(__file__).resolve().parents[1] / "time-format.mjs", root / "time-format.mjs")
        for name in ("apple-touch-icon.png", "sacocast-app-icon-192.png", "sacocast-app-icon-512.png", "sacocast-maskable-192.png", "sacocast-maskable-512.png"):
            shutil.copy2(Path(__file__).resolve().parents[1] / name, root / name)
        shutil.copytree(Path(__file__).resolve().parents[1] / "data/regions", root / "data/regions")
        output = root / "output"
        original_root = __import__("build_platform_artifact").ROOT
        __import__("build_platform_artifact").ROOT = root
        try:
            build_platform(output, offline=True, now=dt.datetime(2026, 12, 12, tzinfo=dt.timezone.utc))
        finally:
            __import__("build_platform_artifact").ROOT = original_root
        bodies = {key: (output / LEDGER_PATHS[key]).read_bytes() for key in LEDGER_PATHS}
    assert json.loads(bodies["catalog"])["schema_version"] == 1
    assert json.loads(bodies["statistics"])["schema_version"] == 1
    pin_bodies(fallback_manifest, bodies)
    fallback_manifest["publication_id"] = "eng009-ledger-v1-missing-source-fallback"
    return fallback_manifest, bodies


def route_fixture(page: Page, manifest: dict, bodies: dict[str, bytes] | None = None, *, catalog_status: int | None = None) -> None:
    manifest_body = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    page.route("**/data/publication-manifest.json", lambda route: route.fulfill(status=200, content_type="application/json", body=manifest_body))
    if bodies is not None:
        for key, path in LEDGER_PATHS.items():
            body = bodies[key]
            status = catalog_status if key == "catalog" and catalog_status is not None else 200
            page.route(f"**/{path}", lambda route, request, body=body, status=status: route.fulfill(status=status, content_type="application/json", body=body))


def open_ledger(page: Page, base_url: str) -> None:
    page.goto(urljoin(base_url, "?view=ledger"), wait_until="networkidle", timeout=60_000)
    page.locator("#viewRoot .view-intro h1").wait_for(state="visible", timeout=60_000)
    assert page.locator("#viewRoot .view-intro h1").inner_text() == "Evidence Ledger"
    assert page.locator("#publicationStatus").count() == 1
    assert page.locator("#locationName").count() == 1


def assert_unavailable(page: Page) -> None:
    assert page.locator(".event-panel .event-row").count() == 0
    assert page.locator(".ledger-detail .data-table").count() == 0
    assert page.locator(".ledger-detail .empty-state").inner_text() == "Historical catalog unavailable."
    assert page.locator(".ledger-summary").first.inner_text().count("No historical events in this catalog") == 0
    assert page.locator('[data-view="ledger"]').get_attribute("aria-current") == "page"


def assert_verified_empty(page: Page) -> None:
    assert page.locator(".event-panel .event-row").count() == 0
    assert page.locator(".event-panel .empty-state").inner_text() == "No historical events in this catalog."
    assert page.locator(".ledger-detail .empty-state").inner_text() == "No historical events in this catalog."
    assert page.locator(".ledger-summary").first.locator("div").filter(has_text="Retained event windows").locator("strong").inner_text() == "0"
    assert page.locator(".ledger-detail .data-table").count() == 0
    assert page.locator("[data-view].is-active").get_attribute("data-view") == "ledger"
    assert page.locator('[data-view="ledger"]').get_attribute("aria-current") == "page"


def exercise_navigation_and_populated(page: Page, base_url: str) -> None:
    open_ledger(page, base_url)
    assert page.locator(".event-panel .event-row").count() > 0
    assert page.locator(".ledger-detail .data-table").count() == 1
    first_event = page.locator(".event-panel .event-row").first.get_attribute("data-event")
    page.locator(".event-panel .event-row").first.click()
    assert page.locator(".event-panel .event-row.is-selected").get_attribute("data-event") == first_event
    assert page.locator(".ledger-detail .data-table").count() == 1
    page.locator('[data-view="science"]').click()
    assert page.locator("#viewRoot .view-intro h1").inner_text() == "Science"
    assert page.locator('[data-view="science"]').get_attribute("aria-current") == "page"
    page.locator('[data-view="ledger"]').click()
    assert page.locator("#viewRoot .view-intro h1").inner_text() == "Evidence Ledger"
    assert page.locator(".event-panel .event-row").count() > 0


def run_scenario(browser: Browser, base_url: str, manifest: dict, bodies: dict[str, bytes] | None, expectation: str, *, catalog_status: int | None = None, mutate_manifest=None, mutate_bodies=None, init_script: str | None = None) -> None:
    context = browser.new_context(viewport={"width": 390, "height": 900}, device_scale_factor=1)
    page = context.new_page()
    if init_script:
        page.add_init_script(init_script)
    scenario_manifest = copy.deepcopy(manifest)
    scenario_bodies = copy.deepcopy(bodies) if bodies is not None else None
    if mutate_manifest:
        mutate_manifest(scenario_manifest)
    if mutate_bodies:
        mutate_bodies(scenario_bodies)
    if scenario_bodies is not None:
        route_fixture(page, scenario_manifest, scenario_bodies, catalog_status=catalog_status)
    else:
        page.route("**/data/publication-manifest.json", lambda route: route.fulfill(status=404, body="missing manifest"))
    if init_script:
        # The existing Island View Street verifier also uses Web Crypto during
        # boot. Keep that unrelated path out of this isolated Ledger probe.
        page.route("**/data/research/sci-002-full-backlog/island-view-street-identity-consumer.json", lambda route: route.fulfill(status=503, body="isolated unrelated asset"))
    open_ledger(page, base_url)
    if expectation == "empty":
        assert_verified_empty(page)
    elif expectation == "unavailable":
        assert_unavailable(page)
    else:
        raise AssertionError(f"unknown expectation: {expectation}")
    context.close()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--candidate-dir", type=Path, required=True)
    parser.add_argument("--metrics-output", type=Path)
    args = parser.parse_args()
    manifest, _, _ = body_and_manifest(args.candidate_dir)
    empty_manifest, empty_bodies = producer_empty_fixture(manifest)
    v1_manifest, v1_bodies = missing_source_v1_fixture(manifest)
    metrics = {"scenarios": [], "browser": {}}
    metrics["producer_fixture"] = {
        "builder": "scripts/build_full_historical_intelligence.py::build",
        "catalog_bytes": len(empty_bodies["catalog"]),
        "catalog_sha256": hashlib.sha256(empty_bodies["catalog"]).hexdigest(),
        "statistics_bytes": len(empty_bodies["statistics"]),
        "statistics_sha256": hashlib.sha256(empty_bodies["statistics"]).hexdigest(),
    }
    metrics["v1_fallback_fixture"] = {
        "builder": "scripts/build_platform_artifact.py::build",
        "catalog_bytes": len(v1_bodies["catalog"]),
        "catalog_sha256": hashlib.sha256(v1_bodies["catalog"]).hexdigest(),
        "statistics_bytes": len(v1_bodies["statistics"]),
        "statistics_sha256": hashlib.sha256(v1_bodies["statistics"]).hexdigest(),
    }

    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "campaign-8-ledger-state")
        metrics["browser"] = {"version": browser.version, "playwright": "1.60.0", "chromium_revision": "1223"}

        populated_context = browser.new_context(viewport={"width": 390, "height": 900}, device_scale_factor=1)
        populated = populated_context.new_page()
        exercise_navigation_and_populated(populated, args.base_url)
        metrics["scenarios"].append("normal-populated-navigation-a11y-readiness")

        # A verified producer-shaped empty v2 response must be the only path to
        # the explicit zero state. The response bodies and both manifest rows
        # are created together, while the application still performs its normal
        # existing manifest/catalog/statistics fetches.
        run_scenario(browser, args.base_url, empty_manifest, empty_bodies, "empty")
        metrics["scenarios"].append("verified-producer-shaped-empty-v2")

        run_scenario(browser, args.base_url, v1_manifest, v1_bodies, "unavailable")
        metrics["scenarios"].append("hashed-v1-unavailable")

        run_scenario(browser, args.base_url, manifest, empty_bodies, "unavailable")
        metrics["scenarios"].append("digest-mismatch")

        run_scenario(browser, args.base_url, empty_manifest, empty_bodies, "unavailable", mutate_manifest=lambda value: value["datasets"][LEDGER_PATHS["catalog"]].pop("sha256"))
        metrics["scenarios"].append("missing-hash")

        run_scenario(browser, args.base_url, empty_manifest, empty_bodies, "unavailable", catalog_status=503)
        metrics["scenarios"].append("http-503")

        same_length_manifest = copy.deepcopy(empty_manifest)
        same_length_bodies = copy.deepcopy(empty_bodies)
        altered = bytearray(same_length_bodies["catalog"])
        marker = altered.find(b"\n  \"schema_version\"")
        assert marker >= 0
        altered[marker + 1] = ord("\t")
        same_length_bodies["catalog"] = bytes(altered)
        assert json.loads(same_length_bodies["catalog"]) == json.loads(empty_bodies["catalog"])
        run_scenario(browser, args.base_url, same_length_manifest, same_length_bodies, "unavailable")
        metrics["scenarios"].append("same-length-wrong-digest")

        run_scenario(browser, args.base_url, empty_manifest, empty_bodies, "unavailable", mutate_manifest=lambda value: value["datasets"].pop(LEDGER_PATHS["statistics"]))
        metrics["scenarios"].append("missing-exact-manifest-row")

        contradictory_manifest = copy.deepcopy(empty_manifest)
        contradictory_bodies = copy.deepcopy(empty_bodies)
        contradictory_catalog = json.loads(contradictory_bodies["catalog"])
        contradictory_catalog["clusters"] = [{"id": "contradictory-cluster"}]
        contradictory_bodies["catalog"] = encoded_json(contradictory_catalog)
        pin_bodies(contradictory_manifest, contradictory_bodies)
        run_scenario(browser, args.base_url, contradictory_manifest, contradictory_bodies, "unavailable")
        metrics["scenarios"].append("hash-matched-contradictory-clusters")

        missing_clusters_manifest = copy.deepcopy(empty_manifest)
        missing_clusters_bodies = copy.deepcopy(empty_bodies)
        missing_clusters_catalog = json.loads(missing_clusters_bodies["catalog"])
        missing_clusters_catalog.pop("clusters")
        missing_clusters_bodies["catalog"] = encoded_json(missing_clusters_catalog)
        pin_bodies(missing_clusters_manifest, missing_clusters_bodies)
        run_scenario(browser, args.base_url, missing_clusters_manifest, missing_clusters_bodies, "unavailable")
        metrics["scenarios"].append("hash-matched-missing-clusters")

        malformed_manifest = copy.deepcopy(empty_manifest)
        malformed_bodies = copy.deepcopy(empty_bodies)
        malformed_catalog = json.loads(malformed_bodies["catalog"])
        malformed_catalog["episodes"] = {"not": "an array"}
        malformed_bodies["catalog"] = encoded_json(malformed_catalog)
        pin_bodies(malformed_manifest, malformed_bodies)
        run_scenario(browser, args.base_url, malformed_manifest, malformed_bodies, "unavailable")
        metrics["scenarios"].append("malformed-input")

        run_scenario(browser, args.base_url, empty_manifest, None, "unavailable")
        metrics["scenarios"].append("missing-manifest")

        run_scenario(
            browser,
            args.base_url,
            empty_manifest,
            empty_bodies,
            "unavailable",
            init_script="Object.defineProperty(globalThis.crypto, 'subtle', { value: undefined, configurable: true });",
        )
        metrics["scenarios"].append("no-web-crypto-ledger-isolated")

        cached_empty_context = browser.new_context(viewport={"width": 390, "height": 900}, device_scale_factor=1)
        cached_empty = cached_empty_context.new_page()
        route_fixture(cached_empty, empty_manifest, empty_bodies)
        open_ledger(cached_empty, args.base_url)
        assert_verified_empty(cached_empty)
        cached_empty_outage = cached_empty_context.new_page()
        route_fixture(cached_empty_outage, empty_manifest, empty_bodies, catalog_status=503)
        open_ledger(cached_empty_outage, args.base_url)
        assert_unavailable(cached_empty_outage)
        cached_empty_context.close()
        metrics["scenarios"].append("cached-empty-followed-by-503-no-zero-receipt")

        # The ordinary LKG path may restore the last populated product, but it
        # must not restore a Ledger verification receipt or manufacture zero.
        lkg_page = populated_context.new_page()
        lkg_page.route("**/data/historical-catalog.json", lambda route: route.fulfill(status=503, body="unavailable"))
        open_ledger(lkg_page, args.base_url)
        assert "last-known-good" in lkg_page.locator("#publicationStatus").inner_text().lower()
        assert lkg_page.locator(".event-panel .event-row").count() > 0
        assert lkg_page.locator(".event-panel .empty-state").count() == 0
        assert lkg_page.locator(".ledger-detail .data-table").count() == 1
        metrics["scenarios"].append("last-known-good-populated-no-receipt-reuse")

        populated_context.close()
        browser.close()

    if args.metrics_output:
        args.metrics_output.parent.mkdir(parents=True, exist_ok=True)
        args.metrics_output.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print("PASS: Ledger original-byte manifest binding, producer-emitted empty/fallback fixtures, parsed-reference receipt, populated/LKG behavior, negative controls, navigation, A11Y and readiness")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

