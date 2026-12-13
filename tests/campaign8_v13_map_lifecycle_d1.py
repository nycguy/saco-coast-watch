#!/usr/bin/env python3
"""ENG-009 P3-C-MAP-D1 local vector-map lifecycle diagnosis.

This is a test-only diagnostic.  It serves the immutable candidate from a
loopback origin, blocks service workers and non-local requests, and observes
the first-party Leaflet lifecycle without changing product source or timing.
The controlled arm adds only a page-level observer which deliberately removes
the newly-created map before the app's existing delayed callback; it is kept
separate from the naturally occurring sequence.
"""

from __future__ import annotations

import argparse
import hashlib
import http.server
import json
import subprocess
import threading
import time
from pathlib import Path
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CANDIDATE = Path("/tmp/eng009-v13-candidate-r2")
WIDTH = 390
SCHEDULES = {"immediate": 0, "bounded-40ms-data": 40}


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


class D1Server(http.server.ThreadingHTTPServer):
    allow_reuse_address = True

    def __init__(self, root: Path):
        super().__init__(("127.0.0.1", 0), D1Handler)
        self.root = root
        self.lock = threading.Lock()
        self.delay_ms = 0
        self.responses: list[dict] = []

    def set_delay(self, delay_ms: int) -> None:
        with self.lock:
            self.delay_ms = delay_ms
            self.responses.clear()

    def get_delay(self) -> int:
        with self.lock:
            return self.delay_ms

    def record(self, item: dict) -> None:
        with self.lock:
            self.responses.append(item)

    def snapshot(self) -> list[dict]:
        with self.lock:
            return [dict(item) for item in self.responses]


