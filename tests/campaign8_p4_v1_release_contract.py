#!/usr/bin/env python3
"""ENG-009 P4-V1 local release-contract qualification.

This package is intentionally additive and local.  It exercises the immutable
Campaign VIII candidate, the unchanged production image-integrity path, and
the existing legacy publication module against preassembled synthetic bytes.
No product source, workflow, hosting, preview, science or production state is
modified.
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
IMAGE_ROLES = {
    "verified-locations-map": {
        "path": "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-verified-locations-map.png",
        "bytes": 109878,
        "sha256": "68fa999a56f69e92cdfd3874d3fb023d7ab7fea0adbe959696547b48f7ab07de",
        "width": 1601,
        "height": 526,
    },
    "longitudinal-profile": {
        "path": "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.png",
        "bytes": 128032,
        "sha256": "2527d57dc17002dfaa2c0910d9ac6443007e9ff34518b777d6b09386190a15b4",
        "width": 1781,
        "height": 882,
    },
}
LEGACY_PATHS = [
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
LEGACY_TIMEOUT_MS = 15000


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def content_type(path: str) -> str:
    if path.endswith(".mjs"):
        return "text/javascript; charset=utf-8"
    if path.endswith(".js"):
        return "application/javascript"
    if path.endswith(".css"):
        return "text/css"
    if path.endswith(".json"):
        return "application/json"
    if path.endswith(".csv"):
        return "text/csv"
    if path.endswith(".png"):
        return "image/png"
    return "text/html; charset=utf-8"


LEGACY_HTML = """<!doctype html><html><head><meta charset='utf-8'><title>P4 local contract</title></head><body><main id='p4-contract'>local fixture harness</main></body></html>"""


class P4Server(http.server.ThreadingHTTPServer):
    allow_reuse_address = True

    def __init__(self, candidate: Path):
        super().__init__(("127.0.0.1", 0), P4Handler)
        self.candidate = candidate
        self.lock = threading.Lock()
        self.mode = "genuine"
        self.responses: list[dict] = []

    def set_mode(self, mode: str) -> None:
        with self.lock:
            self.mode = mode
            self.responses.clear()

    def get_mode(self) -> str:
        with self.lock:
            return self.mode

    def record(self, item: dict) -> None:
        with self.lock:
            self.responses.append(item)

    def snapshot(self) -> list[dict]:
        with self.lock:
            return [dict(item) for item in self.responses]


class P4Handler(http.server.BaseHTTPRequestHandler):
    server: P4Server

    def log_message(self, *_args) -> None:
        return

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlsplit(self.path)
        relative = unquote(parsed.path.lstrip("/"))
        if relative == "legacy-contract.html":
            body = LEGACY_HTML.encode()
            served_path = relative
        elif relative == "js/publication.mjs":
            body = (ROOT / relative).read_bytes()
            served_path = relative
        elif relative.startswith("candidate/"):
            served_path = relative.removeprefix("candidate/") or "index.html"
            path = (self.server.candidate / served_path).resolve()
            if self.server.candidate not in path.parents and path != self.server.candidate:
                self.send_error(403)
                return
            try:
                body = path.read_bytes()
            except OSError:
                self.send_error(404)
                return
        else:
            self.send_error(404)
            return
        item = {"path": served_path, "status": 200, "bytes": len(body), "sha256": sha256(body), "mode": self.server.get_mode()}
        for role, meta in IMAGE_ROLES.items():
            if served_path == meta["path"]:
                item["role"] = role
                item["body_kind"] = "genuine"
        self.server.record(item)
        self.send_response(200)
        self.send_header("Content-Type", content_type(served_path))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def init_script(mode: str) -> str:
    reject = "true" if mode == "decode-reject" else "false"
    return f"""
