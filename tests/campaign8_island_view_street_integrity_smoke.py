#!/usr/bin/env python3
"""Controlled browser proof for ENG-009 Island View Street image integrity."""

from __future__ import annotations

import argparse
import copy
import hashlib
import io
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser


ROOT = Path(__file__).resolve().parents[1]
CONSUMER = json.loads((ROOT / "data/research/sci-002-full-backlog/island-view-street-identity-consumer.json").read_text())
CONSUMER_TEXT = (ROOT / "data/research/sci-002-full-backlog/island-view-street-identity-consumer.json").read_text()
PROFILE = (ROOT / "research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv").read_bytes().decode("utf-8")
CONSUMER_PATH = "data/research/sci-002-full-backlog/island-view-street-identity-consumer.json"
PROFILE_PATH = "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv"
MANIFEST_PATH = "data/publication-manifest.json"
IMAGE_PATHS = {
    "verified-locations-map": "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-verified-locations-map.png",
    "longitudinal-profile": "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.png",
}
IMAGE_SIZES = {"verified-locations-map": (1601, 526), "longitudinal-profile": (1781, 882)}


def actual_image_bytes():
    return {name: (ROOT / path.replace("data/research/", "research/", 1)).read_bytes() for name, path in IMAGE_PATHS.items()}


def synthetic_png(size, color):
    buffer = io.BytesIO()
    Image.new("RGBA", size, color).save(buffer, format="PNG")
    return buffer.getvalue()


def seed_valid_lkg(page):
    manifest = {
        "product_id": "coastal-intelligence-platform",
        "publication_id": "fixture-valid-lkg",
        "datasets": {
            CONSUMER_PATH: {"path": CONSUMER_PATH, "bytes": len(CONSUMER_TEXT.encode()), "sha256": hashlib.sha256(CONSUMER_TEXT.encode()).hexdigest()},
            PROFILE_PATH: {"path": PROFILE_PATH, "bytes": len(PROFILE.encode()), "sha256": hashlib.sha256(PROFILE.encode()).hexdigest()},
        },
    }
    payload = {"product": "coastal-intelligence-platform", "publication_id": manifest["publication_id"], "manifest": manifest, "raw": {"islandViewStreetIdentity": CONSUMER_TEXT, "islandViewStreetProfile": PROFILE}, "data": {"islandViewStreetIdentity": CONSUMER, "islandViewStreetProfile": PROFILE}}
    page.add_init_script(f"localStorage.setItem('cip:verified-publication:v1', {json.dumps(json.dumps(payload))});")


def image_route(page, mode, counts):
    genuine = actual_image_bytes()
    wrong = {name: synthetic_png(size, (255, 0, 0, 255)) for name, size in IMAGE_SIZES.items()}

    def handle(route):
        path = route.request.url.split("/")[-1].split("?")[0]
        name = "verified-locations-map" if path == "island-view-street-verified-locations-map.png" else "longitudinal-profile"
        kind = route.request.resource_type
        counts.append({"name": name, "kind": kind, "bytes": len(genuine[name])})
        if mode == "image-wrong-fetch-good":
            body = wrong[name] if kind == "image" else genuine[name]
        elif mode == "image-good-fetch-wrong":
            body = genuine[name] if kind == "image" else wrong[name]
        elif mode == "alternating-fetch":
            body = wrong[name] if kind == "fetch" else genuine[name]
        else:
            body = genuine[name]
        route.fulfill(status=200, content_type="image/png", body=body)

    page.route("**/data/research/sci-002-full-backlog/results/continuation/roads/*.png*", handle)


def open_atlas(page, base_url):
    page.goto(base_url + "?view=atlas", wait_until="networkidle", timeout=45000)
    page.get_by_role("button", name="Test map fallback").click()


def wait_verified(page):
    panel = page.locator('.island-view-street-panel[data-island-status="verified"]')
    panel.wait_for(state="visible", timeout=15000)
    return panel


def wait_unavailable(page):
    panel = page.locator('.island-view-street-panel[data-island-status="unavailable"]')
    panel.wait_for(state="visible", timeout=15000)
    assert page.locator(".island-view-street-panel table").count() == 0
    assert page.locator("img[data-island-view-asset]").count() == 0
    return panel