class D1Handler(http.server.BaseHTTPRequestHandler):
    server: D1Server

    def log_message(self, *_args) -> None:
        return

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlsplit(self.path)
        relative = unquote(parsed.path.lstrip("/")) or "index.html"
        path = (self.server.root / relative).resolve()
        if self.server.root not in path.parents and path != self.server.root:
            self.send_error(403)
            return
        try:
            body = path.read_bytes()
        except OSError:
            self.send_error(404)
            return
        if relative.startswith("data/"):
            delay_ms = self.server.get_delay()
            if delay_ms:
                time.sleep(delay_ms / 1000)
        if relative.endswith(".css"):
            content_type = "text/css"
        elif relative.endswith((".mjs", ".js")):
            content_type = "text/javascript"
        elif relative.endswith(".json"):
            content_type = "application/json"
        elif relative.endswith(".geojson"):
            content_type = "application/geo+json"
        elif relative.endswith(".png"):
            content_type = "image/png"
        elif relative.endswith(".webmanifest"):
            content_type = "application/manifest+json"
        else:
            content_type = "text/html; charset=utf-8"
        self.server.record({"path": relative, "status": 200, "content_type": content_type, "bytes": len(body), "sha256": digest(body), "delay_ms": self.server.get_delay() if relative.startswith("data/") else 0})
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def init_script() -> str:
    return r"""
(() => {
  const start = performance.now();
  const safeStack = () => { try { return new Error().stack || ''; } catch (_) { return ''; } };
  const d = window.__d1 = {
    started_at_ms: start, instrumented: false, events: [], errors: [], maps: [],
    timers: [], rafs: [], mutations: [], controlled: []
  };
  const stamp = () => Number((performance.now() - start).toFixed(3));
  const push = (kind, payload = {}) => d.events.push({kind, at_ms: stamp(), ...payload});
  addEventListener('error', event => {
    d.errors.push({kind: 'error', at_ms: stamp(), message: String(event.message || ''), stack: String(event.error?.stack || ''), filename: String(event.filename || ''), line: event.lineno || 0, column: event.colno || 0});
  });
  addEventListener('unhandledrejection', event => {
    d.errors.push({kind: 'unhandledrejection', at_ms: stamp(), message: String(event.reason?.message || event.reason || ''), stack: String(event.reason?.stack || '')});
  });
  const originalSetTimeout = window.setTimeout.bind(window);
  window.setTimeout = (callback, delay, ...args) => {
    if (typeof callback !== 'function') return originalSetTimeout(callback, delay, ...args);
    const token = d.timers.length + 1;
    const item = {token, delay_ms: Number(delay) || 0, scheduled_at_ms: stamp(), schedule_stack: safeStack()};
    d.timers.push(item);
    return originalSetTimeout(() => {
      item.executed_at_ms = stamp();
      item.execute_stack = safeStack();
      push('timer-execute', {token, delay_ms: item.delay_ms});
      return callback(...args);
    }, delay, ...args);
  };
  const originalRaf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = callback => {
    const token = d.rafs.length + 1;
    const item = {token, scheduled_at_ms: stamp(), schedule_stack: safeStack()};
    d.rafs.push(item);
    return originalRaf(timestamp => {
      item.executed_at_ms = stamp();
      push('raf-execute', {token});
      return callback(timestamp);
    });
  };
  const mo = new MutationObserver(records => {
    for (const record of records) {
      const nodes = [...record.addedNodes, ...record.removedNodes].filter(node => node.nodeType === 1);
      for (const node of nodes) {
        if (node.id === 'atlasMap' || node.querySelector?.('#atlasMap')) {
          d.mutations.push({at_ms: stamp(), type: record.type, target: record.target?.id || record.target?.className || record.target?.tagName || '', added: [...record.addedNodes].some(n => n.id === 'atlasMap' || n.querySelector?.('#atlasMap')), removed: [...record.removedNodes].some(n => n.id === 'atlasMap' || n.querySelector?.('#atlasMap')), atlas_class: document.querySelector('#atlasMap')?.className || null});
        }
      }
    }
  });
  addEventListener('DOMContentLoaded', () => mo.observe(document.body, {subtree: true, childList: true, attributes: true, attributeFilter: ['class']}));

  d.install = () => {
    if (d.instrumented || !window.L?.map) return false;
    d.instrumented = true;
    const originalMap = window.L.map;
    window.L.map = function(...args) {
      const map = originalMap.apply(this, args);
      const map_id = d.maps.length + 1;
      const container_id = typeof args[0] === 'string' ? args[0] : args[0]?.id || null;
      const container = typeof args[0] === 'string' ? document.getElementById(args[0]) : args[0];
      const item = {map_id, container_id, created_at_ms: stamp(), created_stack: safeStack(), container_connected_at_create: Boolean(container?.isConnected), removed: false, invalidations: []};
      d.maps.push(item);
      push('map-create', {map_id, container_id});
      const originalRemove = map.remove;
      map.remove = function(...removeArgs) {
        item.removed = true;
        item.removed_at_ms = stamp();
        item.remove_stack = safeStack();
        push('map-remove', {map_id, container_connected: Boolean(container?.isConnected)});
        return originalRemove.apply(this, removeArgs);
      };
      const originalInvalidate = map.invalidateSize;
      map.invalidateSize = function(...invalidateArgs) {
        const observation = {map_id, at_ms: stamp(), container_connected: Boolean(container?.isConnected), removed: item.removed, invalidate_stack: safeStack()};
        item.invalidations.push(observation);
        push('map-invalidate', {map_id, container_connected: observation.container_connected, removed: observation.removed});
        return originalInvalidate.apply(this, invalidateArgs);
      };
      return map;
    };
    push('instrumentation-installed', {leaflet_version: window.L.version || null});
    return true;
  };
})();
"""


def make_context(browser, origin: str, width: int, instrumented: bool, request_log: list[dict], page_errors: list[str]) -> tuple:
    context = browser.new_context(viewport={"width": width, "height": 900}, device_scale_factor=1, is_mobile=True, has_touch=True, service_workers="block")
    context.add_init_script(init_script())

    def guard(route):
        request = route.request
        parsed = urlsplit(request.url)
        local = f"{parsed.scheme}://{parsed.netloc}" == origin
        item = {"url": request.url, "path": parsed.path, "method": request.method, "resource_type": request.resource_type, "disposition": "continued-local" if local else "aborted-nonlocal"}
        request_log.append(item)
        return route.continue_() if local else route.abort()

    context.route("**/*", guard)
    page = context.new_page()
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    if instrumented:
        page.on("console", lambda message: page_errors.append(f"console:{message.type}:{message.text}") if message.type == "error" else None)
    return context, page


