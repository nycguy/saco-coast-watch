#!/usr/bin/env python3
"""ENG-009 P3-C-R2 diagnostic-first Atlas responsive proof.

The R1 harness intentionally served CSS and classic JavaScript as HTML.  This
test preserves that arm, adds MIME-correct counterfactuals, and records browser
geometry before assertions.  It never changes product behavior.
"""

from __future__ import annotations

import argparse
import collections
import http.server
import io
import json
import hashlib
import subprocess
import threading
from pathlib import Path
from urllib.parse import unquote, urlsplit

from PIL import Image
from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CANDIDATE = Path("/tmp/eng009-v13-candidate-r2")
ASSET_ROOT = "data/research/sci-002-full-backlog/results/continuation/roads/"
ROLES = {
    "verified-locations-map": {"file": "island-view-street-verified-locations-map.png", "path": ASSET_ROOT + "island-view-street-verified-locations-map.png", "bytes": 109878, "sha256": "68fa999a56f69e92cdfd3874d3fb023d7ab7fea0adbe959696547b48f7ab07de", "width": 1601, "height": 526},
    "longitudinal-profile": {"file": "island-view-street-longitudinal-profile.png", "path": ASSET_ROOT + "island-view-street-longitudinal-profile.png", "bytes": 128032, "sha256": "2527d57dc17002dfaa2c0910d9ac6443007e9ff34518b777d6b09386190a15b4", "width": 1781, "height": 882},
}
DATA_PATHS = {
    "identity": "data/research/sci-002-full-backlog/island-view-street-identity-consumer.json",
    "profile": "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv",
}
IMPORTANT_PATHS = {"index.html", "styles.css", "app.mjs", "vendor/leaflet-1.9.4.js", "data/publication-manifest.json", *DATA_PATHS.values(), *(meta["path"] for meta in ROLES.values())}
WIDTHS = (320, 375, 390, 430, 768, 1440)


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def exact_png(size: tuple[int, int], length: int) -> bytes:
    output = io.BytesIO()
    Image.new("RGBA", size, (255, 0, 0, 255)).save(output, format="PNG", compress_level=9)
    raw = output.getvalue()
    if len(raw) > length:
        raise RuntimeError("synthetic PNG is longer than pinned asset")
    return raw + (b"R2PAD" * ((length - len(raw) + 4) // 5))[: length - len(raw)]


class R2Server(http.server.ThreadingHTTPServer):
    allow_reuse_address = True

    def __init__(self, root: Path):
        super().__init__(("127.0.0.1", 0), R2Handler)
        self.root = root
        self.lock = threading.Lock()
        self.control = {"mime_arm": "mislabelled_all", "unavailable": False}
        self.responses: list[dict] = []

    def set_control(self, **control) -> None:
        with self.lock:
            self.control = dict(control)
            self.responses.clear()

    def record(self, item: dict) -> None:
        with self.lock:
            self.responses.append(item)

    def snapshot(self) -> list[dict]:
        with self.lock:
            return [dict(item) for item in self.responses]


class R2Handler(http.server.BaseHTTPRequestHandler):
    server: R2Server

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

        role = next((name for name, meta in ROLES.items() if relative.endswith(meta["file"])), None)
        body_kind = "candidate"
        if role and self.server.control.get("unavailable"):
            body = exact_png((ROLES[role]["width"], ROLES[role]["height"]), ROLES[role]["bytes"])
            body_kind = "same-dimension-and-length-wrong-hash"
        arm = self.server.control.get("mime_arm", "mislabelled_all")
        if relative.endswith(".css"):
            content_type = "text/css" if arm in {"css_only_corrected", "corrected_all"} else "text/html; charset=utf-8"
        elif relative.endswith(".js"):
            content_type = "application/javascript" if arm in {"script_only_corrected", "corrected_all"} else "text/html; charset=utf-8"
        elif relative.endswith(".mjs"):
            content_type = "text/javascript; charset=utf-8"
        elif relative.endswith(".json"):
            content_type = "application/json"
        elif relative.endswith(".csv"):
            content_type = "text/csv"
        elif relative.endswith(".png"):
            content_type = "image/png"
        else:
            content_type = "text/html; charset=utf-8"
        item = {"path": relative, "status": 200, "content_type": content_type, "bytes": len(body), "sha256": digest(body), "body_kind": body_kind, "arm": arm}
        self.server.record(item)
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def init_script() -> str:
    return r"""
(() => {
  window.__r2 = {lifecycle: [], blobs: []};
  const create = URL.createObjectURL.bind(URL), revoke = URL.revokeObjectURL.bind(URL);
  URL.createObjectURL = blob => { const url = create(blob); window.__r2.blobs.push({type:'create',url,size:blob?.size||0}); return url; };
  URL.revokeObjectURL = url => { window.__r2.blobs.push({type:'revoke',url}); return revoke(url); };
  for (const type of ['pageshow','pagehide']) addEventListener(type, event => window.__r2.lifecycle.push({type,persisted:Boolean(event.persisted)}));
})();
"""


def make_context(browser, origin: str, width: int, request_log: list[dict], console_log: list[dict], errors: list[str]):
    context = browser.new_context(viewport={"width": width, "height": 900}, device_scale_factor=1, is_mobile=width < 500, has_touch=width < 500, service_workers="block")
    context.add_init_script(init_script())

    def guard(route):
        request = route.request
        parsed = urlsplit(request.url)
        item = {"kind": "request", "url": request.url, "resource_type": request.resource_type, "method": request.method}
        request_log.append(item)
        if f"{parsed.scheme}://{parsed.netloc}" != origin:
            item["disposition"] = "aborted-nonlocal"
            return route.abort()
        item["disposition"] = "continued-local"
        return route.continue_()

    context.route("**/*", guard)
    page = context.new_page()
    page.on("response", lambda response: request_log.append({"kind": "response", "url": response.url, "status": response.status, "resource_type": response.request.resource_type}))
    page.on("console", lambda message: console_log.append({"type": message.type, "text": message.text}))
    page.on("pageerror", lambda error: errors.append(str(error)))
    return context, page


def terminal(page) -> tuple[str, str]:
    pending = page.locator(".island-view-street-panel").get_attribute("data-island-status") or "missing"
    page.wait_for_function("() => ['verified','unavailable'].includes(document.querySelector('.island-view-street-panel')?.dataset.islandStatus || '')", timeout=20_000)
    status = page.locator(".island-view-street-panel").get_attribute("data-island-status") or "missing"
    return pending, status


def images(page) -> list[dict]:
    return page.locator("img[data-island-view-asset]").evaluate_all(
        """async imgs => Promise.all(imgs.map(async img => { const r=await fetch(img.currentSrc); const b=new Uint8Array(await r.arrayBuffer()); const h=[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join(''); return {role:img.dataset.islandViewAsset,currentSrc:img.currentSrc,bytes:b.byteLength,sha256:h,width:img.naturalWidth,height:img.naturalHeight,alt:img.alt}; }))"""
    )


def geometry(page) -> dict:
    return page.evaluate(
        """() => { const root=document.documentElement, all=[...document.querySelectorAll('*')]; const nodes=all.map(el=>{const r=el.getBoundingClientRect(); return {tag:el.tagName.toLowerCase(),id:el.id||'',className:typeof el.className==='string'?el.className:'',left:+r.left.toFixed(2),right:+r.right.toFixed(2),width:+r.width.toFixed(2),top:+r.top.toFixed(2),height:+r.height.toFixed(2)};}).filter(x=>x.width>0&&x.right>root.clientWidth+1).sort((a,b)=>(b.right-root.clientWidth)-(a.right-root.clientWidth)); const assets=document.querySelector('.island-view-street-assets'); const table=document.querySelector('.data-table'); return {clientWidth:root.clientWidth,scrollWidth:root.scrollWidth,documentOverflow:root.scrollWidth-root.clientWidth,overflowNodes:nodes.slice(0,12),computed:{assetGrid:assets?getComputedStyle(assets).gridTemplateColumns:null,assetDisplay:assets?getComputedStyle(assets).display:null,assetImgWidth:document.querySelector('.island-view-street-assets img')?getComputedStyle(document.querySelector('.island-view-street-assets img')).width:null,mainOverflow:getComputedStyle(document.querySelector('#main')).overflowX},tableScroll:table?{scrollWidth:table.scrollWidth,clientWidth:table.clientWidth,tabIndex:table.tabIndex}:null}; }"""
    )


def page_measure(page, width: int, arm: str, state: str) -> dict:
    pending, status = terminal(page)
    focus_before = page.evaluate("document.activeElement?.tagName || null")
    measured_geometry = geometry(page)
    measured_images = images(page)
    page.locator('button[data-view="atlas"]').focus()
    focus_button = page.evaluate("({tag:document.activeElement?.tagName||null,aria:document.activeElement?.getAttribute('aria-current')||null})")
    page.keyboard.press("Tab")
    focus_after = page.evaluate("({tag:document.activeElement?.tagName||null,aria:document.activeElement?.getAttribute('aria-current')||null})")
    result = {
        "arm": arm, "width": width, "state": state, "pending_observed": pending, "status": status,
        "geometry": measured_geometry, "images": measured_images, "focus": {"before": focus_before, "atlas_button": focus_button, "after_tab": focus_after},
        "text_sample": page.locator(".island-view-street-panel").inner_text()[:300],
        "table_count": page.locator(".island-view-street-panel table").count(),
        "image_count": page.locator("img[data-island-view-asset]").count(),
        "service_workers": page.evaluate("navigator.serviceWorker?.controller ? 'controlled' : 'not-controlled'"),
    }
    return result


def run_arm(server: R2Server, browser, base_url: str, arm: str, width: int, unavailable: bool = False) -> dict:
    server.set_control(mime_arm=arm, unavailable=unavailable)
    request_log: list[dict] = []
    console_log: list[dict] = []
    errors: list[str] = []
    context, page = make_context(browser, base_url, width, request_log, console_log, errors)
    try:
        page.goto(base_url + "?view=atlas", wait_until="domcontentloaded", timeout=45_000)
        ordinary = page_measure(page, width, arm, "unavailable" if unavailable else "verified")
        fallback = None
        if not unavailable:
            page.locator('[data-action="toggle-map"]').click()
            page.locator(".map-fallback").wait_for(state="visible", timeout=5_000)
            fallback = page_measure(page, width, arm, "verified-map-fallback")
        return {
            "arm": arm, "width": width, "unavailable": unavailable,
            "observations": {"ordinary": ordinary, "fallback": fallback},
            "served": [item for item in server.snapshot() if item["path"] in IMPORTANT_PATHS],
            "browser_requests": [item for item in request_log if "island-view" in item.get("url", "") or item.get("url", "").endswith(("index.html", "styles.css", "app.mjs", "vendor/leaflet-1.9.4.js"))],
            "blocked_nonlocal": [item for item in request_log if item.get("disposition") == "aborted-nonlocal"],
            "console": console_log,
            "page_errors": errors,
            "lifecycle": page.evaluate("window.__r2?.lifecycle || []"),
            "blob_events": page.evaluate("window.__r2?.blobs || []"),
        }
    finally:
        context.close()


def provenance(candidate: Path) -> dict:
    git = lambda *args: subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()
    review = json.loads((candidate / "data/review-candidate.json").read_text())
    manifest = candidate / "data/publication-manifest.json"
    return {
        "branch": git("branch", "--show-current"), "baseline_head": git("rev-parse", "HEAD"), "baseline_tree": git("rev-parse", "HEAD^{tree}"),
        "immutable_source": "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a", "immutable_tree": git("rev-parse", "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a^{tree}"),
        "clean": git("status", "--porcelain") == "", "candidate_id": review["candidate_id"], "candidate_source_commit": review["source_commit"],
        "dataset_count": 99, "built_at": review["built_at"], "manifest_sha256": digest(manifest.read_bytes()), "review_sha256": digest((candidate / "data/review-candidate.json").read_bytes()),
        "build_command": "python3 scripts/build_campaign8_candidate.py --offline --output /tmp/eng009-v13-candidate-r2 --commit 1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a --branch implementation/coastal-platform-campaign-8",
        "qualification_command": "python3 scripts/qualify_campaign8_release.py /tmp/eng009-v13-candidate-r2",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-root", type=Path, default=DEFAULT_CANDIDATE)
    parser.add_argument("--evidence", type=Path, default=ROOT / "docs/campaign-8/evidence/PHASE3-V13-ATLAS-RESPONSIVE-R2.json")
    args = parser.parse_args()
    candidate = args.candidate_root.resolve()
    for role, meta in ROLES.items():
        path = candidate / meta["path"]
        assert path.stat().st_size == meta["bytes"] and digest(path.read_bytes()) == meta["sha256"], role

    r1_paths = [ROOT / "tests/campaign8_v13_regression_r1.py", ROOT / "docs/campaign-8/evidence/PHASE3-V13-REGRESSION-R1.json"]
    r1_hashes = {str(path.relative_to(ROOT)): digest(path.read_bytes()) for path in r1_paths}
    server = R2Server(candidate)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_address[1]}"
    evidence = {
        "schema_version": 1, "assignment": "ENG-009 P3-C-R2", "assignment_commit": "ddc50d46c511a5fe613f4276017acf9fddc1094b", "registered_preflight": "ffacf1fedbc542ed6781d2e31a9283da58a993eb",
        "baseline": "e9888174b49aba8dbae4007a036d4e512310f7bc", "research_source": "9cf8348035369f4a9499f7f269b07186f9601614", "r1_files_before": r1_hashes,
        "runtime": {"playwright": "1.60.0", "pillow": "11.3.0", "chromium_revision": "1223", "chromium_version": "148.0.7778.96", "chromium_sha256": "adc1c21ceed5c2a67184766376fe816ac03e556cc0ca3f782e8212235fe05c6f", "service_workers": "blocked", "origin": base_url + " only"},
        "provenance": provenance(candidate), "arms": [], "matrix": [], "fixture_diagnosis": {},
    }
    try:
        with sync_playwright() as playwright:
            browser = launch_configured_browser(playwright, "campaign-8-v13-atlas-r2")
            for arm in ("mislabelled_all", "css_only_corrected", "script_only_corrected", "corrected_all"):
                observation = run_arm(server, browser, base_url, arm, 390)
                print("R2_MIME_ARM " + json.dumps(observation, sort_keys=True), flush=True)
                evidence["arms"].append(observation)
            corrected = evidence["arms"][-1]
            for width in WIDTHS:
                positive = run_arm(server, browser, base_url, "corrected_all", width, False)
                negative = run_arm(server, browser, base_url, "corrected_all", width, True)
                print("R2_WIDTH " + json.dumps({"width": width, "positive": positive["observations"], "negative": negative["observations"]}, sort_keys=True), flush=True)
                evidence["matrix"].append({"width": width, "verified": positive, "unavailable": negative})
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)

    # All observations above were printed and retained before assertions.
    by_arm = {item["arm"]: item for item in evidence["arms"]}
    evidence["fixture_diagnosis"] = {
        "mislabelled": {"computed_asset_grid": by_arm["mislabelled_all"]["observations"]["ordinary"]["geometry"]["computed"], "document_overflow": by_arm["mislabelled_all"]["observations"]["ordinary"]["geometry"]["documentOverflow"]},
        "corrected": {"computed_asset_grid": by_arm["corrected_all"]["observations"]["ordinary"]["geometry"]["computed"], "document_overflow": by_arm["corrected_all"]["observations"]["ordinary"]["geometry"]["documentOverflow"]},
        "interpretation": "R1 overflow is a known defective MIME fixture if corrected_all removes document overflow while serving identical bytes.",
    }
    evidence["negative_detection_control"] = {
        "arm": "mislabelled_all",
        "benign": True,
        "expected": "known Atlas grid rule is not applied when stylesheet is served as HTML",
        "observed": by_arm["mislabelled_all"]["observations"]["ordinary"]["geometry"]["computed"],
    }
    for arm in evidence["arms"]:
        assert arm["blocked_nonlocal"] == [], arm["arm"]
        assert all(item["status"] == 200 for item in arm["served"]), arm["arm"]
        assert arm["observations"]["ordinary"]["status"] == "verified", arm["arm"]
        assert arm["observations"]["ordinary"]["images"], arm["arm"]
    assert evidence["fixture_diagnosis"]["corrected"]["document_overflow"] <= 1, evidence["fixture_diagnosis"]
    assert evidence["fixture_diagnosis"]["mislabelled"]["document_overflow"] > 1, evidence["fixture_diagnosis"]
    for item in evidence["matrix"]:
        verified = item["verified"]["observations"]["ordinary"]
        unavailable = item["unavailable"]["observations"]["ordinary"]
        assert verified["status"] == "verified", item["width"]
        assert unavailable["status"] == "unavailable", item["width"]
        assert unavailable["table_count"] == 0 and unavailable["image_count"] == 0, item["width"]
        assert verified["images"], item["width"]
        assert {(image["role"], image["bytes"], image["sha256"], image["width"], image["height"]) for image in verified["images"]} == {
            (role, ROLES[role]["bytes"], ROLES[role]["sha256"], ROLES[role]["width"], ROLES[role]["height"]) for role in ROLES
        }, item["width"]
        assert verified["service_workers"] == "not-controlled", item["width"]
    evidence["r1_files_after"] = {str(path.relative_to(ROOT)): digest(path.read_bytes()) for path in r1_paths}
    evidence["r1_files_unchanged"] = evidence["r1_files_before"] == evidence["r1_files_after"]
    evidence["product_changed"] = False
    evidence["result"] = "fixture_correction_only_no_product_overflow_reproduced"
    evidence["limitations"] = ["Touch widths are browser emulation, not physical-device evidence.", "No external map/tile/service, production, hosting, notification, account or device route was used.", "Independent R1 digest/decode, BFCache and legacy gates remain independent."]
    assert evidence["r1_files_unchanged"]
    args.evidence.parent.mkdir(parents=True, exist_ok=True)
    args.evidence.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("PASS: ENG-009 P3-C-R2 MIME diagnostic and responsive matrix", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
