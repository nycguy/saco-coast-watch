#!/usr/bin/env python3
"""Execute the isolated QA-001 / NOTIFY-004 Phase 2 browser matrix.

The harness only serves the already-built local candidate and legacy roots. All
non-loopback requests are intercepted and denied or replaced with synthetic
fixtures. It does not subscribe, request notification permission, send a
notification, or contact a production endpoint.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import http.server
import json
import os
import re
import socketserver
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from PIL import Image
from playwright.sync_api import Browser, BrowserContext, Page, Route, sync_playwright


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[2]
SOURCE_SHA = "cf21942f60d77042335eb0349344a00fa69c8bff"
CANDIDATE_ID = "sacocast-campaign8-cf21942f60d7"
BASELINE_SHA = "55cea319baabef6c8a2200580733fa7185901036"
PRODUCER = "qa-001-notify-004-phase2-work"
VIEWPORTS = (390, 1440)
REQUIRED_CANDIDATE_ASSETS = (
    "research.html",
    "research.css",
    "research.mjs",
    "data/review-candidate.json",
    "data/publication-manifest.json",
    "manifest.webmanifest",
    "push-sw.js",
)
TILE_HOSTS = {
    "tile.openstreetmap.org": "streets",
    "server.arcgisonline.com": "imagery",
    "basemap.nationalmap.gov": "topo",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def tree_manifest(root: Path) -> tuple[str, int]:
    entries = []
    for path in sorted(root.rglob("*")):
        if path.is_file():
            entries.append({"path": path.relative_to(root).as_posix(), "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    encoded = json.dumps(entries, sort_keys=True, separators=(",", ":")).encode()
    return sha256_bytes(encoded), len(entries)


class QuietStaticHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, directory: str | None = None, redirect_target: str = "", **kwargs):
        self.redirect_target = redirect_target
        super().__init__(*args, directory=directory, **kwargs)

    def do_GET(self):  # noqa: N802
        if self.path == "/redirect-to-legacy":
            self.send_response(302)
            self.send_header("Location", self.redirect_target + "/index.html")
            self.end_headers()
            return
        if self.path == "/error-route":
            payload = b"synthetic route error; no candidate content"
            self.send_response(503)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        super().do_GET()

    def log_message(self, *_args):
        return


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def start_server(root: Path, port: int, redirect_target: str = "") -> tuple[ReusableTCPServer, threading.Thread, str]:
    handler = lambda *args, **kwargs: QuietStaticHandler(  # noqa: E731
        *args, directory=str(root), redirect_target=redirect_target, **kwargs
    )
    server = ReusableTCPServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=server.serve_forever, name=f"sacocast-{port}", daemon=True)
    thread.start()
    return server, thread, f"http://127.0.0.1:{port}"


def browser_launch(playwright):
    diagnostic = {
        "engine": "chromium",
        "browser": "Playwright-managed Chromium",
        "playwright_version": __import__("importlib.metadata", fromlist=["version"]).version("playwright"),
        "executable": playwright.chromium.executable_path,
        "channel": "chromium",
        "headless": True,
    }
    browser = playwright.chromium.launch(channel="chromium", headless=True, timeout=30_000)
    diagnostic["browser_version"] = browser.version
    return browser, diagnostic


def js_fetch(page: Page, url: str) -> dict[str, Any]:
    return page.evaluate(
        """async (url) => {
          const response = await fetch(url, {cache: 'no-store', redirect: 'follow'});
          const bytes = new Uint8Array(await response.arrayBuffer());
          let text = '';
          for (let i = 0; i < bytes.length; i += 8192) {
            text += String.fromCharCode(...bytes.subarray(i, i + 8192));
          }
          return {
            status: response.status,
            ok: response.ok,
            url: response.url,
            content_type: response.headers.get('content-type') || '',
            bytes: bytes.length,
            body_b64: btoa(text),
          };
        }""",
        url,
    )


def decode_body(result: dict[str, Any]) -> bytes:
    return base64.b64decode(result["body_b64"])


def init_permission_probe(page: Page):
    page.add_init_script(
        """(() => {
          window.__phase2PermissionCalls = 0;
          try {
            if ('Notification' in window && window.Notification && window.Notification.requestPermission) {
              const native = window.Notification;
              Object.defineProperty(window, 'Notification', {configurable: true, value: {
                permission: native.permission,
                requestPermission: async () => { window.__phase2PermissionCalls++; return 'denied'; }
              }});
            }
          } catch (_) {}
        })();"""
    )


def origin(url: str) -> str:
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}"


def is_allowed_origin(url: str, allowed_origins: set[str]) -> bool:
    return origin(url) in allowed_origins


def network_guard(external: list[dict[str, Any]], allowed_origins: set[str]):
    def handler(route: Route):
        request = route.request
        if is_allowed_origin(request.url, allowed_origins):
            route.continue_()
            return
        external.append({"url": request.url, "method": request.method, "resource_type": request.resource_type})
        route.abort()

    return handler


def marker_from_candidate(candidate_root: Path) -> dict[str, Any]:
    return json.loads((candidate_root / "data/review-candidate.json").read_text(encoding="utf-8"))


def manifest_from_candidate(candidate_root: Path) -> dict[str, Any]:
    return json.loads((candidate_root / "data/publication-manifest.json").read_text(encoding="utf-8"))


def route_identity_probe(
    browser: Browser,
    candidate_url: str,
    legacy_url: str,
    candidate_root: Path,
    mode: str,
) -> dict[str, Any]:
    external: list[dict[str, Any]] = []
    requests: list[dict[str, Any]] = []
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, service_workers="block")
    page = context.new_page()
    init_permission_probe(page)

    expected_marker = marker_from_candidate(candidate_root)
    expected_manifest = manifest_from_candidate(candidate_root)
    mutations: dict[str, str] = {}

    def mutation_route(route: Route):
        url = route.request.url
        if mode == "stale_candidate_marker" and url.endswith("/data/review-candidate.json"):
            stale = dict(expected_marker)
            stale["candidate_id"] = "sacocast-campaign8-stale"
            stale["source_commit"] = BASELINE_SHA
            body = json.dumps(stale).encode()
            route.fulfill(status=200, content_type="application/json", body=body)
            mutations["marker"] = "stale"
            return
        if mode == "mismatched_manifest_assets" and url.endswith("/data/publication-manifest.json"):
            mismatched = dict(expected_manifest)
            mismatched["candidate"] = dict(expected_manifest.get("candidate", {}))
            mismatched["candidate"]["source_commit"] = BASELINE_SHA
            body = json.dumps(mismatched).encode()
            route.fulfill(status=200, content_type="application/json", body=body)
            mutations["manifest"] = "source_commit_mismatch"
            return
        if mode == "missing_required_asset" and url.endswith("/research.mjs"):
            route.fulfill(status=404, content_type="text/plain", body=b"synthetic missing asset")
            mutations["research.mjs"] = "404"
            return
        if is_allowed_origin(url, {candidate_url, legacy_url}):
            route.continue_()
        else:
            external.append({"url": url, "method": route.request.method, "resource_type": route.request.resource_type})
            route.abort()

    context.route("**/*", mutation_route)
    if mode == "wrong_legacy_root":
        start_url = legacy_url + "/index.html"
    elif mode == "redirect_wrong_origin":
        start_url = candidate_url + "/redirect-to-legacy"
    elif mode == "error_non_html":
        start_url = candidate_url + "/error-route"
    else:
        start_url = candidate_url + "/research.html"

    response_status = None
    final_url = start_url
    page_errors: list[str] = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    try:
        response = page.goto(start_url, wait_until="domcontentloaded", timeout=20_000)
        response_status = response.status if response else None
        final_url = page.url
        if mode not in {"error_non_html"}:
            page.wait_for_timeout(700)
    except Exception as error:
        page_errors.append(f"navigation: {type(error).__name__}: {error}")

    fetched: dict[str, dict[str, Any]] = {}
    if mode not in {"wrong_legacy_root", "redirect_wrong_origin", "error_non_html"}:
        for asset in REQUIRED_CANDIDATE_ASSETS:
            try:
                result = js_fetch(page, candidate_url + "/" + asset)
                body = decode_body(result)
                fetched[asset] = {k: result[k] for k in ("status", "ok", "url", "content_type", "bytes")}
                fetched[asset]["sha256"] = sha256_bytes(body)
                if asset.endswith(".json"):
                    try:
                        fetched[asset]["json"] = json.loads(body.decode())
                    except Exception:
                        fetched[asset]["json_error"] = True
            except Exception as error:
                fetched[asset] = {"status": None, "error": f"{type(error).__name__}: {error}"}

    marker = fetched.get("data/review-candidate.json", {}).get("json", {})
    manifest = fetched.get("data/publication-manifest.json", {}).get("json", {})
    expected_hashes = {
        asset: sha256_file(candidate_root / asset)
        for asset in REQUIRED_CANDIDATE_ASSETS
        if (candidate_root / asset).is_file()
    }
    identity_ok = (
        mode == "positive_candidate"
        and response_status == 200
        and final_url == candidate_url + "/research.html"
        and marker.get("candidate_id") == expected_marker.get("candidate_id") == CANDIDATE_ID
        and marker.get("source_commit") == SOURCE_SHA
        and marker.get("task") == "ENG-009"
        and marker.get("campaign") == "VIII"
        and manifest.get("candidate", {}).get("source_commit") == SOURCE_SHA
        and manifest.get("campaign") == "VIII"
        and all(fetched.get(asset, {}).get("status") == 200 for asset in REQUIRED_CANDIDATE_ASSETS)
        and all(fetched.get(asset, {}).get("sha256") == value for asset, value in expected_hashes.items())
        and not external
        and page.evaluate("window.__phase2PermissionCalls || 0") == 0
    )
    if mode != "positive_candidate":
        identity_ok = not (
            final_url == candidate_url + "/research.html"
            and marker.get("candidate_id") == CANDIDATE_ID
            and marker.get("source_commit") == SOURCE_SHA
            and manifest.get("candidate", {}).get("source_commit") == SOURCE_SHA
            and all(fetched.get(asset, {}).get("status") == 200 for asset in REQUIRED_CANDIDATE_ASSETS)
        )
    outcome = "PASS" if identity_ok else "FAIL"
    result = {
        "case_id": f"route-{mode}",
        "source_sha": SOURCE_SHA,
        "candidate_id": CANDIDATE_ID,
        "route_kind": mode,
        "viewport": {"width": 1440, "height": 1000},
        "expected": {"identity": "candidate" if mode == "positive_candidate" else "rejected", "no_delivery": True},
        "observed": {
            "response_status": response_status,
            "final_url": final_url,
            "marker": {k: marker.get(k) for k in ("candidate_id", "source_commit", "task", "campaign")},
            "manifest_source_commit": manifest.get("candidate", {}).get("source_commit"),
            "fetched": fetched,
            "external_requests_intercepted": external,
            "permission_calls": page.evaluate("window.__phase2PermissionCalls || 0"),
            "origin_policy": sorted({candidate_url, legacy_url}),
            "service_workers": "blocked",
            "secure_context": bool(page.evaluate("window.isSecureContext")),
            "page_errors": page_errors,
        },
        "metrics": {"asset_count_checked": len(fetched), "asset_hashes_match": all(fetched.get(a, {}).get("sha256") == h for a, h in expected_hashes.items())},
        "outcome": outcome,
        "failure_reason": None if identity_ok else "candidate route identity or required asset contract did not match expected state",
        "commands": ["python3 research/qa-001-phase2-preview-map/run_matrix.py --candidate <candidate> --legacy <legacy>"],
        "artifact_hashes": expected_hashes,
        "applicability": "local browser evidence only",
        "gate_effect": "positive local identity evidence; does not establish hosted HTTPS or release acceptance" if mode == "positive_candidate" else "negative gate evidence prevents server/manifest confusion",
        "production_eligible": False,
        "hosted_https_verified": False,
        "physical_device_verified": False,
        "notify004_accepted": False,
        "no_live_delivery": not any(item["method"] != "GET" or "workers.dev" in item["url"] for item in external),
    }
    page.close()
    context.close()
    return result


def tile_coordinates(url: str) -> tuple[int, int, int] | None:
    match = re.search(r"/(\d+)/(\d+)/(\d+)(?:\.png)?(?:\?|$)", url)
    if not match:
        return None
    z, x, y = (int(value) for value in match.groups())
    return z, x, y


def map_measure(page: Page, screenshot_path: Path | None = None) -> dict[str, Any]:
    if screenshot_path:
        page.locator("#coastalMap").screenshot(path=str(screenshot_path), timeout=30_000)
    script = """() => {
      const root = document.getElementById('coastalMap');
      const box = root.getBoundingClientRect();
      const images = [...root.querySelectorAll('.leaflet-tile')];
      const loaded = images.filter(image => image.complete && image.naturalWidth > 0 && getComputedStyle(image).opacity !== '0');
      return {
        width: Math.round(box.width), height: Math.round(box.height), tile_count: images.length,
        loaded_count: loaded.length, fallback_visible: !document.getElementById('mapAccessibleFallback')?.hidden,
        fallback_text: document.getElementById('mapFallbackStatus')?.textContent || '',
        fallback_items: document.querySelectorAll('#mapFallbackItems li').length,
        camera_links: document.querySelectorAll('#mapCameraLinks a').length,
        map_status: document.getElementById('mapBasemapStatus')?.textContent || '',
        overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
        synthetic_images: loaded.filter(image => image.naturalWidth === 256 && image.naturalHeight === 256).length,
      };
    }"""
    measured = page.evaluate(script)
    if screenshot_path:
        image = Image.open(screenshot_path).convert("RGB")
        points = [
            image.getpixel((x, y))
            for y in range(20, max(21, image.height - 20), 12)
            for x in range(20, max(21, image.width - 20), 12)
        ]
        blanks = sum(color in ((38, 67, 83), (221, 221, 221)) for color in points)
        measured["blank_fraction"] = round(blanks / len(points), 4) if points else None
        measured["screenshot_sha256"] = sha256_file(screenshot_path)
        measured["screenshot_bytes"] = screenshot_path.stat().st_size
    return measured


def map_case(browser: Browser, legacy_url: str, fixtures: Path, output_dir: Path, scenario: str, viewport_width: int) -> dict[str, Any]:
    external: list[dict[str, Any]] = []
    tile_events: list[dict[str, Any]] = []
    tile_counts: dict[str, int] = {"requested": 0, "loaded": 0, "error": 0, "pending": 0}
    scenario_counts: dict[str, int] = {}
    context = browser.new_context(viewport={"width": viewport_width, "height": 900}, service_workers="block")

    def guarded_route(route: Route):
        request = route.request
        parsed = urlparse(request.url)
        host = parsed.hostname or ""
        provider = TILE_HOSTS.get(host)
        if provider:
            started = time.monotonic()
            tile_counts["requested"] += 1
            scenario_counts[provider] = scenario_counts.get(provider, 0) + 1
            coordinate = tile_coordinates(request.url)
            number = scenario_counts[provider]
            status = 200
            body = (fixtures / f"{provider}-z12-x1200-y1500.png").read_bytes()
            content_type = "image/png"
            if scenario == "partial_mixed" and provider == "streets" and number % 2 == 0:
                status, body, content_type = 404, b"synthetic tile missing", "text/plain"
            elif scenario == "corrupt_response" and provider == "streets":
                body, content_type = b"SYNTHETIC-CORRUPT-PNG", "image/png"
            elif scenario == "bounded_delay" and provider == "streets" and number == 1:
                time.sleep(0.8)
            elif scenario == "all_fail":
                status, body, content_type = 503, b"synthetic tile failure", "text/plain"
            elif scenario == "recovery_retry" and provider == "streets" and number <= 3:
                status, body, content_type = 404, b"synthetic first-attempt failure", "text/plain"
            elapsed_ms = round((time.monotonic() - started) * 1000, 1)
            if status == 200 and content_type == "image/png" and body.startswith(b"\x89PNG"):
                tile_counts["loaded"] += 1
            else:
                tile_counts["error"] += 1
            tile_events.append({"provider": provider, "url": request.url, "coordinate": coordinate, "status": status, "elapsed_ms": elapsed_ms, "bytes": len(body), "sha256": sha256_bytes(body)})
            route.fulfill(status=status, content_type=content_type, body=body)
            return
        if is_allowed_origin(request.url, {legacy_url}):
            route.continue_()
            return
        external.append({"url": request.url, "method": request.method, "resource_type": request.resource_type})
        route.abort()

    context.route("**/*", guarded_route)
    page = context.new_page()
    init_permission_probe(page)
    page_errors: list[str] = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    url = legacy_url + "/index.html"
    started = time.monotonic()
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=20_000)
        page.locator("#coastalToolsDetails > summary").click()
        page.locator("#mapTools > summary").click()
        page.locator("#coastalMap").scroll_into_view_if_needed()
        page.wait_for_timeout(1_800)
    except Exception as error:
        page_errors.append(f"setup: {type(error).__name__}: {error}")
    initial_shot = output_dir / "figures" / f"map-{scenario}-{viewport_width}-initial.png"
    initial = map_measure(page, initial_shot)
    switch: dict[str, Any] = {}
    if scenario == "recovery_retry":
        try:
            page.locator("#coastalBasemap").select_option("imagery")
            page.wait_for_timeout(1_400)
            switch["imagery"] = map_measure(page)
            page.locator("#coastalBasemap").select_option("streets")
            page.wait_for_timeout(1_400)
            recovery_shot = output_dir / "figures" / f"map-{scenario}-{viewport_width}-recovery.png"
            switch["streets_after_retry"] = map_measure(page, recovery_shot)
        except Exception as error:
            switch["error"] = f"{type(error).__name__}: {error}"
    duration_ms = round((time.monotonic() - started) * 1000, 1)
    metrics = {
        "initial": initial,
        "switch": switch,
        "tile_counts": tile_counts,
        "tile_events": tile_events,
        "duration_ms": duration_ms,
        "external_requests_intercepted": external,
        "page_errors": page_errors,
        "permission_calls": page.evaluate("window.__phase2PermissionCalls || 0"),
        "origin_policy": [legacy_url],
        "service_workers": "blocked",
        "secure_context": bool(page.evaluate("window.isSecureContext")),
    }
    if scenario == "all_success":
        passed = initial["loaded_count"] >= 1 and initial.get("blank_fraction", 1) < 0.03 and not initial["fallback_visible"] and initial["camera_links"] == 5
        reason = None if passed else "synthetic success tiles did not produce a complete positive map measurement"
    elif scenario == "partial_mixed":
        passed = initial["loaded_count"] >= 1 and tile_counts["error"] >= 3 and initial["fallback_visible"] and initial["camera_links"] == 5
        reason = None if passed else "partial mixed tile faults did not expose the accessible fallback contract"
    elif scenario in {"corrupt_response", "all_fail"}:
        passed = tile_counts["error"] >= 3 and initial["fallback_visible"] and initial["camera_links"] == 5
        reason = None if passed else "invalid or failed tile responses did not reach the fallback threshold"
    elif scenario == "bounded_delay":
        delays = [event["elapsed_ms"] for event in tile_events if event["elapsed_ms"] >= 700]
        passed = bool(delays) and max(delays) < 2_000 and initial["camera_links"] == 5
        reason = None if passed else "bounded delayed response was not measured within the declared limit"
    else:
        recovered = switch.get("streets_after_retry", {})
        recovery_measured = bool(recovered) and "loaded_count" in recovered and "fallback_visible" in recovered
        if not recovery_measured:
            outcome = "UNKNOWN"
            passed = False
            reason = "recovery outcome unmeasured; no defect or recovery acceptance may be inferred"
        else:
            passed = recovered.get("loaded_count", 0) >= 1 and not recovered.get("fallback_visible", True)
            reason = None if passed else "measured recovery defect: tiles reload, but the accessible fallback remains visible after recovery"
            outcome = "PASS" if passed else "FAIL"
    if scenario != "recovery_retry":
        outcome = "PASS" if passed else "FAIL"
    recovery_observation = {
        "status": "measured" if scenario == "recovery_retry" and switch.get("streets_after_retry") else "not_applicable" if scenario != "recovery_retry" else "unmeasured",
        "after_retry": switch.get("streets_after_retry") if scenario == "recovery_retry" else None,
    }
    metrics["recovery"] = recovery_observation
    result = {
        "case_id": f"map-{scenario}-{viewport_width}",
        "source_sha": SOURCE_SHA,
        "candidate_id": CANDIDATE_ID,
        "built_publication_sha256": None,
        "fixture_sha256": sha256_file(fixtures / "fixture-manifest.json"),
        "route_kind": "legacy-local-synthetic-tile-interception",
        "viewport": {"width": viewport_width, "height": 900},
        "browser": "Playwright-managed Chromium",
        "expected": {"scenario": scenario, "external_tile_network": "intercepted_or_denied", "production_map": False},
        "observed": metrics,
        "metrics": {"requested": tile_counts["requested"], "loaded": tile_counts["loaded"], "error": tile_counts["error"], "pending": tile_counts["pending"], "blank_fraction": initial.get("blank_fraction")},
        "outcome": outcome,
        "failure_reason": reason,
        "commands": ["python3 research/qa-001-phase2-preview-map/run_matrix.py --candidate <candidate> --legacy <legacy>"],
        "artifact_hashes": {str(path.relative_to(output_dir)): sha256_file(path) for path in (output_dir / "figures").glob(f"map-{scenario}-{viewport_width}-*.png")},
        "applicability": "legacy map only; colored fixtures are synthetic and have no geographic meaning",
        "gate_effect": "measured local fallback and recovery evidence; no hosted, physical-device, notification or production acceptance",
        "production_eligible": False,
        "hosted_https_verified": False,
        "physical_device_verified": False,
        "notify004_accepted": False,
        "no_live_delivery": not any("workers.dev" in item["url"] or item["method"] != "GET" for item in external),
    }
    page.close()
    context.close()
    return result


def build_source_manifest(candidate_root: Path, legacy_root: Path, fixtures: Path, browser_info: dict[str, Any], build_log_dir: Path | None, roots: dict[str, str]) -> dict[str, Any]:
    publication = candidate_root / "data/publication-manifest.json"
    assets = {}
    for relative in REQUIRED_CANDIDATE_ASSETS + ("index.html", "js/map.js", "js/vendor/leaflet-1.9.4.js"):
        root = candidate_root if relative in REQUIRED_CANDIDATE_ASSETS else legacy_root
        path = root / relative
        assets[relative] = {"path": relative, "bytes": path.stat().st_size, "sha256": sha256_file(path)} if path.is_file() else {"path": relative, "missing": True}
    logs = {}
    if build_log_dir:
        for path in sorted(build_log_dir.glob("*.log")):
            logs[path.name] = {"path": str(path), "sha256": sha256_file(path), "bytes": path.stat().st_size, "text": path.read_text(encoding="utf-8", errors="replace")[-4000:]}
    legacy_tree_sha, legacy_file_count = tree_manifest(legacy_root)
    return {
        "schema_version": 1,
        "producer": PRODUCER,
        "created_at": utc_now(),
        "permitted_input_provenance": {
            "assigned_branch": "research/coastal-platform-release-qualification",
            "assigned_baseline": BASELINE_SHA,
            "immutable_candidate_source_sha": SOURCE_SHA,
            "eng_recovery_input": "0ca8f7f2570a46534b0543b78fd526d8b0b04b12 (read-only context only)",
            "fixture_rights": "synthetic_only",
        },
        "roots": roots,
        "candidate": {"candidate_id": CANDIDATE_ID, "source_sha": SOURCE_SHA, "publication_manifest": str(publication), "publication_manifest_sha256": sha256_file(publication)},
        "legacy": {"artifact_root": str(legacy_root), "artifact_sha256": legacy_tree_sha, "file_count": legacy_file_count, "hash_method": "sha256(sorted relative path, byte length and file hash manifest)"},
        "assets": assets,
        "fixture_manifest": {"path": str(fixtures / "fixture-manifest.json"), "sha256": sha256_file(fixtures / "fixture-manifest.json"), "bytes": (fixtures / "fixture-manifest.json").stat().st_size},
        "browser": browser_info,
        "build_and_validation_logs": logs,
        "secure_context_observation": "loopback HTTP is not a secure context; no hosted HTTPS claim",
        "route_observation": "two disjoint loopback origins only; all non-loopback requests intercepted and aborted",
        "production_eligible": False,
        "hosted_https_verified": False,
        "physical_device_verified": False,
        "notify004_accepted": False,
        "no_live_delivery": True,
    }


def blocked_case(case_id: str, route_kind: str, viewport: dict[str, int], reason: str) -> dict[str, Any]:
    return {
        "case_id": case_id,
        "source_sha": SOURCE_SHA,
        "candidate_id": CANDIDATE_ID,
        "built_publication_sha256": None,
        "fixture_sha256": None,
        "route_kind": route_kind,
        "viewport": viewport,
        "browser": "Playwright-managed Chromium (unavailable)",
        "expected": {"status": "requires managed browser"},
        "observed": {"status": "not_executed", "blocker": reason},
        "metrics": {"requested": None, "loaded": None, "error": None, "pending": None},
        "outcome": "BLOCKED",
        "failure_reason": reason,
        "commands": ["python3 -m playwright install chromium", "python3 research/qa-001-phase2-preview-map/run_matrix.py <browser matrix command>"],
        "artifact_hashes": {},
        "applicability": "not executed because the required managed browser runtime was unavailable",
        "gate_effect": "browser evidence unavailable; no acceptance claim",
        "production_eligible": False,
        "hosted_https_verified": False,
        "physical_device_verified": False,
        "notify004_accepted": False,
        "no_live_delivery": True,
    }


def case_error(case_id: str, route_kind: str, viewport: dict[str, int], error: Exception) -> dict[str, Any]:
    reason = f"case execution error; evidence is unknown and must not be upgraded: {type(error).__name__}: {error}"
    return {
        "case_id": case_id,
        "source_sha": SOURCE_SHA,
        "candidate_id": CANDIDATE_ID,
        "built_publication_sha256": None,
        "fixture_sha256": None,
        "route_kind": route_kind,
        "viewport": viewport,
        "browser": "Playwright-managed Chromium",
        "expected": {"status": "case execution"},
        "observed": {"status": "case_error", "error": reason},
        "metrics": {},
        "outcome": "UNKNOWN",
        "failure_reason": reason,
        "commands": ["python3 research/qa-001-phase2-preview-map/run_matrix.py <browser matrix command>"],
        "artifact_hashes": {},
        "applicability": "case interrupted after browser launch; prior cases remain independently classified",
        "gate_effect": "unknown evidence; no acceptance claim",
        "production_eligible": False,
        "hosted_https_verified": False,
        "physical_device_verified": False,
        "notify004_accepted": False,
        "no_live_delivery": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--legacy", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=SCRIPT_DIR)
    parser.add_argument("--fixtures-work", type=Path, required=True)
    parser.add_argument("--build-log-dir", type=Path)
    parser.add_argument("--candidate-port", type=int, default=8878)
    parser.add_argument("--legacy-port", type=int, default=8765)
    args = parser.parse_args()
    output = args.output.resolve()
    results_dir = output / "results"
    figures_dir = results_dir / "figures"
    results_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)
    fixtures_work = args.fixtures_work.resolve()
    fixtures_work.mkdir(parents=True, exist_ok=True)
    generator = SCRIPT_DIR / "fixtures/generate_synthetic_tiles.py"
    subprocess.run(["python3", str(generator), str(fixtures_work)], check=True)

    legacy_server = candidate_server = None
    browser = None
    command_log = [
        f"git clone --branch research/coastal-platform-release-qualification --single-branch https://github.com/nycguy/saco-coast-watch.git <repo>",
        f"git fetch origin cf21942f60d77042335eb0349344a00fa69c8bff 0ca8f7f2570a46534b0543b78fd526d8b0b04b12",
        "python3 scripts/build_campaign8_candidate.py --output <candidate> --offline --commit cf21942f60d77042335eb0349344a00fa69c8bff --branch implementation/coastal-platform-campaign-8",
        "python3 scripts/build_validation_artifact.py <legacy-validation>",
        "python3 scripts/verify_site_artifact.py <legacy-validation>",
        "python3 scripts/qualify_campaign8_release.py <candidate>",
        f"python3 {generator} {fixtures_work}",
        "python3 -m playwright install chromium -> BLOCKED: pinned CDN returned HTTP 403; no browser substitution used",
    ]
    try:
        legacy_server, _, legacy_url = start_server(args.legacy.resolve(), args.legacy_port)
        candidate_server, _, candidate_url = start_server(args.candidate.resolve(), args.candidate_port, redirect_target=legacy_url)
        command_log.extend([f"HTTP legacy root: {legacy_url} -> {args.legacy.resolve()}", f"HTTP candidate root: {candidate_url} -> {args.candidate.resolve()}"])
        with sync_playwright() as playwright:
            try:
                browser, browser_info = browser_launch(playwright)
            except Exception as error:
                reason = f"managed Playwright Chromium unavailable: {type(error).__name__}: {error}"
                browser_info = {
                    "engine": "chromium",
                    "browser": "Playwright-managed Chromium",
                    "playwright_version": "installed",
                    "status": "BLOCKED",
                    "error": reason,
                    "secure_context": "not observed because browser did not launch",
                }
                identity_cases = ["positive_candidate", "wrong_legacy_root", "stale_candidate_marker", "mismatched_manifest_assets", "missing_required_asset", "redirect_wrong_origin", "error_non_html"]
                matrix = [blocked_case(f"route-{mode}", "local-route-identity", {"width": 1440, "height": 1000}, reason) for mode in identity_cases]
                for scenario in ("all_success", "partial_mixed", "corrupt_response", "bounded_delay", "all_fail", "recovery_retry"):
                    for width in VIEWPORTS:
                        matrix.append(blocked_case(f"map-{scenario}-{width}", "legacy-local-synthetic-tile-interception", {"width": width, "height": 900}, reason))
            else:
                identity_cases = ["positive_candidate", "wrong_legacy_root", "stale_candidate_marker", "mismatched_manifest_assets", "missing_required_asset", "redirect_wrong_origin", "error_non_html"]
                route_results = []
                for mode in identity_cases:
                    try:
                        route_results.append(route_identity_probe(browser, candidate_url, legacy_url, args.candidate.resolve(), mode))
                    except Exception as error:
                        route_results.append(case_error(f"route-{mode}", "local-route-identity", {"width": 1440, "height": 1000}, error))
                matrix = list(route_results)
                for scenario in ("all_success", "partial_mixed", "corrupt_response", "bounded_delay", "all_fail", "recovery_retry"):
                    for width in VIEWPORTS:
                        try:
                            matrix.append(map_case(browser, legacy_url, fixtures_work, results_dir, scenario, width))
                        except Exception as error:
                            matrix.append(case_error(f"map-{scenario}-{width}", "legacy-local-synthetic-tile-interception", {"width": width, "height": 900}, error))
            source_manifest = build_source_manifest(
                args.candidate.resolve(), args.legacy.resolve(), fixtures_work, browser_info, args.build_log_dir.resolve() if args.build_log_dir else None,
                {"candidate": candidate_url, "legacy": legacy_url},
            )
    finally:
        if browser:
            browser.close()
        if candidate_server:
            candidate_server.shutdown(); candidate_server.server_close()
        if legacy_server:
            legacy_server.shutdown(); legacy_server.server_close()

    publication_hash = source_manifest["candidate"]["publication_manifest_sha256"]
    for item in matrix:
        item["built_publication_sha256"] = publication_hash
        if item.get("fixture_sha256") is None:
            item["fixture_sha256"] = source_manifest["fixture_manifest"]["sha256"]
    (results_dir / "matrix.json").write_text(json.dumps({"schema_version": 1, "producer": PRODUCER, "created_at": utc_now(), "cases": matrix}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (results_dir / "source-manifest.json").write_text(json.dumps(source_manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    command_log.extend(["All external requests: intercepted and aborted or fulfilled with synthetic tile bytes; no live route, paid service, hosting, deployment, permission, subscription, or notification.", f"Browser: {source_manifest['browser']}", f"Case count: {len(matrix)}"])
    (results_dir / "command-log.txt").write_text("\n".join(command_log) + "\n", encoding="utf-8")
    print(json.dumps({"cases": len(matrix), "passed": sum(item["outcome"] == "PASS" for item in matrix), "failed": sum(item["outcome"] == "FAIL" for item in matrix), "matrix": str(results_dir / "matrix.json")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