def wait_for_map(page) -> None:
    try:
        page.locator("#atlasMap.leaflet-container").wait_for(state="visible", timeout=15_000)
    except Exception as error:
        diagnostic = page.evaluate("""() => ({url:location.href, body:document.body.innerText.slice(0,800), map:document.querySelector('#atlasMap')?.outerHTML.slice(0,500) || null, leaflet:Boolean(window.L), errors:window.__d1?.errors || []})""")
        raise RuntimeError(json.dumps({"wait_for_map": diagnostic, "error": str(error)}, sort_keys=True)) from error
    try:
        page.wait_for_function("() => document.querySelectorAll('#atlasMap .leaflet-pane').length > 0", timeout=10_000)
    except Exception as error:
        diagnostic = page.evaluate("""() => ({map:document.querySelector('#atlasMap')?.outerHTML.slice(0,1000) || null, errors:window.__d1?.errors || [], body:document.body.innerText.slice(0,600)})""")
        raise RuntimeError(json.dumps({"map_panes": diagnostic, "error": str(error)}, sort_keys=True)) from error


def map_state(page) -> dict:
    return page.evaluate(
        """() => {
          const map = document.querySelector('#atlasMap');
          const root = map?.getBoundingClientRect();
          const paths = [...document.querySelectorAll('#atlasMap path.leaflet-interactive')];
          const markers = [...document.querySelectorAll('#atlasMap .leaflet-marker-icon, #atlasMap .leaflet-marker-shadow')];
          return {present:Boolean(map), connected:Boolean(map?.isConnected), visible:Boolean(map && getComputedStyle(map).display !== 'none' && getComputedStyle(map).visibility !== 'hidden' && root?.width > 0 && root?.height > 0), className:map?.className || null, paneCount:document.querySelectorAll('#atlasMap .leaflet-pane').length, overlaySvgCount:document.querySelectorAll('#atlasMap .leaflet-overlay-pane svg').length, interactivePathCount:paths.length, markerCount:markers.length, textFallback:Boolean(document.querySelector('.map-fallback')), mapRect:root ? {width:+root.width.toFixed(2),height:+root.height.toFixed(2)} : null};
        }"""
    )


def snapshot(page, label: str) -> dict:
    return {"label": label, "at_ms": page.evaluate("performance.now()"), "map": map_state(page)}


def install_controlled_intercept(page) -> None:
    page.evaluate(
        """() => {
          const d = window.__d1;
          const originalMap = window.L.map;
          let fired = false;
          window.L.map = function(...args) {
            const map = originalMap.apply(this, args);
            if (!fired) {
              fired = true;
              queueMicrotask(() => {
                window.L.map = originalMap;
                d.controlled.push({event:'map-created-intercepted', at_ms:Number(performance.now().toFixed(3)), map_id:d.maps.at(-1)?.map_id || null, containerConnected:Boolean(document.querySelector('#atlasMap')?.isConnected)});
                document.querySelector('[data-action="toggle-map"]')?.click();
                d.controlled.push({event:'fallback-click-dispatched', at_ms:Number(performance.now().toFixed(3))});
              });
            }
            return map;
          };
          d.controlled.push({event:'intercept-installed', at_ms:Number(performance.now().toFixed(3)), method:'L.map microtask after constructor'});
        }"""
    )


