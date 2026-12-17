#!/usr/bin/env python3
"""Campaign VIII Ledger integrity and verified-empty state smoke."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import Browser, Page, sync_playwright

from browser_runtime import launch_configured_browser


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


def empty_fixture(manifest: dict, catalog: dict, statistics: dict) -> tuple[dict, dict[str, bytes]]:
    empty_manifest = copy.deepcopy(manifest)
    empty_catalog = copy.deepcopy(catalog)
    empty_statistics = copy.deepcopy(statistics)
    empty_catalog["episodes"] = []
    empty_catalog["coverage"]["threshold_episode_count"] = 0
    empty_catalog["coverage"]["descriptive_cluster_count"] = 0
    empty_statistics["coverage"]["threshold_episode_count"] = 0
    empty_statistics["coverage"]["descriptive_cluster_count"] = 0
    bodies = {"catalog": encoded_json(empty_catalog), "statistics": encoded_json(empty_statistics)}
    for key, body in bodies.items():
        path = LEDGER_PATHS[key]
        empty_manifest["datasets"][path]["bytes"] = len(body)
        empty_manifest["datasets"][path]["sha256"] = hashlib.sha256(body).hexdigest()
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


def run_scenario(browser: Browser, base_url: str, manifest: dict, bodies: dict[str, bytes] | None, expectation: str, *, catalog_status: int | None = None, mutate_manifest=None, mutate_bodies=None) -> None:
    context = browser.new_context(viewport={"width": 390, "height": 900}, device_scale_factor=1)
    page = context.new_page()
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
        for key, body in v1_bodies.items():
            v1_manifest["datasets"][LEDGER_PATHS[key]]["bytes"] = len(body)
            v1_manifest["datasets"][LEDGER_PATHS[key]]["sha256"] = hashlib.sha256(body).hexdigest()
        run_scenario(browser, args.base_url, v1_manifest, v1_bodies, "unavailable")
        metrics["scenarios"].append("hashed-v1-unavailable")

        run_scenario(browser, args.base_url, manifest, empty_bodies, "unavailable")
        metrics["scenarios"].append("digest-mismatch")

        run_scenario(browser, args.base_url, empty_manifest, empty_bodies, "unavailable", mutate_manifest=lambda value: value["datasets"][LEDGER_PATHS["catalog"]].pop("sha256"))
        metrics["scenarios"].append("missing-hash")

        run_scenario(browser, args.base_url, empty_manifest, empty_bodies, "unavailable", catalog_status=503)
        metrics["scenarios"].append("http-503")

        malformed_manifest = copy.deepcopy(empty_manifest)
        malformed_bodies = copy.deepcopy(empty_bodies)
        malformed_catalog = json.loads(malformed_bodies["catalog"])
        malformed_catalog["episodes"] = {"not": "an array"}
        malformed_bodies["catalog"] = encoded_json(malformed_catalog)
        malformed_manifest["datasets"][LEDGER_PATHS["catalog"]]["bytes"] = len(malformed_bodies["catalog"])
        malformed_manifest["datasets"][LEDGER_PATHS["catalog"]]["sha256"] = hashlib.sha256(malformed_bodies["catalog"]).hexdigest()
        run_scenario(browser, args.base_url, malformed_manifest, malformed_bodies, "unavailable")
        metrics["scenarios"].append("malformed-input")

        run_scenario(browser, args.base_url, empty_manifest, None, "unavailable")
        metrics["scenarios"].append("missing-manifest")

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

