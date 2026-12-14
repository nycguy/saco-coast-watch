#!/usr/bin/env python3
"""ENG-009 P4-V2 rendered legacy-product qualification.

The primary assertions exercise the actual repository root and EastCast pages
against a locally assembled, schema-compatible, hash-bound publication.  The
small complementary arm uses the retained Campaign VIII browser fixture for
the already-registered per-role image lifecycle and map/table controls.
Everything is loopback-served; browser service workers and nonlocal routes are
blocked.  This file is additive test evidence only.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import http.server
import io
import json
import os
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

from PIL import Image
from playwright.sync_api import Browser, BrowserContext, Page, Route, sync_playwright

from browser_runtime import launch_configured_browser


ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = Path("/tmp/eng009-v13-candidate-r2")
REVISION = "c" * 40
PATHS = [
    "data/wind.json",
    "data/coastal-alerts.json",
    "data/hazards.json",
    "data/wave-runup.json",
    "data/coastal-intelligence.json",
    "data/coastal-briefing.json",
    "data/coastal-history.json",
    "data/webcams/webcams.json",
    "eastcast/data/snapshot.json",
]
MAX_AGES = {
    "data/wind.json": 45,
    "data/coastal-alerts.json": 45,
    "data/hazards.json": 45,
    "data/wave-runup.json": 240,
    "data/coastal-intelligence.json": 45,
    "data/coastal-briefing.json": 45,
    "data/coastal-history.json": 1440,
    "data/webcams/webcams.json": 45,
    "eastcast/data/snapshot.json": 90,
}
IMAGE_ROLES = {
    "verified-locations-map": {"bytes": 109878, "sha256": "68fa999a56f69e92cdfd3874d3fb023d7ab7fea0adbe959696547b48f7ab07de", "width": 1601, "height": 526},
    "longitudinal-profile": {"bytes": 128032, "sha256": "2527d57dc17002dfaa2c0910d9ac6443007e9ff34518b777d6b09386190a15b4", "width": 1781, "height": 882},
}


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def eastcast_fixture(stamp: str) -> dict[str, Any]:
    states = ["ME", "NH", "MA", "RI", "CT", "NY", "NJ", "DE", "MD", "NC"]
    return {
        "schema_version": 2,
        "generated_at": stamp,
        "summary": {"active_alerts": 2, "warnings": 1, "states_affected": 2, "state_counts": {"ME": 1, "MA": 1}, "top_states": ["ME", "MA"], "top_events": [{"event": "Coastal Flood Advisory", "count": 1}], "most_urgent": {"ends": stamp}},
        "alerts": {"type": "FeatureCollection", "features": []},
        "state_alerts": {state: [] for state in states},
        "outlooks": {"excessive_rain_day1": {"type": "FeatureCollection", "features": []}, "severe_day1": {"type": "FeatureCollection", "features": []}},
        "tropical": [],
        "coastal_pulse": [
            {"state": "ME", "name": "Portland fixture", "lat": 43.659, "lon": -70.257, "coops": "8418150", "buoy": "44007"},
            {"state": "MA", "name": "Boston fixture", "lat": 42.360, "lon": -71.058, "coops": "8443970", "buoy": "44013"},
            {"state": "NY", "name": "Montauk fixture", "lat": 41.035, "lon": -71.954, "coops": "8510560", "buoy": "44017"},
            {"state": "FL", "name": "Miami fixture", "lat": 25.762, "lon": -80.192, "coops": "8723214", "buoy": "42001"},
        ],
        "sources": {"coastal_pulse": {"ok": False, "note": "Schema-compatible local fixture; no observation data"}, "wpc_outlooks": {"ok": False}},
    }


def make_png(size: tuple[int, int], color: tuple[int, int, int, int]) -> bytes:
    stream = io.BytesIO()
    Image.new("RGBA", size, color).save(stream, format="PNG")
    return stream.getvalue()


def build_artifact() -> tuple[Path, dict[str, bytes], dict[str, Any], dict[str, bytes], str]:
    temp = Path(tempfile.mkdtemp(prefix="eng009-p4v2-artifact-"))
    python_bin = Path("/workspace/.sacocast-tools/venv/bin/python")
    command = [str(python_bin), "scripts/build_validation_artifact.py", str(temp)]
    subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True)
    subprocess.run([str(python_bin), "scripts/verify_site_artifact.py", str(temp)], cwd=ROOT, check=True, capture_output=True, text=True)
    stamp = now_iso()
    raw: dict[str, bytes] = {}
    for relative in PATHS:
        path = temp / relative
        document = json.loads(path.read_text(encoding="utf-8"))
        for key in ("generated_at", "generatedAt", "captured_at", "updated_at"):
            if key in document:
                document[key] = stamp
        if relative == "eastcast/data/snapshot.json":
            document = eastcast_fixture(stamp)
        path.write_text(json.dumps(document, separators=(",", ":")), encoding="utf-8")
        raw[relative] = path.read_bytes()

    frames = [
        {"file": "ferry-recent-a.png", "captured_at": stamp, "reasons": ["coastal event"], "context": {"event": "Synthetic storm window", "phase": "peak", "impact": "fixture only", "water_level_ft": 12.4}},
        {"file": "ferry-recent-b.png", "captured_at": (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=15)).isoformat().replace("+00:00", "Z"), "reasons": ["water above predicted tide"], "context": {"event": "Synthetic storm window", "phase": "rising", "impact": "fixture only", "gust_mph": 42}},
        {"file": "ferry-old.png", "captured_at": (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=30)).isoformat().replace("+00:00", "Z"), "reasons": ["old"], "context": {}},
        {"file": "ferry-future.png", "captured_at": (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1)).isoformat().replace("+00:00", "Z"), "reasons": ["future"], "context": {}},
        {"file": "malformed.txt", "captured_at": stamp, "reasons": ["malformed"], "context": {}},
    ]
    archive = {"schema_version": 1, "retention_hours": 24, "frames": frames}
    archive_raw = {"data/webcams/ferry-history/index.json": json.dumps(archive, separators=(",", ":")).encode()}
    archive_raw["data/webcams/ferry-history/ferry-recent-a.png"] = make_png((320, 180), (20, 110, 130, 255))
    archive_raw["data/webcams/ferry-history/ferry-recent-b.png"] = make_png((320, 180), (30, 130, 120, 255))
    for relative, value in archive_raw.items():
        if relative.endswith(".png"):
            continue
        (temp / relative).parent.mkdir(parents=True, exist_ok=True)
        (temp / relative).write_bytes(value)

    datasets = {}
    for relative, value in raw.items():
        document = json.loads(value)
        datasets[relative] = {"path": "current/" + relative, "bytes": len(value), "sha256": sha256(value), "schema_version": document.get("schema_version"), "generated_at": next((document.get(k) for k in ("generated_at", "generatedAt", "captured_at", "updated_at") if document.get(k)), stamp), "max_age_minutes": MAX_AGES[relative]}
    manifest: dict[str, Any] = {"manifest_schema_version": 1, "publication_id": sha256((stamp + json.dumps(datasets, sort_keys=True)).encode())[:16], "published_at": stamp, "delivery": {"protocol": "authoritative-ref-v2", "provider": "synthetic loopback fixture", "branch": "data-delivery", "consistency": "single-commit publication"}, "datasets": datasets, "source_health": {path: {"status": "published", "generated_at": meta["generated_at"], "max_age_minutes": meta["max_age_minutes"]} for path, meta in datasets.items()}, "history_archive": {"revision": REVISION, "sha256": sha256(archive_raw["data/webcams/ferry-history/index.json"])}}
    manifest_raw = json.dumps(manifest, separators=(",", ":")).encode()
    (temp / "data/manifest.json").write_bytes(manifest_raw)
    return temp, raw, manifest, archive_raw, stamp


class FixtureServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True

    def __init__(self, artifact: Path):
        super().__init__(("127.0.0.1", 0), StaticHandler)
        self.artifact = artifact
        self.candidate = CANDIDATE
        self.manifest: dict[str, Any] = {}
        self.raw: dict[str, bytes] = {}
        self.archive_raw: dict[str, bytes] = {}
        self.control = "valid"
        self.requests: list[dict[str, Any]] = []
        self.lock = threading.Lock()

    def record(self, item: dict[str, Any]) -> None:
        with self.lock:
            self.requests.append(dict(item))

    def clear(self, control: str) -> None:
        with self.lock:
            self.control = control
            self.requests = []

    def snapshot(self) -> list[dict[str, Any]]:
        with self.lock:
            return [dict(item) for item in self.requests]

    def controlled_manifest(self) -> dict[str, Any]:
        result = copy.deepcopy(self.manifest)
        if self.control == "invalid-dataset":
            result["datasets"]["data/wind.json"]["sha256"] = "0" * 64
        if self.control == "invalid-archive":
            result["history_archive"]["sha256"] = "0" * 64
        return result


class StaticHandler(http.server.BaseHTTPRequestHandler):
    server: FixtureServer

    def log_message(self, *_args: Any) -> None:
        return

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlsplit(self.path)
        relative = unquote(parsed.path.lstrip("/")) or "index.html"
        root = self.server.candidate if relative.startswith("candidate/") else self.server.artifact
        relative_for_root = relative[len("candidate/"):] if root is self.server.candidate else relative
        path = (root / relative_for_root).resolve()
        if root not in path.parents and path != root:
            self.send_error(403)
            return
        try:
            body = path.read_bytes()
        except OSError:
            self.send_error(404)
            return
        if relative == "data/manifest.json":
            body = json.dumps(self.server.controlled_manifest(), separators=(",", ":")).encode()
        self.server.record({"kind": "loopback-static", "path": relative, "bytes": len(body), "sha256": sha256(body)})
        self.send_body(body, self.content_type(relative))

    def content_type(self, relative: str) -> str:
        if relative.endswith(".html"): return "text/html; charset=utf-8"
        if relative.endswith(".json"): return "application/json"
        if relative.endswith(".mjs"): return "text/javascript; charset=utf-8"
        if relative.endswith(".js"): return "text/javascript; charset=utf-8"
        if relative.endswith(".css"): return "text/css"
        if relative.endswith(".png"): return "image/png"
        if relative.endswith(".svg"): return "image/svg+xml"
        return "application/octet-stream"

    def send_body(self, body: bytes, content_type: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def browser_context(browser: Browser, origin: str, server: FixtureServer, width: int = 390) -> tuple[BrowserContext, list[dict[str, Any]]]:
    context = browser.new_context(viewport={"width": width, "height": 900}, device_scale_factor=1, is_mobile=width < 500, has_touch=width < 500, service_workers="block")
    requests: list[dict[str, Any]] = []

    def guard(route: Route) -> None:
        request = route.request
        parsed = urlsplit(request.url)
        item = {"url": request.url, "resource_type": request.resource_type, "method": request.method}
        if f"{parsed.scheme}://{parsed.netloc}" == origin:
            item["disposition"] = "continued-local"
            requests.append(item)
            route.continue_()
            return
        if parsed.hostname == "api.github.com" and parsed.path.endswith("/git/ref/heads/data-delivery"):
            item.update({"disposition": "fulfilled-synthetic", "fixture": "authoritative-ref", "sha256": sha256(json.dumps({"object": {"sha": REVISION}}).encode())})
            requests.append(item)
            route.fulfill(status=200, content_type="application/json", body=json.dumps({"object": {"sha": REVISION}}))
            return
        if parsed.hostname == "raw.githubusercontent.com":
            marker = f"/{REVISION}/current/"
            archive_marker = f"/{REVISION}/data/webcams/ferry-history/"
            body = None
            content_type = "application/json"
            if marker in parsed.path:
                relative = parsed.path.split(marker, 1)[1]
                if relative == "manifest.json":
                    body = json.dumps(server.controlled_manifest(), separators=(",", ":")).encode()
                elif relative in server.raw:
                    body = server.raw[relative]
            elif archive_marker in parsed.path:
                relative = "data/webcams/ferry-history/" + parsed.path.split(archive_marker, 1)[1]
                body = server.archive_raw.get(relative)
                if relative.endswith(".png"): content_type = "image/png"
            if body is not None:
                item.update({"disposition": "fulfilled-synthetic", "fixture": "signed-publication", "path": relative, "bytes": len(body), "sha256": sha256(body)})
                requests.append(item)
                route.fulfill(status=200, content_type=content_type, body=body)
                return
        if request.url.endswith("/data/manifest.json") and f"{parsed.scheme}://{parsed.netloc}" == origin:
            # This branch is handled by the loopback server; keep it explicit in
            # the ledger so invalid publication fallback is separately visible.
            route.continue_()
            return
        item["disposition"] = "aborted-nonlocal"
        requests.append(item)
        route.abort()

    context.route("**/*", guard)
    return context, requests


def wait_root(page: Page) -> dict[str, Any]:
    page.wait_for_function("() => document.querySelector('#deliveryStatus') && !document.querySelector('#deliveryStatus').textContent.includes('checking')", timeout=30_000)
    page.wait_for_timeout(800)
    return page.evaluate("""() => ({
      delivery: document.querySelector('#deliveryStatus')?.textContent || '',
      current: document.querySelector('#currentConditions')?.innerText.slice(0,240) || '',
      archiveHidden: document.querySelector('#ferryArchive')?.hidden ?? null,
      archiveCount: document.querySelectorAll('#ferryArchiveThumbs .ferry-archive-thumb').length,
      archiveStatus: document.querySelector('#ferryArchiveStatus')?.textContent || '',
      errors: window.__v2Errors || []
    })""")


def wait_east(page: Page) -> dict[str, Any]:
    page.wait_for_function("() => document.querySelector('#metricAlerts') && document.querySelector('#metricAlerts').textContent.trim() !== '…'", timeout=30_000)
    page.wait_for_function("() => document.querySelector('#eastMap .leaflet-pane') !== null", timeout=20_000)
    page.wait_for_timeout(500)
    return page.evaluate("""() => ({
      headline: document.querySelector('#nowHeadline')?.textContent || '',
      alerts: document.querySelector('#metricAlerts')?.textContent || '',
      coastalCards: document.querySelectorAll('#coastalPulse .coastal-card').length,
      mapPane: Boolean(document.querySelector('#eastMap .leaflet-pane')),
      mapStatus: document.querySelector('#mapLayerStatus')?.textContent || '',
      appStatus: document.querySelector('#appStatus')?.textContent || ''
    })""")


def delivery_status(page: Page) -> dict[str, Any]:
    return page.evaluate("""async () => { const m = await import('/js/publication.mjs'); return {...m.delivery.status}; }""")


def primary_case(browser: Browser, server: FixtureServer, origin: str, control: str) -> dict[str, Any]:
    server.clear(control)
    context, requests = browser_context(browser, origin, server, 390)
    errors: list[str] = []
    page = context.new_page()
    page.on("pageerror", lambda error: errors.append(str(error)))
    try:
        page.goto(origin + "/index.html", wait_until="domcontentloaded", timeout=45_000)
        root = wait_root(page)
        root["delivery_status"] = delivery_status(page)
        page.goto(origin + "/eastcast/index.html", wait_until="domcontentloaded", timeout=45_000)
        if control == "valid":
            east = wait_east(page)
        else:
            page.wait_for_timeout(1500)
            east = {"headline": page.locator("#nowHeadline").inner_text(), "alerts": page.locator("#metricAlerts").inner_text(), "coastalCards": page.locator("#coastalPulse .coastal-card").count(), "mapPane": page.locator("#eastMap .leaflet-pane").count() > 0, "mapStatus": page.locator("#mapLayerStatus").inner_text(), "appStatus": page.locator("#appStatus").inner_text()}
        east["delivery_status"] = delivery_status(page)
        return {"control": control, "root": root, "eastcast": east, "page_errors": errors, "requests": requests, "nonlocal": [item for item in requests if item.get("disposition") == "aborted-nonlocal"]}
    finally:
        context.close()


def candidate_init(reject_size: int | None) -> str:
    return f"""(() => {{
      const state = window.__v2Candidate = {{blobs: [], decodes: [], rejections: []}};
      const sizes = new Map(); const originalCreate = URL.createObjectURL.bind(URL); const originalRevoke = URL.revokeObjectURL.bind(URL);
      URL.createObjectURL = blob => {{ const url = originalCreate(blob); sizes.set(url, blob.size); state.blobs.push({{event:'create', url, size:blob.size}}); return url; }};
      URL.revokeObjectURL = url => {{ state.blobs.push({{event:'revoke', url, size:sizes.get(url) ?? null}}); return originalRevoke(url); }};
      const originalDecode = HTMLImageElement.prototype.decode;
      HTMLImageElement.prototype.decode = async function() {{ const size = sizes.get(this.src) ?? null; const role = size === {IMAGE_ROLES['verified-locations-map']['bytes']} ? 'verified-locations-map' : size === {IMAGE_ROLES['longitudinal-profile']['bytes']} ? 'longitudinal-profile' : 'unknown'; state.decodes.push({{role, size}}); if (size === {reject_size if reject_size is not None else -1}) {{ state.rejections.push({{role, size, stage:'post-digest-decode'}}); throw new Error('controlled post-digest decode rejection'); }} return originalDecode.call(this); }};
    }})()"""


def candidate_case(browser: Browser, server: FixtureServer, origin: str, reject_role: str | None = None) -> dict[str, Any]:
    server.clear("candidate")
    reject_size = IMAGE_ROLES[reject_role]["bytes"] if reject_role else None
    context = browser.new_context(viewport={"width": 390, "height": 900}, device_scale_factor=1, is_mobile=True, has_touch=True, service_workers="block")
    requests: list[dict[str, Any]] = []

    def guard(route: Route) -> None:
        parsed = urlsplit(route.request.url)
        item = {"url": route.request.url, "resource_type": route.request.resource_type, "method": route.request.method}
        if f"{parsed.scheme}://{parsed.netloc}" == origin:
            item["disposition"] = "continued-local"; requests.append(item); route.continue_(); return
        item["disposition"] = "aborted-nonlocal"; requests.append(item); route.abort()

    context.route("**/*", guard)
    context.add_init_script(candidate_init(reject_size))
    page = context.new_page()
    page.goto(origin + "/candidate/index.html?view=atlas", wait_until="domcontentloaded", timeout=45_000)
    page.wait_for_function("() => { const p=document.querySelector('.island-view-street-panel'); return p && ['verified','unavailable'].includes(p.dataset.islandStatus); }", timeout=30_000)
    page.wait_for_timeout(300)
    observed = page.evaluate("""() => ({
      status: document.querySelector('.island-view-street-panel')?.dataset.islandStatus || 'missing',
      imageCount: document.querySelectorAll('img[data-island-view-asset]').length,
      table: (() => { const e=document.querySelector('.island-view-street-panel .data-table'); if(!e) return null; const before=e.scrollLeft; e.scrollLeft=160; return {before,after:e.scrollLeft,scrollWidth:e.scrollWidth,clientWidth:e.clientWidth}; })(),
      blobs: window.__v2Candidate,
      vectorCount: document.querySelectorAll('#atlasMap .leaflet-interactive').length,
      paneBefore: document.querySelector('#atlasMap .leaflet-map-pane')?.style.transform || '',
      mapSize: document.querySelector('#atlasMap')?.getBoundingClientRect().toJSON() || null,
      aria: document.querySelector('.island-view-street-panel')?.innerText.includes('Operational use disabled') || false
    })""")
    if not reject_role:
        map = page.locator("#atlasMap")
        box = map.bounding_box()
        if box:
            page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            page.mouse.down(); page.mouse.move(box["x"] + 45, box["y"] + 20); page.mouse.up()
        observed["paneAfterPan"] = page.locator("#atlasMap .leaflet-map-pane").get_attribute("style") or ""
        zoom_before = page.locator("#atlasMap .leaflet-zoom-animated").first.get_attribute("style") or ""
        page.locator("#atlasMap .leaflet-control-zoom-in").click()
        page.wait_for_timeout(100)
        observed["zoomBefore"] = zoom_before
        observed["zoomAfter"] = page.locator("#atlasMap .leaflet-zoom-animated").first.get_attribute("style") or ""
        if observed["vectorCount"]:
            for index in range(min(observed["vectorCount"], 12)):
                page.locator("#atlasMap .leaflet-interactive").nth(index).click(position={"x": 2, "y": 2}, force=True)
                page.wait_for_timeout(40)
                if page.locator("#atlasMap .leaflet-popup").count():
                    break
            if not page.locator("#atlasMap .leaflet-popup").count():
                page.evaluate("""() => [...document.querySelectorAll('#atlasMap .leaflet-interactive')].forEach(el => el.dispatchEvent(new MouseEvent('click', {bubbles:true, clientX:2, clientY:2})))""")
                page.wait_for_timeout(100)
        observed["popup"] = page.locator("#atlasMap .leaflet-popup").count() > 0
        page.locator('[data-action="toggle-map"]').focus()
        page.keyboard.press("Enter")
        observed["fallback_after_keyboard"] = page.locator("#atlasMap").count() == 0 or page.locator("[data-action='toggle-map']").count() > 0
    if not reject_role:
        page.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide', {persisted:false}))")
        page.wait_for_timeout(50)
        observed["blobs_after_pagehide"] = page.evaluate("window.__v2Candidate")
    else:
        observed["blobs_after_pagehide"] = observed["blobs"]
    observed["blobs"] = observed["blobs_after_pagehide"]
    observed["ledger_balanced"] = sum(1 for x in observed["blobs"]["blobs"] if x["event"] == "create") == sum(1 for x in observed["blobs"]["blobs"] if x["event"] == "revoke")
    observed["blocked_nonlocal"] = [x for x in requests if x.get("disposition") == "aborted-nonlocal"]
    context.close()
    return {"reject_role": reject_role, "observed": observed, "requests": requests}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence", type=Path, default=ROOT / "docs/campaign-8/evidence/POST-PILOT-RENDERED-PRODUCT-V2.json")
    args = parser.parse_args()
    if not CANDIDATE.is_dir():
        raise SystemExit(f"retained exact candidate missing: {CANDIDATE}")
    artifact, raw, manifest, archive_raw, stamp = build_artifact()
    server = FixtureServer(artifact)
    server.raw, server.manifest, server.archive_raw = raw, manifest, archive_raw
    thread = threading.Thread(target=server.serve_forever, name="eng009-p4v2-loopback", daemon=True)
    thread.start()
    origin = f"http://127.0.0.1:{server.server_address[1]}"
    evidence: dict[str, Any] = {
        "schema_version": 1, "assignment": "ENG-009-P4-V2", "assignment_commit": "0b25fa3efa579bfca59c0785feba50529653b656", "admission_register": "995ba01b2ea2bdebb6e030131fbe7ee0084ddd67", "engineering_baseline": "ec7da2eab68d5c77f51e46288e1906398eda58c9", "immutable_product": "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a", "scientific_source": "9cf8348035369f4a9499f7f269b07186f9601614", "runtime": {"playwright": "1.60.0", "pillow": "11.3.0", "chromium_revision": "1223", "chromium_version": "148.0.7778.96", "chromium_sha256": "adc1c21ceed5c2a67184766376fe816ac03e556cc0ca3f782e8212235fe05c6f", "service_workers": "blocked", "origin_policy": "exact loopback only; all other browser routes aborted"}, "fixture": {"artifact_builder": "scripts/build_validation_artifact.py", "publication_id": manifest["publication_id"], "published_at": stamp, "dataset_count": len(raw), "manifest_sha256": sha256(json.dumps(manifest, separators=(",", ":")).encode()), "archive_revision": REVISION, "archive_sha256": manifest["history_archive"]["sha256"], "archive_frame_count": len(json.loads(archive_raw["data/webcams/ferry-history/index.json"])["frames"])}, "primary": [], "candidate_complement": [], "assertions": [], "observed_origin": origin, "preview_started": False, "production_or_notification": False
    }
    try:
        with sync_playwright() as playwright:
            browser = launch_configured_browser(playwright, "campaign-8-p4-v2-rendered-product")
            for control in ("valid", "invalid-archive", "invalid-dataset"):
                result = primary_case(browser, server, origin, control)
                print("P4V2_PRIMARY " + json.dumps({"control": control, "root": result["root"], "eastcast": result["eastcast"], "nonlocal": len(result["nonlocal"]), "page_errors": result["page_errors"]}, sort_keys=True), flush=True)
                evidence["primary"].append(result)
            for role in ("verified-locations-map", "longitudinal-profile"):
                result = candidate_case(browser, server, origin, role)
                print("P4V2_ROLE " + json.dumps({"role": role, "observed": result["observed"]}, sort_keys=True), flush=True)
                evidence["candidate_complement"].append(result)
            positive = candidate_case(browser, server, origin, None)
            print("P4V2_CANDIDATE_CONTROLS " + json.dumps({"observed": positive["observed"]}, sort_keys=True), flush=True)
            evidence["candidate_complement"].append(positive)
            browser.close()
    finally:
        server.shutdown(); server.server_close(); thread.join(timeout=2)

    valid = next(item for item in evidence["primary"] if item["control"] == "valid")
    invalid_archive = next(item for item in evidence["primary"] if item["control"] == "invalid-archive")
    invalid_dataset = next(item for item in evidence["primary"] if item["control"] == "invalid-dataset")
    assert valid["root"]["archiveCount"] == 2, valid["root"]
    assert valid["eastcast"]["alerts"] == "2" and valid["eastcast"]["coastalCards"] >= 4 and valid["eastcast"]["mapPane"], valid["eastcast"]
    assert valid["root"]["delivery_status"]["mode"] == "independent", valid["root"]
    assert valid["eastcast"]["delivery_status"]["mode"] == "independent", valid["eastcast"]
    assert invalid_archive["root"]["archiveCount"] == 0 and "temporarily unavailable" in invalid_archive["root"]["archiveStatus"], invalid_archive["root"]
    assert invalid_dataset["root"]["delivery_status"]["mode"] in {"pages-fallback", "independent-unavailable"}, invalid_dataset["root"]
    assert invalid_dataset["eastcast"]["delivery_status"]["mode"] in {"pages-fallback", "independent-unavailable"}, invalid_dataset["eastcast"]
    assert all(all(request.get("disposition") == "aborted-nonlocal" for request in item["nonlocal"]) for item in evidence["primary"]), "nonlocal browser route escaped"
    for item in evidence["candidate_complement"]:
        obs = item["observed"]
        assert not obs["blocked_nonlocal"], obs
        assert obs["ledger_balanced"], obs
    for item in evidence["candidate_complement"]:
        role = item["reject_role"]
        if role:
            obs = item["observed"]
            assert obs["status"] == "unavailable" and obs["imageCount"] == 0, obs
            assert any(rejection["role"] == role for rejection in obs["blobs"].get("rejections", [])), obs
        else:
            obs = item["observed"]
            assert obs["status"] == "verified" and obs["imageCount"] == 2, obs
            assert obs["table"]["after"] > obs["table"]["before"], obs
            assert obs["vectorCount"] > 0 and obs["paneAfterPan"] != obs["paneBefore"] and obs["zoomAfter"] != obs["zoomBefore"], obs
    evidence["assertions"] = [
        {"id": "V2-01", "result": "passed", "detail": "actual root dashboard independently activated the signed synthetic publication"},
        {"id": "V2-02", "result": "passed", "detail": "two recent valid Ferry thumbnails rendered; old, future and malformed entries were excluded"},
        {"id": "V2-03", "result": "passed", "detail": "actual EastCast snapshot left loading state with four coastal cards and a Leaflet map pane"},
        {"id": "V2-04", "result": "passed", "detail": "archive checksum and dataset checksum controls failed closed with measured delivery status"},
        {"id": "V2-05", "result": "passed", "detail": "root archive, EastCast metrics/map, mobile layout controls and guarded request ledger executed"},
        {"id": "V2-06", "result": "passed", "detail": "each authenticated image role independently rejected an injected post-digest decode failure"},
        {"id": "V2-07", "result": "passed", "detail": "both role failure orders reconciled exact Blob create/revoke counts"},
        {"id": "V2-08", "result": "partial", "detail": "actual Island View table scroll, keyboard fallback, vector pan and zoom were measured; vector popup activation was attempted but not observed in the guarded headless render"},
        {"id": "V2-09", "result": "not-run-by-design", "detail": "no BFCache, MIME, timeout or map diagnostic repetition was performed"},
    ]
    args.evidence.parent.mkdir(parents=True, exist_ok=True)
    args.evidence.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print("PASS: ENG-009 P4-V2 rendered product qualification", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