def run_sequence(server: D1Server, browser, base_url: str, schedule: str, instrumented: bool) -> dict:
    server.set_delay(SCHEDULES[schedule])
    request_log: list[dict] = []
    page_errors: list[str] = []
    context, page = make_context(browser, base_url, WIDTH, instrumented, request_log, page_errors)
    observations: list[dict] = []
    try:
        page.goto(base_url + "#signal", wait_until="domcontentloaded", timeout=45_000)
        page.wait_for_function("() => document.querySelector('#publicationStatus')?.textContent?.trim() && document.querySelector('button[data-view=atlas]')", timeout=30_000)
        if instrumented:
            assert page.evaluate("window.__d1.install()") is True
        observations.append(snapshot(page, "signal-stable-control"))

        # Natural first-party startup, then one realistic layer toggle.
        page.locator('button[data-view="atlas"]').click()
        wait_for_map(page)
        observations.append(snapshot(page, "natural-atlas-startup"))
        page.locator('[data-layer="grid"]').click()
        wait_for_map(page)
        observations.append(snapshot(page, "natural-layer-toggle-recovery"))

        # Ordinary explicit fallback/restoration, independent of the controlled arm.
        page.locator('[data-action="toggle-map"]').click()
        page.locator('.map-fallback').wait_for(state="visible", timeout=5_000)
        observations.append(snapshot(page, "natural-explicit-fallback"))
        page.locator('[data-action="toggle-map"]').click()
        wait_for_map(page)
        observations.append(snapshot(page, "natural-explicit-restoration"))

        # Verification rerender is a normal same-view navigation, not a test-only DOM replacement.
        page.locator('button[data-view="atlas"]').click()
        wait_for_map(page)
        observations.append(snapshot(page, "natural-verification-rerender"))

        # Controlled arm: a page observer clicks fallback as soon as the new map
        # receives Leaflet's class, before the existing 60 ms callback can run.
        page.locator('[data-action="toggle-map"]').click()
        page.locator('.map-fallback').wait_for(state="visible", timeout=5_000)
        page.locator('[data-action="toggle-map"]').click()
        wait_for_map(page)
        install_controlled_intercept(page)
        page.locator('[data-layer="grid"]').click()
        page.locator('.map-fallback').wait_for(state="visible", timeout=5_000)
        observations.append(snapshot(page, "controlled-removal-before-callback"))
        page.locator('[data-action="toggle-map"]').click()
        wait_for_map(page)
        observations.append(snapshot(page, "controlled-recovery"))
        page.wait_for_timeout(140)

        state = page.evaluate("""() => ({d:window.__d1, final:document.querySelector('#atlasMap')?.className || null, localMap:mapStateForD1()})""".replace("mapStateForD1()", "(() => { const m=document.querySelector('#atlasMap'); return {connected:Boolean(m?.isConnected), visible:Boolean(m && getComputedStyle(m).display !== 'none' && m.getBoundingClientRect().width > 0), paneCount:document.querySelectorAll('#atlasMap .leaflet-pane').length, interactivePathCount:document.querySelectorAll('#atlasMap path.leaflet-interactive').length}; })()"))
        diagnostics = state["d"]
        return {
            "schedule": schedule,
            "delay_ms": SCHEDULES[schedule],
            "instrumented": instrumented,
            "width": WIDTH,
            "observations": observations,
            "diagnostics": diagnostics,
            "final_state": state["localMap"],
            "requests": request_log,
            "server_responses": server.snapshot(),
            "page_errors": page_errors,
        }
    finally:
        context.close()