def displayed_images(page):
    return page.locator("img[data-island-view-asset]").evaluate_all(
        """async imgs => Promise.all(imgs.map(async img => {
          const bytes = new Uint8Array(await fetch(img.currentSrc).then(response => response.arrayBuffer()));
          const digest = [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))].map(byte => byte.toString(16).padStart(2, '0')).join('');
          const canvas = document.createElement('canvas'); canvas.width = 1; canvas.height = 1;
          canvas.getContext('2d').drawImage(img, 0, 0, 1, 1);
          return {name: img.dataset.islandViewAsset, currentSrc: img.currentSrc, bytes: bytes.byteLength, sha256: digest, width: img.naturalWidth, height: img.naturalHeight, pixel: [...canvas.getContext('2d').getImageData(0, 0, 1, 1).data]};
        }))"""
    )


def assert_genuine_display(page):
    expected = {name: hashlib.sha256(raw).hexdigest() for name, raw in actual_image_bytes().items()}
    observed = {item["name"]: item for item in displayed_images(page)}
    assert set(observed) == set(expected)
    for name, digest in expected.items():
        assert observed[name]["sha256"] == digest
        assert observed[name]["bytes"] == len(actual_image_bytes()[name])
        assert (observed[name]["width"], observed[name]["height"]) == IMAGE_SIZES[name]
        assert observed[name]["currentSrc"].startswith("blob:")
        assert observed[name]["pixel"] != [255, 0, 0, 255]


def baseline_split_proof(browser, base_url):
    page = browser.new_page(viewport={"width": 390, "height": 1000})
    counts = []
    image_route(page, "image-wrong-fetch-good", counts)
    open_atlas(page, base_url)
    page.locator('.island-view-street-panel[data-island-status="verified"]').wait_for(state="visible", timeout=15000)
    observed = displayed_images(page)
    assert any(item["kind"] == "image" for item in counts)
    assert any(item["kind"] == "fetch" for item in counts)
    assert all(item["currentSrc"].startswith("http") for item in observed)
    assert all(item["pixel"] == [255, 0, 0, 255] for item in observed)
    print(json.dumps({"baseline": "vulnerable", "request_kinds": counts, "displayed_pixels": [item["pixel"] for item in observed]}, sort_keys=True))
    page.close()


def corrected_split_and_lifecycle(browser, base_url):
    for mode in ("image-wrong-fetch-good", "image-good-fetch-wrong", "alternating-fetch"):
        page = browser.new_page(viewport={"width": 390, "height": 1000})
        counts = []
        image_route(page, mode, counts)
        open_atlas(page, base_url)
        if mode == "image-wrong-fetch-good":
            wait_verified(page)
            assert not any(item["kind"] == "image" for item in counts)
            assert sum(item["kind"] == "fetch" for item in counts) == 2
            assert_genuine_display(page)
        else:
            wait_unavailable(page)
            assert not any(item["kind"] == "image" for item in counts)
            assert sum(item["kind"] == "fetch" for item in counts) == 2
        page.close()

    page = browser.new_page(viewport={"width": 390, "height": 1000})
    counts = []
    image_route(page, "genuine", counts)
    open_atlas(page, base_url)
    wait_verified(page)
    assert_genuine_display(page)
    first_urls = {item["name"]: item["currentSrc"] for item in displayed_images(page)}
    page.locator('[data-view="signal"]').first.click()
    page.locator('[data-view="atlas"]').first.click()
    wait_verified(page)
    second_urls = {item["name"]: item["currentSrc"] for item in displayed_images(page)}
    assert first_urls == second_urls
    assert sum(item["kind"] == "fetch" for item in counts) == 2
    page.close()

    page = browser.new_page(viewport={"width": 390, "height": 1000})
    seed_valid_lkg(page)
    counts = []
    image_route(page, "genuine", counts)
    page.route("**/data/research/sci-002-full-backlog/island-view-street-identity-consumer.json*", lambda route: route.fulfill(status=503, body="unavailable"))
    page.route("**/data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv*", lambda route: route.fulfill(status=503, body="unavailable"))
    open_atlas(page, base_url)
    wait_verified(page)
    assert "last-known-good" in page.locator("#publicationStatus").inner_text()
    assert_genuine_display(page)
    assert sum(item["kind"] == "fetch" for item in counts) == 2
    page.close()
    print("PASS: authenticated same-byte split responses, cache/LKG, single-fetch and Blob lifecycle at 390 CSS px")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8765/")
    parser.add_argument("--baseline-proof", action="store_true")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "campaign-8-island-view-street-integrity")
        if args.baseline_proof:
            baseline_split_proof(browser, args.base_url)
        else:
            corrected_split_and_lifecycle(browser, args.base_url)
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
