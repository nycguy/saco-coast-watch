#!/usr/bin/env python3
"""Campaign VIII Ledger integrity and verified-empty state smoke."""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urljoin

from playwright.sync_api import Browser, Page, sync_playwright

from browser_runtime import launch_configured_browser


SCRIPT_ROOT = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPT_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPT_ROOT))
from build_full_historical_intelligence import build_episode_catalog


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


def empty_fixture(manifest: dict, catalog: dict, statistics: dict) -> tuple[dict, dict[str, bytes]]:
    """Assemble v2 JSON around the unchanged producer's below-threshold output."""
    empty_manifest = copy.deepcopy(manifest)
    empty_catalog = copy.deepcopy(catalog)
    empty_statistics = copy.deepcopy(statistics)

    start = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
    qualified = {start + dt.timedelta(minutes=6 * index): {"value": 11.0 + index / 10} for index in range(4)}
    episodes, clusters, cadence = build_episode_catalog(
        {"qualified": qualified, "predictions": {}},
        {"qualified": {}},
    )
    assert episodes == [] and clusters == [], "fixture inputs must remain below threshold in the producer"
    end = start + dt.timedelta(minutes=18)
    coverage = empty_catalog["coverage"]
    coverage.update({
        "raw_observation_count": len(qualified),
        "unique_observation_count": len(qualified),
        "qualified_observation_count": len(qualified),
        "prediction_count": len(qualified),
        "start_at": start.isoformat().replace("+00:00", "Z"),
        "end_at": end.isoformat().replace("+00:00", "Z"),
        "nominal_sample_interval_seconds": cadence,
        "threshold_episode_count": len(episodes),
        "descriptive_cluster_count": len(clusters),
    })
    empty_catalog["episodes"] = episodes
    empty_catalog["clusters"] = clusters
    empty_statistics["coverage"] = copy.deepcopy(coverage)
    empty_statistics["observation_period"] = {"start_at": coverage["start_at"], "end_at": coverage["end_at"]}
    empty_statistics["annual"] = {"2026": {"observation_count": len(qualified), "qualified_observation_count": len(qualified), "maximum_observed_ft_mllw": 11.3, "threshold_episode_count": 0, "cluster_count": 0}}
    empty_statistics["monthly_qualified_sample_counts"] = {"1": len(qualified)}
    empty_statistics["seasonal_qualified_sample_counts"] = {"winter": len(qualified)}
    bodies = {"catalog": encoded_json(empty_catalog), "statistics": encoded_json(empty_statistics)}
    pin_bodies(empty_manifest, bodies)
    empty_manifest["publication_id"] = "eng009-ledger-empty-offline"
    return empty_manifest, bodies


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
    manifest, catalog, statistics = body_and_manifest(args.candidate_dir)
    empty_manifest, empty_bodies = empty_fixture(manifest, catalog, statistics)
    metrics = {"scenarios": [], "browser": {}}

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

        v1_manifest = copy.deepcopy(empty_manifest)
        v1_bodies = copy.deepcopy(empty_bodies)
        v1_catalog = json.loads(v1_bodies["catalog"])
        v1_statistics = json.loads(v1_bodies["statistics"])
        v1_catalog["schema_version"] = 1
        v1_catalog["catalog_id"] = "portland-full-historical-v1"
        v1_statistics["schema_version"] = 1
        v1_statistics["statistics_id"] = "portland-full-descriptive-v1"
        v1_bodies["catalog"] = encoded_json(v1_catalog)
        v1_bodies["statistics"] = encoded_json(v1_statistics)
        pin_bodies(v1_manifest, v1_bodies)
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
        marker = altered.find(b"portland-full-historical-v2")
        assert marker >= 0
        altered[marker] = ord("P")
        same_length_bodies["catalog"] = bytes(altered)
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
        assert lkg_page.locator(".event-panel .event-row").count() > 0
        assert lkg_page.locator(".event-panel .empty-state").count() == 0
        assert lkg_page.locator(".ledger-detail .data-table").count() == 1
        metrics["scenarios"].append("last-known-good-populated-no-receipt-reuse")

        populated_context.close()
        browser.close()

    if args.metrics_output:
        args.metrics_output.parent.mkdir(parents=True, exist_ok=True)
        args.metrics_output.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print("PASS: Ledger original-byte manifest binding, verified-empty receipt, populated/LKG behavior, negative controls, navigation, A11Y and readiness")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

