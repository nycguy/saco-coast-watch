"""Independent, dependency-light release qualification probes for QA-001.

The probes intentionally read an assembled artifact instead of importing
application modules.  That keeps the qualification boundary independent of
implementation details and lets ENG-006 consume the same checks after it
changes the application.
"""

from __future__ import annotations

import hashlib
import html.parser
import json
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Finding:
    severity: str
    category: str
    code: str
    title: str
    evidence: str
    remediation: str

    def as_dict(self) -> dict[str, str]:
        return asdict(self)


class References(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.references: list[str] = []
        self.external_scripts: list[str] = []
        self.forms: list[tuple[str, dict[str, str]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value or "" for key, value in attrs}
        for key in ("src", "href"):
            value = values.get(key, "")
            if value:
                self.references.append(value)
        if tag == "script" and values.get("src", "").startswith(("http:", "https:")):
            self.external_scripts.append(values["src"])
        if tag in {"input", "select", "textarea"}:
            self.forms.append((tag, values))


def _local(value: str) -> str | None:
    value = value.split("?", 1)[0].split("#", 1)[0]
    if not value or value.startswith(("http:", "https:", "//", "data:", "mailto:", "#")):
        return None
    return value


def _read_json(path: Path) -> object | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _finding(severity: str, category: str, code: str, title: str, evidence: str, remediation: str) -> Finding:
    return Finding(severity, category, code, title, evidence, remediation)


def check_asset_reachability(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for page in (root / "index.html", root / "eastcast/index.html"):
        if not page.is_file():
            findings.append(_finding("P0", "artifact", "QA-ASSET-001", "Entry page is missing", str(page), "Build the complete assembled artifact."))
            continue
        parser = References()
        parser.feed(page.read_text(encoding="utf-8"))
        for reference in parser.references:
            local = _local(reference)
            if local is None or local.startswith("/"):
                continue
            target = (page.parent / local).resolve()
            if target.is_dir():
                target /= "index.html"
            if not target.is_relative_to(root.resolve()) or not target.is_file():
                findings.append(_finding("P0", "artifact", "QA-ASSET-002", "Referenced local asset is unreachable", f"{page.relative_to(root)} -> {reference}", "Publish the referenced asset or remove the reference."))
        for script in parser.external_scripts:
            findings.append(_finding("P1", "security", "QA-SEC-001", "Entry page loads executable code from an external origin", f"{page.relative_to(root)} -> {script}", "Vendor and hash executable dependencies or document an approved exception."))
    return findings


def check_pwa_identity(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    main = _read_json(root / "manifest.webmanifest")
    platform = _read_json(root / "platform/manifest.webmanifest")
    if not isinstance(main, dict) or not isinstance(platform, dict):
        return [_finding("P0", "pwa", "QA-PWA-001", "Required PWA manifests are missing or malformed", "manifest.webmanifest and platform/manifest.webmanifest", "Publish valid, independently identifiable manifests.")]
    if main.get("name") == platform.get("name") or main.get("short_name") == platform.get("short_name"):
        findings.append(_finding("P1", "pwa", "QA-PWA-002", "SacoCast and development product share a PWA identity", f"main={main.get('name')!r}; platform={platform.get('name')!r}", "Keep product names, icons, scopes, storage keys, and notification namespaces distinct."))
    main_worker = (root / "push-sw.js").read_text(encoding="utf-8") if (root / "push-sw.js").is_file() else ""
    platform_worker = (root / "platform/push-sw.js").read_text(encoding="utf-8") if (root / "platform/push-sw.js").is_file() else ""
    if "coastal-intelligence-platform" in main_worker or "SacoCast" not in main_worker:
        findings.append(_finding("P0", "pwa", "QA-PWA-003", "Main notification worker crosses the product namespace", "push-sw.js contains an unexpected platform namespace", "Keep application, notification tag, and worker behavior scoped to SacoCast."))
    if "coastal-intelligence-platform" not in platform_worker:
        findings.append(_finding("P1", "pwa", "QA-PWA-004", "Development worker namespace is not explicit", "platform/push-sw.js has no platform tag prefix", "Keep development notifications isolated from the production product."))
    return findings


def check_location_contract(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    intelligence = _read_json(root / "data/coastal-intelligence.json")
    registry = _read_json(root / "data/locations/v1.json")
    if not isinstance(intelligence, dict) or not isinstance(registry, dict):
        return [_finding("P0", "geography", "QA-GEO-001", "Location datasets are missing or malformed", "coastal-intelligence.json / locations/v1.json", "Publish both source-aware datasets before release.")]
    profiles = {item.get("id") for item in intelligence.get("locations", []) if isinstance(item, dict)}
    registered = {item.get("id") for item in registry.get("locations", []) if isinstance(item, dict)}
    missing = sorted(profiles - registered)
    orphaned = sorted(registered - profiles)
    if missing or orphaned:
        findings.append(_finding("P1", "geography", "QA-GEO-002", "Coastal intelligence profiles do not join the location registry", f"profile-only={missing}; registry-only={orphaned}", "Use one versioned location ID contract or provide an explicit, tested mapping."))
    camp = next((item for item in registry.get("locations", []) if isinstance(item, dict) and item.get("id") == "camp-ellis"), None)
    reference = camp.get("reference", {}) if isinstance(camp, dict) else {}
    if reference.get("latitude") is not None or reference.get("longitude") is not None:
        findings.append(_finding("P1", "geography", "QA-GEO-003", "Camp Ellis publishes unqualified precise geometry", str(reference), "Keep geometry null until the geographic qualification gate is cleared."))
    return findings


def check_science_and_data(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    history = _read_json(root / "data/coastal-history.json")
    if isinstance(history, dict) and history.get("thresholds_ft_mllw") != {"minor": 12.0, "moderate": 13.0, "major": 14.0}:
        findings.append(_finding("P0", "science", "QA-SCI-001", "Portland threshold contract changed", repr(history.get("thresholds_ft_mllw")), "Retain 12/13/14 ft MLLW only for NOAA station 8418150."))
    wave = _read_json(root / "data/wave-runup.json")
    if isinstance(wave, dict) and (wave.get("measurement") or {}).get("vertical_datum") != "Mean Lower Low Water (MLLW)":
        findings.append(_finding("P0", "science", "QA-SCI-002", "Wave/runup datum is missing or changed", repr((wave.get("measurement") or {}).get("vertical_datum")), "Preserve the source-native datum and block incompatible comparisons."))
    locations = _read_json(root / "data/locations/v1.json")
    if isinstance(locations, dict):
        for location in locations.get("locations", []):
            if not isinstance(location, dict):
                continue
            if location.get("id") == "camp-ellis" and "8418150" in json.dumps(location) and "not" not in json.dumps(location).lower():
                findings.append(_finding("P1", "science", "QA-SCI-003", "Camp Ellis contract may imply Portland station equivalence", json.dumps(location, sort_keys=True), "Keep Camp Ellis native gage context separate from Portland MLLW thresholds."))
    return findings


def check_integrity_and_budgets(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    manifest = _read_json(root / "data/manifest.json")
    if not isinstance(manifest, dict) or not isinstance(manifest.get("datasets"), dict):
        return [_finding("P0", "integrity", "QA-DATA-001", "Publication manifest is missing or malformed", "data/manifest.json", "Build one complete manifest for the publication." )]
    for relative, metadata in manifest["datasets"].items():
        path = root / relative
        if not path.is_file():
            findings.append(_finding("P0", "integrity", "QA-DATA-002", "Manifest dataset is missing", relative, "Reject the publication before activation."))
            continue
        if metadata.get("bytes") != path.stat().st_size or metadata.get("sha256") != _sha256(path):
            findings.append(_finding("P0", "integrity", "QA-DATA-003", "Manifest hash or byte count does not match payload", relative, "Rebuild atomically and verify every dataset before activation."))
    for relative, limit in {"data/coastal-intelligence.json": 256 * 1024, "data/coastal-history.json": 512 * 1024, "data/coastal-briefing.json": 1_000_000}.items():
        path = root / relative
        if path.is_file() and path.stat().st_size > limit:
            findings.append(_finding("P1", "performance", "QA-PERF-001", "Mobile data budget is exceeded", f"{relative}={path.stat().st_size} > {limit}", "Split or lazy-load the dataset without duplicating history."))
    total = sum(path.stat().st_size for path in root.rglob("*") if path.is_file())
    if total > 12 * 1024 * 1024:
        findings.append(_finding("P1", "performance", "QA-PERF-002", "Assembled artifact exceeds the 12 MiB mobile budget", f"total_bytes={total}", "Keep the shell and first-read data within the free-tier/mobile budget."))
    return findings


def check_offline_and_recovery(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    worker = root / "push-sw.js"
    source = worker.read_text(encoding="utf-8") if worker.is_file() else ""
    if "addEventListener('fetch'" not in source and 'addEventListener("fetch"' not in source:
        findings.append(_finding("P1", "offline", "QA-OFFLINE-001", "Main PWA service worker has no offline fetch/cache path", "push-sw.js is push-only; no fetch event is registered", "Add a bounded, versioned offline shell/data strategy or explicitly remove the offline/PWA release claim."))
    publication = (root / "js/publication.mjs")
    if not publication.is_file() or "last-known-good" not in publication.read_text(encoding="utf-8"):
        findings.append(_finding("P0", "offline", "QA-OFFLINE-002", "Last-known-good recovery contract is absent", "js/publication.mjs", "Retain a verified whole-publication fallback and keep corrupt bundles inactive."))
    return findings


def check_accessibility_and_security(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    page = root / "index.html"
    if page.is_file():
        text = page.read_text(encoding="utf-8")
        if not re.search(r"<html[^>]+lang=['\"]", text, re.I):
            findings.append(_finding("P1", "accessibility", "QA-A11Y-001", "Primary page has no declared language", "index.html", "Declare the document language."))
        if "viewport-fit=cover" not in text or "aria-live" not in text:
            findings.append(_finding("P1", "accessibility", "QA-A11Y-002", "Mobile/assistive technology baseline metadata is incomplete", "viewport-fit or aria-live missing", "Retain safe-area metadata and live status announcements."))
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".html", ".js", ".mjs", ".json", ".md", ".yml", ".yaml"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if "drive.google.com" in text or "docs.google.com" in text:
            findings.append(_finding("P0", "security", "QA-SEC-002", "Public artifact contains a private Google URL", str(path.relative_to(root)), "Remove private provider URLs and retain only access-controlled manifests."))
    return findings


def check_cost_and_workflows(repo_root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for workflow in (repo_root / ".github/workflows").glob("*.yml"):
        for line_number, line in enumerate(workflow.read_text(encoding="utf-8").splitlines(), 1):
            if "uses:" in line and "@" in line and not re.search(r"@[0-9a-f]{40}\b", line):
                findings.append(_finding("P1", "security", "QA-CI-001", "Workflow action is not pinned to a commit", f"{workflow.relative_to(repo_root)}:{line_number}: {line.strip()}", "Pin third-party actions to immutable commit SHAs."))
    register = repo_root / "docs/FREE-TIER-REGISTER.md"
    if not register.is_file():
        findings.append(_finding("P1", "cost", "QA-COST-001", "Free-tier budget register is missing", str(register), "Publish explicit recurring-cost and hard-cap assumptions."))
    return findings


def scan_artifact(repo_root: Path, artifact_root: Path) -> list[Finding]:
    findings: list[Finding] = []
    findings.extend(check_asset_reachability(artifact_root))
    findings.extend(check_pwa_identity(repo_root))
    findings.extend(check_location_contract(artifact_root))
    findings.extend(check_science_and_data(artifact_root))
    findings.extend(check_integrity_and_budgets(artifact_root))
    findings.extend(check_offline_and_recovery(repo_root))
    findings.extend(check_accessibility_and_security(repo_root))
    findings.extend(check_cost_and_workflows(repo_root))
    return findings


def summarize(findings: Iterable[Finding]) -> dict[str, object]:
    findings = list(findings)
    counts = {severity: sum(item.severity == severity for item in findings) for severity in ("P0", "P1", "P2", "INFO")}
    return {"total": len(findings), "counts": counts, "release_blocked": bool(counts["P0"] or counts["P1"]), "findings": [item.as_dict() for item in findings]}