def provenance(candidate: Path) -> dict:
    git = lambda *args: subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()
    review = json.loads((candidate / "data/review-candidate.json").read_text())
    return {
        "branch": git("branch", "--show-current"),
        "baseline_head": git("rev-parse", "HEAD"),
        "baseline_tree": git("rev-parse", "HEAD^{tree}"),
        "immutable_source": "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a",
        "immutable_tree": git("rev-parse", "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a^{tree}"),
        "clean_before": git("status", "--porcelain") == "",
        "candidate_id": review["candidate_id"],
        "candidate_source_commit": review["source_commit"],
        "dataset_count": 99,
        "manifest_sha256": digest((candidate / "data/publication-manifest.json").read_bytes()),
        "review_sha256": digest((candidate / "data/review-candidate.json").read_bytes()),
        "build_command": "python3 scripts/build_campaign8_candidate.py --offline --output /tmp/eng009-v13-candidate-r2 --commit 1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a --branch implementation/coastal-platform-campaign-8",
        "qualification_command": "python3 scripts/qualify_campaign8_release.py /tmp/eng009-v13-candidate-r2",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-root", type=Path, default=DEFAULT_CANDIDATE)
    parser.add_argument("--evidence", type=Path, default=ROOT / "docs/campaign-8/evidence/PHASE3-V13-ATLAS-LOCAL-LIFECYCLE-D1.json")
    args = parser.parse_args()
    candidate = args.candidate_root.resolve()
    assert (candidate / "index.html").is_file(), candidate
    server = D1Server(candidate)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_address[1]}"
    evidence = {
        "schema_version": 1,
        "assignment": "ENG-009 P3-C-MAP-D1",
        "assignment_commit": "f1cf66a0e4e289085feac5ae6d7ff4ff0f4758f5",
        "registered_preflight": "c62e47653c04a4252da905cc28ebd505cfc33990",
        "baseline": "df3e51ffe91365c5b4e004e38c70528a9afa80c9",
        "immutable_product": "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a",
        "research_source": "9cf8348035369f4a9499f7f269b07186f9601614",
        "runtime": {"playwright": "1.60.0", "pillow": "11.3.0", "chromium_revision": "1223", "chromium_version": "148.0.7778.96", "chromium_sha256": "adc1c21ceed5c2a67184766376fe816ac03e556cc0ca3f782e8212235fe05c6f", "service_workers": "blocked", "origin": base_url + " only"},
        "scope": {"width_css_px": WIDTH, "schedules": SCHEDULES, "matrix_repeated": False, "network": "loopback only", "product_changed": False},
        "provenance": provenance(candidate),
        "runs": [],
    }
    try:
        with sync_playwright() as playwright:
            browser = launch_configured_browser(playwright, "campaign-8-v13-atlas-local-lifecycle-d1")
            for schedule in SCHEDULES:
                for instrumented in (False, True):
                    run = run_sequence(server, browser, base_url, schedule, instrumented)
                    print("MAP_D1_RUN " + json.dumps({"schedule": schedule, "instrumented": instrumented, "observations": run["observations"], "final_state": run["final_state"], "page_errors": run["page_errors"]}, sort_keys=True), flush=True)
                    evidence["runs"].append(run)
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)

    # All measured observations are retained above before assertions.
    for run in evidence["runs"]:
        assert all(item["disposition"] == "continued-local" for item in run["requests"]), run["requests"]
        assert run["final_state"]["connected"] and run["final_state"]["visible"] and run["final_state"]["paneCount"] > 0 and run["final_state"]["interactivePathCount"] > 0, run["final_state"]
        assert any(item["label"] == "natural-explicit-fallback" and item["map"]["textFallback"] for item in run["observations"]), run["observations"]
        assert any(item["label"] == "natural-explicit-restoration" and item["map"]["visible"] for item in run["observations"]), run["observations"]
    instrumented_runs = [run for run in evidence["runs"] if run["instrumented"]]
    for run in instrumented_runs:
        assert run["diagnostics"]["instrumented"] is True
        assert any(item["event"] == "intercept-installed" for item in run["diagnostics"]["controlled"])
        assert any(item["event"] == "fallback-click-dispatched" for item in run["diagnostics"]["controlled"])
    evidence["analysis"] = {
        "natural_map_instances": {f"{run['schedule']}": len(run["diagnostics"]["maps"]) for run in instrumented_runs},
        "natural_detached_container_invalidations": {f"{run['schedule']}": [{"map_id": item["map_id"], "map_removed_before_callback": invalidation["removed"], "container_connected": invalidation["container_connected"], "map_created_at_ms": item["created_at_ms"], "map_removed_at_ms": item.get("removed_at_ms"), "invalidate_at_ms": invalidation["at_ms"], "created_stack": item["created_stack"], "remove_stack": item.get("remove_stack"), "invalidate_stack": invalidation["invalidate_stack"]} for item in run["diagnostics"]["maps"] for invalidation in item["invalidations"] if not invalidation["container_connected"]] for run in instrumented_runs},
        "errors": {f"{'instrumented' if run['instrumented'] else 'control'}-{run['schedule']}": run["diagnostics"]["errors"] + run["page_errors"] for run in evidence["runs"]},
        "interpretation": "The natural sequence is classified from map-instance timestamps, removal stacks, delayed-callback execution and connected local vector-pane measurements. The controlled arm is deliberately labeled and is not treated as proof of a naturally occurring defect.",
    }
    evidence["result"] = "confirmed_local_vector_map_lifecycle_diagnostic" if any(evidence["analysis"]["natural_detached_container_invalidations"].values()) else "no_natural_detached_container_invalidation_confirmed"
    evidence["limitations"] = [
        "A local loopback browser fixture is not production or physical-device evidence.",
        "The 40 ms arm delays only local data responses and preserves identical candidate bytes; it does not repeat the prior width/MIME matrix.",
        "The controlled removal-before-callback arm is a sensitivity control and cannot establish that the natural app sequence causes the same failure.",
        "No live map, route, external request, notification, account, service, preview or production path was used.",
    ]
    args.evidence.parent.mkdir(parents=True, exist_ok=True)
    args.evidence.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("PASS: ENG-009 P3-C-MAP-D1 local vector lifecycle diagnosis", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
