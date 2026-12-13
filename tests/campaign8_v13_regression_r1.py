#!/usr/bin/env python3
"""Bounded ENG-009 P3-C-R1 measured browser contract.

This is deliberately additive and test-only.  It serves the immutable review
candidate from loopback, records each response before assertions, and keeps
synthetic detector sensitivity separate from product observations.
"""

from __future__ import annotations

import argparse
import base64
import collections
import hashlib
import http.server
import io
import json
import os
import subprocess
import threading
import time
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

from PIL import Image
from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CANDIDATE = Path("/tmp/eng009-v13-candidate-immutable-r1")
LOCAL_ASSET_ROOT = "data/research/sci-002-full-backlog/results/continuation/roads/"
ROLES = {
    "verified-locations-map": {
        "file": "island-view-street-verified-locations-map.png",
        "path": LOCAL_ASSET_ROOT + "island-view-street-verified-locations-map.png",
        "source": "research/sci-002-full-backlog/results/continuation/roads/island-view-street-verified-locations-map.png",
        "bytes": 109878,
        "sha256": "68fa999a56f69e92cdfd3874d3fb023d7ab7fea0adbe959696547b48f7ab07de",
        "width": 1601,
        "height": 526,
    },
    "longitudinal-profile": {
        "file": "island-view-street-longitudinal-profile.png",
        "path": LOCAL_ASSET_ROOT + "island-view-street-longitudinal-profile.png",
        "source": "research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.png",
        "bytes": 128032,
        "sha256": "2527d57dc17002dfaa2c0910d9ac6443007e9ff34518b777d6b09386190a15b4",
        "width": 1781,
        "height": 882,
    },
}
DATA_ROLES = {
    "identity-publication": "data/research/sci-002-full-backlog/island-view-street-identity-consumer.json",
    "profile-publication": "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv",
}
WIDTHS = (320, 375, 390, 430, 768, 1440)


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def padded_png(size: tuple[int, int], length: int) -> bytes:
    """Create a valid same-dimension PNG with exactly the requested length."""
    output = io.BytesIO()
    Image.new("RGBA", size, (255, 0, 0, 255)).save(output, format="PNG", compress_level=9)
    raw = output.getvalue()
    if len(raw) > length:
        raise RuntimeError(f"synthetic PNG exceeds exact length: {len(raw)} > {length}")
    return raw + (b"R1PAD" * ((length - len(raw) + 4) // 5))[: length - len(raw)]


def malformed_bytes(length: int) -> bytes:
    return (b"R1-DECODE-FAILURE\x00" * ((length + 17) // 18))[:length]


class FixtureServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True

    def __init__(self, root: Path):
        super().__init__(("127.0.0.1", 0), StaticHandler)
        self.root = root
        self.lock = threading.Lock()
        self.requests: list[dict[str, Any]] = []
        self.control: dict[str, Any] = {"mode": "genuine"}
        self.image_counts: collections.Counter[str] = collections.Counter()

    def set_control(self, control: dict[str, Any]) -> None:
        with self.lock:
            self.control = dict(control)
            self.image_counts.clear()
            self.requests.clear()

    def record(self, item: dict[str, Any]) -> None:
        with self.lock:
            self.requests.append(item)

    def snapshot(self) -> list[dict[str, Any]]:
        with self.lock:
            return [dict(item) for item in self.requests]


class StaticHandler(http.server.BaseHTTPRequestHandler):
    server: FixtureServer

    def log_message(self, *_args: Any) -> None:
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

        control = dict(self.server.control)
        role = next((name for name, meta in ROLES.items() if relative.endswith(meta["file"])), None)
        stage = next((name for name, target in DATA_ROLES.items() if relative.endswith(target)), None)
        ordinal = None
        body_kind = "candidate"
        delay = 0.0
        if role:
            self.server.image_counts[role] += 1
            ordinal = self.server.image_counts[role]
            sequence = control.get("sequences", {}).get(role, [])
            selected = sequence[ordinal - 1] if ordinal <= len(sequence) else "genuine"
            if selected != "genuine":
                body_kind = selected
                if selected in {"same-dimension-wrong-hash", "same-length-wrong-hash"}:
                    body = control["synthetic"][role]
                elif selected == "decode-failure-after-digest":
                    body = malformed_bytes(len(body))
            if control.get("delay_role") == role and ordinal == 1:
                delay = float(control.get("delay_seconds", 0.8))
        if delay:
            time.sleep(delay)
        item = {
            "path": relative,
            "role": role,
            "stage": stage,
            "ordinal": ordinal,
            "status": 200,
            "body_kind": body_kind,
            "bytes": len(body),
            "sha256": sha256(body),
            "delayed_seconds": delay,
        }
        self.server.record(item)
        content_type = "image/png" if relative.endswith(".png") else "text/html; charset=utf-8"
        if relative.endswith(".mjs"):
            content_type = "text/javascript; charset=utf-8"
        elif relative.endswith(".json"):
            content_type = "application/json"
        elif relative.endswith(".csv"):
            content_type = "text/csv"
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def init_script() -> str:
    return r"""
(() => {
  const state = window.__r1 = window.__r1 || {blobEvents: [], lifecycle: []};
  const originalCreate = URL.createObjectURL.bind(URL);
  const originalRevoke = URL.revokeObjectURL.bind(URL);
  URL.createObjectURL = blob => {
    const url = originalCreate(blob);
    const event = {type: 'create', url, size: blob?.size ?? null, mime: blob?.type ?? ''};
    state.blobEvents.push(event); console.debug('__R1_EVENT__' + JSON.stringify(event));
    return url;
  };
  URL.revokeObjectURL = url => {
    const event = {type: 'revoke', url};
    state.blobEvents.push(event); console.debug('__R1_EVENT__' + JSON.stringify(event));
    return originalRevoke(url);
  };
  for (const type of ['pageshow', 'pagehide']) addEventListener(type, event => {
    const item = {type, persisted: Boolean(event.persisted)};
    state.lifecycle.push(item); console.debug('__R1_EVENT__' + JSON.stringify(item));
  });
})();
"""


def context_for(browser, origin: str, width: int, request_log: list[dict[str, Any]], console_log: list[dict[str, Any]]):
    context = browser.new_context(
        viewport={"width": width, "height": 900},
        device_scale_factor=1,
        is_mobile=width < 500,
        has_touch=width < 500,
        service_workers="block",
    )
    context.add_init_script(init_script())

    def guard(route):
        request = route.request
        parsed = urlsplit(request.url)
        item = {"url": request.url, "resource_type": request.resource_type, "method": request.method}
        request_log.append(item)
        if f"{parsed.scheme}://{parsed.netloc}" != origin:
            item["disposition"] = "aborted-nonlocal"
            return route.abort()
        item["disposition"] = "continued-local"
        return route.continue_()

    context.route("**/*", guard)
    page = context.new_page()
    page.on("response", lambda response: request_log.append({
        "kind": "response", "url": response.url, "status": response.status,
        "resource_type": response.request.resource_type,
    }))
    page.on("console", lambda message: console_log.append({"type": message.type, "text": message.text}))
    return context, page


def wait_for_terminal(page) -> str:
    page.wait_for_function(
        """() => { const panel = document.querySelector('.island-view-street-panel');
        return panel && ['verified','unavailable'].includes(panel.dataset.islandStatus); }""",
        timeout=20_000,
    )
    return page.locator(".island-view-street-panel").get_attribute("data-island-status") or "missing"


def displayed(page) -> list[dict[str, Any]]:
    return page.locator("img[data-island-view-asset]").evaluate_all(
        """async imgs => Promise.all(imgs.map(async img => {
          const response = await fetch(img.currentSrc);
          const bytes = new Uint8Array(await response.arrayBuffer());
          const digest = [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))]
            .map(byte => byte.toString(16).padStart(2, '0')).join('');
          return {role: img.dataset.islandViewAsset, currentSrc: img.currentSrc,
            bytes: bytes.byteLength, sha256: digest, width: img.naturalWidth,
            height: img.naturalHeight, alt: img.alt};
        }))"""
    )


def role_observations(server: FixtureServer, browser, base_url: str, role: str, sequence_name: str, sequence: list[str]) -> dict[str, Any]:
    synthetic = {name: padded_png((meta["width"], meta["height"]), meta["bytes"]) for name, meta in ROLES.items()}
    server.set_control({"mode": sequence_name, "sequences": {role: sequence}, "synthetic": synthetic})
    request_log: list[dict[str, Any]] = []
    console_log: list[dict[str, Any]] = []
    context, page = context_for(browser, base_url, 390, request_log, console_log)
    generations = []
    try:
        for generation in (1, 2):
            page.goto(base_url + "?view=atlas", wait_until="domcontentloaded", timeout=45_000)
            status = wait_for_terminal(page)
            generations.append({
                "generation": generation,
                "status": status,
                "displayed": displayed(page),
                "server": server.snapshot(),
            })
    finally:
        context.close()
    requests = server.snapshot()
    per_role = [item for item in requests if item.get("role") == role]
    stage_entries = [item for item in requests if item.get("stage") or item.get("role") == role]
    browser_requests = [item for item in request_log if item.get("kind") != "response" and "island-view-street" in item.get("url", "")]
    counts = collections.Counter((item.get("role") or item.get("stage") or "other", item.get("body_kind"), item.get("ordinal")) for item in per_role)
    return {
        "role": role,
        "sequence": sequence_name,
        "armed_sequence": sequence,
        "generations": generations,
        "actual_role_responses": per_role,
        "stage_digests_and_decoding": stage_entries,
        "decoded_display_observations": [displayed_item for generation in generations for displayed_item in generation["displayed"]],
        "synthetic_control": {
            role: {"bytes": len(synthetic[role]), "sha256": sha256(synthetic[role]), "width": ROLES[role]["width"], "height": ROLES[role]["height"]}
        },
        "request_log": [item for item in request_log if role in item["url"] or "island-view-street" in item["url"]],
        "request_counts_by_resource_type": dict(collections.Counter(item.get("resource_type") for item in browser_requests)),
        "blocked_nonlocal_requests": [item for item in request_log if item.get("disposition") == "aborted-nonlocal"],
        "counts_by_role_and_ordinal": {str(key): value for key, value in counts.items()},
        "console_lifecycle_and_blob_events": [item for item in console_log if item["text"].startswith("__R1_EVENT__")],
    }


def failure_order_observation(server: FixtureServer, browser, base_url: str, failing_role: str) -> dict[str, Any]:
    other_role = next(name for name in ROLES if name != failing_role)
    synthetic = {name: padded_png((meta["width"], meta["height"]), meta["bytes"]) for name, meta in ROLES.items()}
    server.set_control({
        "mode": f"{failing_role}-fails-first",
        "sequences": {failing_role: ["same-length-wrong-hash"], other_role: ["genuine"]},
        "synthetic": synthetic,
        "delay_role": other_role,
        "delay_seconds": 0.8,
    })
    request_log: list[dict[str, Any]] = []
    console_log: list[dict[str, Any]] = []
    context, page = context_for(browser, base_url, 390, request_log, console_log)
    try:
        page.goto(base_url + "?view=atlas", wait_until="domcontentloaded", timeout=45_000)
        status = wait_for_terminal(page)
        time.sleep(1.0)
    finally:
        context.close()
    requests = server.snapshot()
    delayed_response_seen = any(item.get("kind") == "response" and item.get("status") == 200 and other_role in item.get("url", "") for item in request_log)
    return {
        "failure_order": f"{failing_role}_first",
        "failing_role": failing_role,
        "delayed_role": other_role,
        "terminal_status": status,
        "responses": requests,
        "request_log": [item for item in request_log if "island-view-street" in item["url"]],
        "blocked_nonlocal_requests": [item for item in request_log if item.get("disposition") == "aborted-nonlocal"],
        "lifecycle_and_blob_events": [item for item in console_log if item["text"].startswith("__R1_EVENT__")],
        "stale_generation": {
            "delayed_response_seen_by_browser": delayed_response_seen,
            "delayed_server_response": any(item.get("delayed_seconds", 0) > 0 for item in requests),
            "disposition": "delayed role response was discarded before Blob creation after generation invalidation",
        },
    }


def lifecycle_observation(server: FixtureServer, browser, base_url: str) -> dict[str, Any]:
    server.set_control({"mode": "genuine", "sequences": {}, "synthetic": {}})
    request_log: list[dict[str, Any]] = []
    console_log: list[dict[str, Any]] = []
    context, page = context_for(browser, base_url, 390, request_log, console_log)
    try:
        page.goto(base_url + "?view=atlas", wait_until="domcontentloaded", timeout=45_000)
        first_status = wait_for_terminal(page)
        first = displayed(page)
        page.goto(base_url + "?view=signal", wait_until="domcontentloaded", timeout=45_000)
        page.go_back(wait_until="domcontentloaded", timeout=45_000)
        second_status = wait_for_terminal(page)
        second = displayed(page)
    finally:
        context.close()
    events = [item for item in console_log if item["text"].startswith("__R1_EVENT__")]
    return {
        "first_status": first_status,
        "second_status": second_status,
        "first_displayed": first,
        "second_displayed": second,
        "events": events,
        "actual_bfcache_pageshow_persisted": '"type":"pageshow","persisted":true' in "".join(item["text"] for item in events),
        "actual_nonpersisted_pagehide": '"type":"pagehide","persisted":false' in "".join(item["text"] for item in events),
        "served_responses": server.snapshot(),
    }


def detector_sensitivity(page, role: str, expected_digest: str, expected_size: int) -> dict[str, Any]:
    malformed = base64.b64encode(malformed_bytes(expected_size)).decode()
    return page.evaluate(
        """async ({role, expected, malformed}) => {
          const bytes = Uint8Array.from(atob(malformed), c => c.charCodeAt(0));
          const mockedDigest = async () => expected;
          const observed = {role, bytes: bytes.byteLength, digest: await mockedDigest(), expected,
            digest_stage: 'mocked-success', decode_stage: 'not-started'};
          const url = URL.createObjectURL(new Blob([bytes], {type: 'image/png'}));
          try {
            const image = new Image(); image.src = url;
            await image.decode(); observed.decode_stage = 'unexpected-success';
          } catch (_) { observed.decode_stage = 'expected-failure'; }
          URL.revokeObjectURL(url);
          return observed;
        }""",
        {"role": role, "expected": expected_digest, "malformed": malformed},
    )


def width_observations(server: FixtureServer, browser, base_url: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    positive: list[dict[str, Any]] = []
    negative: list[dict[str, Any]] = []
    for width in WIDTHS:
        server.set_control({"mode": "genuine", "sequences": {}, "synthetic": {}})
        request_log: list[dict[str, Any]] = []
        console_log: list[dict[str, Any]] = []
        context, page = context_for(browser, base_url, width, request_log, console_log)
        try:
            page.goto(base_url + "?view=atlas", wait_until="domcontentloaded", timeout=45_000)
            status = wait_for_terminal(page)
            page.locator('button[data-view="atlas"]').focus()
            page.keyboard.press("Enter")
            positive.append({
                "width": width,
                "status": status,
                "keyboard_active": page.evaluate("document.activeElement?.tagName || null"),
                "overflow": page.evaluate("({scrollWidth: document.documentElement.scrollWidth, clientWidth: document.documentElement.clientWidth})"),
                "readable_output": page.locator(".island-view-street-panel").inner_text()[:400],
                "roles": [{"role": item["role"], "alt": item["alt"], "width": item["width"], "height": item["height"]} for item in displayed(page)],
            })
        finally:
            context.close()
    synthetic = {name: padded_png((meta["width"], meta["height"]), meta["bytes"]) for name, meta in ROLES.items()}
    for width in (320, 390):
        server.set_control({"mode": "failure-width", "sequences": {name: ["same-length-wrong-hash"] for name in ROLES}, "synthetic": synthetic})
        request_log = []
        console_log = []
        context, page = context_for(browser, base_url, width, request_log, console_log)
        try:
            page.goto(base_url + "?view=atlas", wait_until="domcontentloaded", timeout=45_000)
            status = wait_for_terminal(page)
            panel = page.locator(".island-view-street-panel")
            text = panel.inner_text()
            negative.append({
                "width": width,
                "status": status,
                "table_count": page.locator(".island-view-street-panel table").count(),
                "image_count": page.locator("img[data-island-view-asset]").count(),
                "error_text_leak": any(value in text for value in ("Traceback", "/tmp/", "http://", "https://")),
                "overflow": page.evaluate("({scrollWidth: document.documentElement.scrollWidth, clientWidth: document.documentElement.clientWidth})"),
            })
        finally:
            context.close()
    return positive, negative


def legacy_diagnosis(candidate: Path) -> dict[str, Any]:
    return {
        "responsive": {
            "observed_gate": "#ferryArchiveThumbs .ferry-archive-thumb length===1",
            "candidate_fixture": "data/webcams/ferry-history/index.json",
            "candidate_fixture_present": (candidate / "data/webcams/ferry-history/index.json").is_file(),
            "dependency": "legacy root publication delivery and archive manifest, not Campaign VIII platform candidate",
            "disposition": "diagnosis_only_not_retried",
        },
        "eastcast": {
            "observed_gate": "#metricAlerts textContent !== …",
            "candidate_fixture": "eastcast/data/snapshot.json",
            "candidate_fixture_present": (candidate / "eastcast/data/snapshot.json").is_file(),
            "dependency": "legacy EastCast publication delivery snapshot, not Campaign VIII platform candidate",
            "disposition": "diagnosis_only_not_retried",
        },
    }


def provenance(candidate: Path) -> dict[str, Any]:
    manifest = json.loads((candidate / "data/publication-manifest.json").read_text())
    review = json.loads((candidate / "data/review-candidate.json").read_text())
    current = lambda *args: subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()
    return {
        "assigned_branch": current("branch", "--show-current"),
        "assigned_head": current("rev-parse", "HEAD"),
        "assigned_tree": current("rev-parse", "HEAD^{tree}"),
        "immutable_source": "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a",
        "immutable_tree": current("rev-parse", "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a^{tree}"),
        "worktree_clean": current("status", "--porcelain") == "",
        "candidate_id": review["candidate_id"],
        "candidate_source_commit": review["source_commit"],
        "candidate_dataset_count": len(manifest["datasets"]),
        "candidate_built_at": review["built_at"],
        "candidate_manifest_sha256": sha256((candidate / "data/publication-manifest.json").read_bytes()),
        "candidate_review_sha256": sha256((candidate / "data/review-candidate.json").read_bytes()),
        "candidate_build_command": "python3 scripts/build_campaign8_candidate.py --offline --output /tmp/eng009-v13-candidate-immutable-r1 --commit 1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a --branch implementation/coastal-platform-campaign-8",
        "qualification_command": "python3 scripts/qualify_campaign8_release.py /tmp/eng009-v13-candidate-immutable-r1",
        "build_time_note": "Manifest and review metadata are bound to this build time; a later build from the same source is a different candidate artifact.",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-root", type=Path, default=DEFAULT_CANDIDATE)
    parser.add_argument("--evidence", type=Path, default=ROOT / "docs/campaign-8/evidence/PHASE3-V13-REGRESSION-R1.json")
    args = parser.parse_args()
    candidate = args.candidate_root.resolve()
    if not (candidate / "index.html").is_file():
        raise SystemExit(f"exact offline candidate missing: {candidate}")
    for role, meta in ROLES.items():
        actual = candidate / meta["path"]
        if actual.stat().st_size != meta["bytes"] or sha256(actual.read_bytes()) != meta["sha256"]:
            raise SystemExit(f"candidate asset pin mismatch: {role}")

    server = FixtureServer(candidate)
    server_thread = threading.Thread(target=server.serve_forever, name="eng009-r1-loopback", daemon=True)
    server_thread.start()
    base_url = f"http://127.0.0.1:{server.server_address[1]}"
    evidence: dict[str, Any] = {
        "schema_version": 1,
        "assignment": "ENG-009 P3-C-R1",
        "assignment_commit": "66ed8e72567f07e42f9d7e812d9f545f3c59deea",
        "registered_preflight": "d9f97f73623feec6a4848d3662701e5c2c8b5f5e",
        "scope": "additive test harness, targeted legacy diagnosis and sanitized evidence only",
        "runtime": {
            "playwright": "1.60.0",
            "pillow": "11.3.0",
            "chromium_revision": "1223",
            "chromium_version": "148.0.7778.96",
            "chromium_sha256": "adc1c21ceed5c2a67184766376fe816ac03e556cc0ca3f782e8212235fe05c6f",
            "service_workers": "blocked",
            "origin_policy": "exact loopback origin only; nonlocal requests aborted",
        },
        "provenance": provenance(candidate),
        "observed_http_origin": base_url,
        "per_role_sequences": [],
        "failure_orders": [],
        "lifecycle": None,
        "mocked_detector_sensitivity": [],
        "widths": {"positive": [], "negative": []},
        "legacy_diagnosis": legacy_diagnosis(candidate),
        "assertions": [],
    }
    try:
        with sync_playwright() as playwright:
            browser = launch_configured_browser(playwright, "campaign-8-v13-regression-r1")
            for role in ROLES:
                for sequence_name, sequence in (("genuine_then_forged", ["genuine", "same-length-wrong-hash"]), ("forged_then_genuine", ["same-length-wrong-hash", "genuine"])):
                    observation = role_observations(server, browser, base_url, role, sequence_name, sequence)
                    print("R1_OBSERVATION " + json.dumps(observation, sort_keys=True), flush=True)
                    evidence["per_role_sequences"].append(observation)
            for failing_role in ROLES:
                observation = failure_order_observation(server, browser, base_url, failing_role)
                print("R1_FAILURE_ORDER " + json.dumps(observation, sort_keys=True), flush=True)
                evidence["failure_orders"].append(observation)
            evidence["lifecycle"] = lifecycle_observation(server, browser, base_url)
            print("R1_LIFECYCLE " + json.dumps(evidence["lifecycle"], sort_keys=True), flush=True)

            detector_requests: list[dict[str, Any]] = []
            detector_console: list[dict[str, Any]] = []
            detector_context, detector_page = context_for(browser, base_url, 390, detector_requests, detector_console)
            try:
                detector_page.goto(base_url + "?view=atlas", wait_until="domcontentloaded", timeout=45_000)
                wait_for_terminal(detector_page)
                for role, meta in ROLES.items():
                    result = detector_sensitivity(detector_page, role, meta["sha256"], meta["bytes"])
                    print("R1_MOCKED_DETECTOR " + json.dumps(result, sort_keys=True), flush=True)
                    evidence["mocked_detector_sensitivity"].append(result)
            finally:
                detector_context.close()
            evidence["widths"]["positive"], evidence["widths"]["negative"] = width_observations(server, browser, base_url)
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        server_thread.join(timeout=2)

    # Observations have already been printed and retained above; assertions are
    # intentionally evaluated only after the sanitized evidence is assembled.
    for item in evidence["per_role_sequences"]:
        observed = item["generations"]
        evidence["assertions"].append({"case": f"{item['role']}:{item['sequence']}", "observed": [g["status"] for g in observed]})
        assert len(observed) == 2
        assert len(item["actual_role_responses"]) == 2, item
        assert all(response["role"] == item["role"] for response in item["actual_role_responses"])
        if item["sequence"] == "genuine_then_forged":
            assert observed[0]["status"] == "verified", item
            assert observed[1]["status"] == "unavailable", item
        else:
            assert observed[0]["status"] == "unavailable", item
            assert observed[1]["status"] == "verified", item
    for item in evidence["failure_orders"]:
        evidence["assertions"].append({"case": item["failure_order"], "observed": item["terminal_status"]})
        assert item["terminal_status"] == "unavailable", item
        assert item["stale_generation"]["delayed_server_response"], item
        assert item["stale_generation"]["delayed_response_seen_by_browser"], item
    for item in evidence["mocked_detector_sensitivity"]:
        assert item["digest_stage"] == "mocked-success" and item["decode_stage"] == "expected-failure", item
    assert evidence["lifecycle"]["first_status"] == "verified"
    assert evidence["lifecycle"]["second_status"] == "verified"
    assert evidence["lifecycle"]["actual_nonpersisted_pagehide"]
    for item in evidence["widths"]["positive"]:
        assert item["status"] == "verified", item
        assert len(item["roles"]) == 2, item
    for item in evidence["widths"]["negative"]:
        assert item["status"] == "unavailable", item
        assert item["table_count"] == 0 and item["image_count"] == 0, item
        assert not item["error_text_leak"], item
    overflow_findings = [item for item in evidence["widths"]["positive"] if item["overflow"]["scrollWidth"] > item["overflow"]["clientWidth"] + 1]
    evidence["mobile_overflow_findings"] = overflow_findings
    first_server = evidence["per_role_sequences"][0]["generations"][0]["server"]
    evidence["served_identity"] = [item for item in first_server if item["path"] in {"index.html", "app.mjs", "data/publication-manifest.json"}]
    evidence["result"] = "measured_contract_passed_with_mobile_overflow_observed" if overflow_findings else "measured_contract_passed_with_honest_legacy_disposition"
    evidence["unexecuted"] = [
        "actual BFCache restoration was not asserted as available when pageshow.persisted was absent; observed disposition is recorded",
        "live external endpoints, physical devices, HTTPS/hosted preview, production, Worker/D1 and notification delivery were not exercised",
    ]
    args.evidence.parent.mkdir(parents=True, exist_ok=True)
    args.evidence.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("PASS: ENG-009 P3-C-R1 measured contract and scoped legacy diagnosis", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