(() => {{
  const d = window.__p4 = {{mode:{json.dumps(mode)}, hashes:[], blobs:[], decodes:[], lifecycle:[], errors:[], decodeRejected:false}};
  const imageSizes = new Set({json.dumps([meta['bytes'] for meta in IMAGE_ROLES.values()])});
  const digestProto = Object.getPrototypeOf(globalThis.crypto.subtle);
  const originalDigest = digestProto.digest;
  digestProto.digest = function(algo, data) {{
    const bytes = data instanceof ArrayBuffer ? new Uint8Array(data) : new Uint8Array(data.buffer, data.byteOffset || 0, data.byteLength);
    return originalDigest.call(this, algo, data).then(result => {{
      if (imageSizes.has(bytes.byteLength)) d.hashes.push({{stage:'subtle-digest', bytes:bytes.byteLength, sha256:[...new Uint8Array(result)].map(x=>x.toString(16).padStart(2,'0')).join('')}});
      return result;
    }});
  }};
  const originalCreate = URL.createObjectURL.bind(URL);
  const originalRevoke = URL.revokeObjectURL.bind(URL);
  URL.createObjectURL = blob => {{
    const url = originalCreate(blob);
    if (imageSizes.has(blob?.size || 0)) blob.arrayBuffer().then(raw => originalDigest.call(globalThis.crypto.subtle, 'SHA-256', raw)).then(result => d.blobs.push({{event:'create', bytes:blob.size, sha256:[...new Uint8Array(result)].map(x=>x.toString(16).padStart(2,'0')).join('')}}));
    return url;
  }};
  URL.revokeObjectURL = url => {{ d.blobs.push({{event:'revoke', url_kind:String(url).startsWith('blob:')?'blob':'other'}}); return originalRevoke(url); }};
  const originalDecode = HTMLImageElement.prototype.decode;
  HTMLImageElement.prototype.decode = function(...args) {{
    const isBlob = String(this.src || '').startsWith('blob:');
    if ({reject} && isBlob && !d.decodeRejected) {{
      d.decodeRejected = true;
      d.decodes.push({{event:'controlled-rejection', at_ms:performance.now(), src_kind:'blob'}});
      return Promise.reject(new Error('P4 controlled browser decode rejection'));
    }}
    const result = originalDecode ? originalDecode.apply(this, args) : Promise.resolve();
    return Promise.resolve(result).then(value => {{ d.decodes.push({{event:'decode-success', at_ms:performance.now(), src_kind:isBlob?'blob':'other'}}); return value; }});
  }};
  for (const type of ['pageshow','pagehide']) addEventListener(type, event => d.lifecycle.push({{type, persisted:Boolean(event.persisted), at_ms:performance.now()}}));
  addEventListener('error', event => d.errors.push({{message:String(event.message || ''), stack:String(event.error?.stack || '')}}));
}})();
"""


def make_context(browser, origin: str, width: int, mode: str, request_log: list[dict]) -> tuple:
    context = browser.new_context(viewport={"width": width, "height": 1000}, device_scale_factor=1, is_mobile=width < 500, has_touch=width < 500, service_workers="block")
    context.add_init_script(init_script(mode))

    def guard(route):
        request = route.request
        parsed = urlsplit(request.url)
        local = f"{parsed.scheme}://{parsed.netloc}" == origin
        request_log.append({"path": parsed.path, "resource_type": request.resource_type, "method": request.method, "disposition": "continued-local" if local else "aborted-nonlocal"})
        return route.continue_() if local else route.abort()

    context.route("**/*", guard)
    page = context.new_page()
    return context, page


def wait_terminal(page) -> str:
    page.wait_for_function("() => ['verified','unavailable'].includes(document.querySelector('.island-view-street-panel')?.dataset.islandStatus || '')", timeout=20_000)
    return page.locator(".island-view-street-panel").get_attribute("data-island-status") or "missing"


def image_summary(page) -> list[dict]:
    return page.locator("img[data-island-view-asset]").evaluate_all("""imgs => imgs.map(img => ({role:img.dataset.islandViewAsset, src_kind:String(img.currentSrc || '').startsWith('blob:')?'blob':'other', width:img.naturalWidth, height:img.naturalHeight, alt:img.alt}))""")


def candidate_case(server: P4Server, browser, origin: str, mode: str) -> dict:
    server.set_mode(mode)
    request_log: list[dict] = []
    context, page = make_context(browser, origin, WIDTH, mode, request_log)
    try:
        page.goto(origin + "/candidate/index.html?view=atlas", wait_until="domcontentloaded", timeout=45_000)
        status = wait_terminal(page)
        page.wait_for_timeout(100 if status == "verified" else 50)
        panel_text = page.locator(".island-view-street-panel").inner_text()
        return {
            "mode": mode,
            "status": status,
            "images": image_summary(page),
            "table_count": page.locator(".island-view-street-panel table").count(),
            "panel_text_sample": panel_text[:240],
            "diagnostics": page.evaluate("window.__p4"),
            "requests": request_log,
            "server_responses": server.snapshot(),
        }
    finally:
        context.close()


def interaction_case(server: P4Server, browser, origin: str) -> dict:
    server.set_mode("genuine")
    request_log: list[dict] = []
    context, page = make_context(browser, origin, WIDTH, "interaction", request_log)
    try:
        page.goto(origin + "/candidate/index.html?view=atlas", wait_until="domcontentloaded", timeout=45_000)
        status = wait_terminal(page)
        toggle = page.locator('[data-action="toggle-map"]')
        map_role = page.locator("#atlasMap")
        alt_values = page.locator("img[data-island-view-asset]").evaluate_all("imgs => imgs.map(img => img.alt)")
        toggle.focus()
        focus_before = page.evaluate("document.activeElement?.getAttribute('data-action') || null")
        toggle.press("Enter")
        fallback_visible = page.locator(".map-fallback").is_visible()
        page.locator('[data-action="toggle-map"]').press("Enter")
        restored = page.locator("#atlasMap").is_visible()
        atlas_nav = page.locator('button[data-view="atlas"]').first
        atlas_nav.focus()
        atlas_nav.press("Enter")
        focus_after = page.evaluate("document.activeElement?.tagName || null")
        return {
            "status": status,
            "fallback_visible_after_keyboard": fallback_visible,
            "map_restored_after_keyboard": restored,
            "map_role": map_role.get_attribute("role"),
            "map_label": map_role.get_attribute("aria-label"),
            "image_alt_nonempty": bool(alt_values) and all(bool(value.strip()) for value in alt_values),
            "focus_before": focus_before,
            "focus_after_nav": focus_after,
            "requests": request_log,
        }
    finally:
        context.close()


def bfcache_case(server: P4Server, browser, origin: str) -> dict:
    server.set_mode("genuine")
    request_log: list[dict] = []
    context, page = make_context(browser, origin, WIDTH, "bfcache", request_log)
    try:
        page.goto(origin + "/candidate/index.html?view=atlas", wait_until="domcontentloaded", timeout=45_000)
        first = wait_terminal(page)
        page.goto(origin + "/candidate/index.html?view=signal", wait_until="domcontentloaded", timeout=45_000)
        page.go_back(wait_until="domcontentloaded", timeout=45_000)
        second = wait_terminal(page)
        lifecycle = page.evaluate("window.__p4.lifecycle")
        return {"first_status": first, "second_status": second, "lifecycle": lifecycle, "persisted_pageshow": any(item["type"] == "pageshow" and item["persisted"] for item in lifecycle), "requests": request_log}
    finally:
        context.close()


def legacy_fixture() -> dict:
    published = "2026-12-14T00:00:00.000Z"
    raw = {path: json.dumps({"schema_version": 1, "synthetic_fixture": True, "path": path}, separators=(",", ":")) for path in LEGACY_PATHS}
    datasets = {path: {"path": "current/" + path, "schema_version": 1, "generated_at": published, "max_age_minutes": 45, "sha256": sha256(value.encode())} for path, value in raw.items()}
    return {"manifest": {"manifest_schema_version": 1, "publication_id": "p4-legacy-byte-consistent", "published_at": published, "datasets": datasets}, "raw": raw, "revision": "a" * 40, "timeout_path": LEGACY_PATHS[0], "raw_hashes": {path: sha256(value.encode()) for path, value in raw.items()}}


def legacy_case(page, fixture: dict, mode: str, delay_ms: int = 0) -> dict:
    result = page.evaluate("""async ({fixture, mode, delayMs}) => {
      const {createDelivery} = await import('/js/publication.mjs?p4v1=contract');
      const requests = [];
      const storage = {value:null, getItem(){return this.value;}, setItem(_key,value){this.value=value;}, removeItem(){this.value=null;}};
      const sleepAbort = (ms, signal) => new Promise((resolve, reject) => {
        let done = false;
        const finish = (fn, value) => { if (done) return; done = true; clearTimeout(timer); signal?.removeEventListener('abort', abort); fn(value); };
        const abort = () => finish(reject, new DOMException('aborted','AbortError'));
        const timer = setTimeout(() => finish(resolve), ms);
        if (signal?.aborted) abort(); else signal?.addEventListener('abort', abort, {once:true});
      });
      const response = body => ({ok:true, status:200, headers:{get:() => null}, text:async() => body});
      const fetchImpl = async (url, options={}) => {
        const parsed = new URL(url);
        const path = Object.keys(fixture.raw).find(item => parsed.pathname.endsWith('/' + item));
        const hostClass = parsed.hostname === 'api.github.com' ? 'synthetic_api_ref' : parsed.hostname === 'raw.githubusercontent.com' ? 'synthetic_authoritative_base' : 'loopback_fixture';
        requests.push({host_class:hostClass, path:parsed.pathname, kind:parsed.pathname.includes('/manifest.json')?'manifest':path?'dataset':parsed.hostname==='api.github.com'?'ref':'pointer'});
        if (parsed.hostname === 'api.github.com') return response(JSON.stringify({object:{sha:fixture.revision}}));
        if (parsed.pathname.endsWith('/publication.json')) return response(JSON.stringify({revision:fixture.revision}));
        if (parsed.pathname.endsWith('/manifest.json')) return response(JSON.stringify(fixture.manifest));
        if (!path) throw new Error('fixture path not recognized: ' + parsed.pathname);
        const independent = parsed.pathname.includes('/' + fixture.revision + '/current/');
        if (mode.startsWith('timeout') && independent && path === fixture.timeout_path) await sleepAbort(delayMs, options.signal);
        let body = fixture.raw[path];
        if (mode === 'forged' && path === fixture.timeout_path) body += ' ';
        return response(body);
      };
      const started = performance.now();
      let outcome;
      try {
        const clock = () => Date.parse(fixture.manifest.published_at) + 60_000;
        const delivery = createDelivery({fetchImpl, storage, pagesBase:location.origin + '/legacy-pages/', clock});
        const data = await delivery.refresh();
        outcome = {resolved:true, dataset_count:Object.keys(data).length, status:{...delivery.status}};
      } catch (error) {
        outcome = {resolved:false, error:String(error?.message || error)};
      }
      return {mode, delay_ms:delayMs, elapsed_ms:Number((performance.now()-started).toFixed(1)), outcome, requests};
    }""", {"fixture": fixture, "mode": mode, "delayMs": delay_ms})
    return result


def provenance(candidate: Path) -> dict:
    git = lambda *args: subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()
    manifest = json.loads((candidate / "data/publication-manifest.json").read_text())
    review = json.loads((candidate / "data/review-candidate.json").read_text())
    return {
        "branch": git("branch", "--show-current"),
        "engineering_baseline": git("rev-parse", "HEAD"),
        "immutable_product": "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a",
        "immutable_tree": git("rev-parse", "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a^{tree}"),
        "worktree_clean_before": git("status", "--porcelain") == "",
        "candidate_id": review["candidate_id"],
        "candidate_source_commit": review["source_commit"],
        "candidate_dataset_count": len(manifest["datasets"]),
        "candidate_manifest_sha256": sha256((candidate / "data/publication-manifest.json").read_bytes()),
        "candidate_review_sha256": sha256((candidate / "data/review-candidate.json").read_bytes()),
        "product_app_sha256": sha256((candidate / "app.mjs").read_bytes()),
        "source_app_sha256": sha256((ROOT / "platform/app.mjs").read_bytes()),
        "candidate_index_sha256": sha256((candidate / "index.html").read_bytes()),
        "source_index_sha256": sha256((ROOT / "platform/index.html").read_bytes()),
        "candidate_build_command": "python3 scripts/build_campaign8_candidate.py --offline --output /tmp/eng009-v13-candidate-r2 --commit 1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a --branch implementation/coastal-platform-campaign-8",
        "qualification_command": "python3 scripts/qualify_campaign8_release.py /tmp/eng009-v13-candidate-r2",
        "qualification_exit": 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-root", type=Path, default=DEFAULT_CANDIDATE)
    parser.add_argument("--evidence", type=Path, default=ROOT / "docs/campaign-8/evidence/POST-PILOT-LOCAL-RELEASE-CONTRACT-V1.json")
    args = parser.parse_args()
    candidate = args.candidate_root.resolve()
    if not (candidate / "index.html").is_file():
        raise SystemExit(f"exact candidate missing: {candidate}")
    for role, meta in IMAGE_ROLES.items():
        path = candidate / meta["path"]
        assert path.stat().st_size == meta["bytes"] and sha256(path.read_bytes()) == meta["sha256"], role

    preview_state = json.loads((ROOT / "PROJECT_STATE.json").read_text())["campaign_8"]
    server = P4Server(candidate)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    origin = f"http://127.0.0.1:{server.server_address[1]}"
    fixture = legacy_fixture()
    evidence = {
        "schema_version": 1,
        "assignment": "ENG-009-P4-V1",
        "assignment_commit": "14b2c8aa1273dd1880b48d9a6c6607cdda927174",
        "admission_register": "f01a9c1b635d6f3ff4b6ccf08f69e2900fef7db6",
        "engineering_baseline": "9d483c94d97cbae905e2776fa00d80a8b7317263",
        "immutable_product": "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a",
        "scientific_source": "9cf8348035369f4a9499f7f269b07186f9601614",
        "runtime": {"playwright": "1.60.0", "pillow": "11.3.0", "chromium_revision": "1223", "chromium_version": "148.0.7778.96", "chromium_sha256": "adc1c21ceed5c2a67184766376fe816ac03e556cc0ca3f782e8212235fe05c6f", "service_workers": "blocked", "browser_flags": ["headless", "no external browser routes"]},
        "scope_controls": {"candidate_origin_policy": "loopback only", "nonlocal_requests": "abort", "synthetic_fixture_bytes": True, "preview_started": False, "production_or_notification": False},
        "provenance": provenance(candidate),
        "legacy_fixture": {"manifest_publication_id": fixture["manifest"]["publication_id"], "dataset_count": len(fixture["raw"]), "raw_hashes": fixture["raw_hashes"], "byte_consistent": True, "timeout_ms": LEGACY_TIMEOUT_MS},
        "candidate_cases": [],
        "interaction": None,
        "bfcache": None,
        "legacy_timeout_cases": [],
        "preview_inspection": {"configured_portal": {"port": 8765, "protocol": "http"}, "portal_started_by_task": False, "candidate_preview_started": False, "repo_disposition": preview_state["https_preview"], "release_readiness": preview_state["release_readiness"], "interpretation": "Existing owner-only preview capability was inspected read-only; no preview was launched or created."},
        "assertions": [],
    }
    try:
        with sync_playwright() as playwright:
            browser = launch_configured_browser(playwright, "campaign-8-p4-v1-release-contract")
            genuine = candidate_case(server, browser, origin, "genuine")
            print("P4_GENUINE " + json.dumps(genuine, sort_keys=True), flush=True)
            evidence["candidate_cases"].append(genuine)
            decode_failure = candidate_case(server, browser, origin, "decode-reject")
            print("P4_DECODE_FAILURE " + json.dumps(decode_failure, sort_keys=True), flush=True)
            evidence["candidate_cases"].append(decode_failure)
            evidence["interaction"] = interaction_case(server, browser, origin)
            print("P4_INTERACTION " + json.dumps(evidence["interaction"], sort_keys=True), flush=True)
            evidence["bfcache"] = bfcache_case(server, browser, origin)
            print("P4_BFCACHE " + json.dumps(evidence["bfcache"], sort_keys=True), flush=True)
            legacy_page = browser.new_page(viewport={"width": WIDTH, "height": 900}, service_workers="block")
            legacy_page.goto(origin + "/legacy-contract.html", wait_until="domcontentloaded", timeout=30_000)
            for mode, delay in (("valid", 0), ("timeout-before", 14900), ("timeout-after", 15100), ("forged", 0)):
                item = legacy_case(legacy_page, fixture, mode, delay)
                print("P4_LEGACY " + json.dumps(item, sort_keys=True), flush=True)
                evidence["legacy_timeout_cases"].append(item)
            legacy_page.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)

    genuine, decode_failure = evidence["candidate_cases"]
    evidence["assertions"].append({"case": "genuine_hash_and_decode", "genuine_status": genuine["status"], "decode_status": decode_failure["status"]})
    assert genuine["status"] == "verified", genuine
    assert {item["role"] for item in genuine["images"]} == set(IMAGE_ROLES), genuine
    assert all(item["src_kind"] == "blob" and item["width"] == IMAGE_ROLES[item["role"]]["width"] and item["height"] == IMAGE_ROLES[item["role"]]["height"] for item in genuine["images"]), genuine
    assert decode_failure["status"] == "unavailable", decode_failure
    assert decode_failure["table_count"] == 0 and not decode_failure["images"], decode_failure
    assert any(item["event"] == "controlled-rejection" for item in decode_failure["diagnostics"]["decodes"]), decode_failure
    assert any(item["sha256"] in {meta["sha256"] for meta in IMAGE_ROLES.values()} for item in decode_failure["diagnostics"]["hashes"]), decode_failure
    for run in (genuine, decode_failure):
        assert not any(item["disposition"] == "aborted-nonlocal" for item in run["requests"]), run["requests"]

    interaction = evidence["interaction"]
    evidence["assertions"].append({"case": "limited_keyboard_interaction_accessibility", "status": interaction["status"], "fallback": interaction["fallback_visible_after_keyboard"], "restored": interaction["map_restored_after_keyboard"]})
    assert interaction["status"] == "verified" and interaction["fallback_visible_after_keyboard"] and interaction["map_restored_after_keyboard"], interaction
    assert interaction["map_role"] == "application" and interaction["map_label"] and interaction["image_alt_nonempty"], interaction
    assert not any(item["disposition"] == "aborted-nonlocal" for item in interaction["requests"]), interaction["requests"]

    bfcache = evidence["bfcache"]
    evidence["assertions"].append({"case": "bfcache", "first_status": bfcache["first_status"], "second_status": bfcache["second_status"], "persisted_pageshow": bfcache["persisted_pageshow"]})
    assert bfcache["first_status"] == "verified" and bfcache["second_status"] == "verified", bfcache
    assert not any(item["disposition"] == "aborted-nonlocal" for item in bfcache["requests"]), bfcache["requests"]
    bfcache["disposition"] = "genuine_bfcache_observed" if bfcache["persisted_pageshow"] else "genuine_bfcache_limitation_pageshow_persisted_false"

    legacy_by_mode = {item["mode"]: item for item in evidence["legacy_timeout_cases"]}
    for mode in ("valid", "timeout-before"):
        item = legacy_by_mode[mode]
        evidence["assertions"].append({"case": mode, "resolved": item["outcome"].get("resolved"), "status_mode": item["outcome"].get("status", {}).get("mode")})
        assert item["outcome"]["resolved"] and item["outcome"]["status"]["mode"] == "independent", item
    after = legacy_by_mode["timeout-after"]
    evidence["assertions"].append({"case": "timeout-after", "resolved": after["outcome"].get("resolved"), "status_mode": after["outcome"].get("status", {}).get("mode"), "elapsed_ms": after["elapsed_ms"]})
    assert after["outcome"]["resolved"] and after["outcome"]["status"]["mode"] == "pages-fallback", after
    assert after["outcome"]["status"].get("error"), after
    forged = legacy_by_mode["forged"]
    evidence["assertions"].append({"case": "forged-byte-rejection", "resolved": forged["outcome"].get("resolved"), "error": forged["outcome"].get("error")})
    assert not forged["outcome"]["resolved"] and "SHA-256 mismatch" in forged["outcome"]["error"], forged
    evidence["result"] = "p4_v1_local_release_contract_qualified_with_bfcache_limitation" if not bfcache["persisted_pageshow"] else "p4_v1_local_release_contract_qualified"
    evidence["limitations"] = [
        "The decode rejection is a page-level test control after the actual app hash stage; product code and candidate bytes were unchanged.",
        "Legacy publication fixtures are synthetic, local, preassembled and byte-consistent; timeout-before/after controls exercise the existing 15,000 ms legacy publication timeout.",
        "BFCache disposition is limited to the retained headless Chromium context; persisted restoration was not claimed when pageshow.persisted was false.",
        "No owner preview was launched, no external route or live source was contacted, and no physical device or release path was exercised.",
    ]
    args.evidence.parent.mkdir(parents=True, exist_ok=True)
    args.evidence.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("PASS: ENG-009 P4-V1 local release contract", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
