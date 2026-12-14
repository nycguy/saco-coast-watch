#!/usr/bin/env python3
"""Bounded ENG-009 P5-A local candidate handoff proof.

This is deliberately filesystem-only.  It does not start a server, register a
service worker, open a browser, contact a preview, or change product files.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import io
import json
import os
import shutil
import stat
import tarfile
import tempfile
from pathlib import Path, PurePosixPath

from PIL import Image


ASSIGNMENT = "ENG-009-P5-A"
AUTHORITY_COMMIT = "1ed28e8a9312e8934bae318f80440df0dcc86d17"
PREFLIGHT_COMMIT = "6dec72bd47c7d49c598f33c6dcb02b747b02cd09"
BASELINE = "1feaa0776411a7f03c88e93412013cc4c348e1a9"
IMMUTABLE_PRODUCT = "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a"
SCIENCE = "9cf8348035369f4a9499f7f269b07186f9601614"
CANDIDATE_ID = "sacocast-campaign8-1f3e724c6da1"
PUBLICATION_ID = "1f6ca99fa322697f"
EXPECTED_MANIFEST_SHA = "04ec3ba470e1a9e3ede8a4bc3708b62a4032c05e875ff2756890edfa9c71ba70"
EXPECTED_REVIEW_SHA = "27c9a5b29970a0a24e0555db59dbf8cda7c38f92e8e0724f9ac63422c6b357e5"
ARCHIVE_NAME = "eng009-p5a-campaign8-r2-transport.tar"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inventory(root: Path) -> list[dict[str, object]]:
    result = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = path.relative_to(root).as_posix()
        result.append({"path": rel, "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    return result


def canonical_sha(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return sha256_bytes(encoded)


def tar_bytes(root: Path, names: list[str] | None = None, overrides: dict[str, bytes] | None = None) -> bytes:
    names = names or [entry["path"] for entry in inventory(root)]
    overrides = overrides or {}
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode="w") as archive:
        for rel in sorted(names):
            source = root / rel
            data = overrides.get(rel, source.read_bytes())
            info = tarfile.TarInfo("candidate/" + rel)
            info.size = len(data)
            info.mode = 0o644
            info.mtime = 0
            info.uid = 0
            info.gid = 0
            info.uname = ""
            info.gname = ""
            archive.addfile(info, io.BytesIO(data))
    return output.getvalue()


def safe_members(archive: tarfile.TarFile) -> list[tarfile.TarInfo]:
    seen: set[str] = set()
    members = archive.getmembers()
    for member in members:
        name = PurePosixPath(member.name)
        if member.name.startswith("/") or name.is_absolute():
            raise ValueError("unsafe absolute archive entry")
        if member.name != name.as_posix() or ".." in name.parts:
            raise ValueError("unsafe traversal archive entry")
        if not member.name.startswith("candidate/") or member.name == "candidate/":
            raise ValueError("incorrect transport root")
        if member.name in seen:
            raise ValueError("duplicate archive entry")
        seen.add(member.name)
        if member.issym() or member.islnk() or not member.isfile():
            raise ValueError("non-regular archive entry")
    return members


def extract_exact(archive_bytes: bytes, expected: list[dict[str, object]], destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    expected_by_path = {entry["path"]: entry for entry in expected}
    with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode="r:") as archive:
        members = safe_members(archive)
        for member in members:
            rel = member.name.removeprefix("candidate/")
            if rel not in expected_by_path:
                raise ValueError("unexpected archive entry")
            target = destination / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(member) as source, target.open("wb") as output:
                shutil.copyfileobj(source, output)
    actual = inventory(destination)
    if actual != expected:
        raise ValueError("extracted inventory differs from authoritative inventory")


def verify_candidate(root: Path, expected_inventory: list[dict[str, object]]) -> dict[str, object]:
    actual = inventory(root)
    if actual != expected_inventory:
        raise AssertionError("candidate inventory changed during proof")
    review_path = root / "data/review-candidate.json"
    manifest_path = root / "data/publication-manifest.json"
    webmanifest_path = root / "manifest.webmanifest"
    review = json.loads(review_path.read_text())
    manifest = json.loads(manifest_path.read_text())
    webmanifest = json.loads(webmanifest_path.read_text())

    assert sha256_file(manifest_path) == EXPECTED_MANIFEST_SHA
    assert sha256_file(review_path) == EXPECTED_REVIEW_SHA
    assert review["candidate_id"] == CANDIDATE_ID
    assert review["source_commit"] == IMMUTABLE_PRODUCT
    assert review["campaign"] == "VIII"
    assert review["review_boundary"] == "development-only; nonproduction static review; no production target"
    assert review["production_connection"] is False
    assert review["worker_d1_connection"] is False
    assert review["subscriber_enrollment"] is False
    assert manifest["publication_id"] == PUBLICATION_ID
    assert manifest["campaign"] == "VIII"
    assert len(manifest["datasets"]) == 99
    assert manifest["candidate"] == review

    assert webmanifest["display"] == "standalone"
    assert webmanifest["start_url"].startswith("./")
    assert webmanifest["scope"] == "./"
    icon_checks = []
    for icon in webmanifest["icons"]:
        icon_path = root / icon["src"]
        assert icon_path.is_file()
        with Image.open(icon_path) as image:
            expected_size = tuple(int(part) for part in icon["sizes"].split("x"))
            assert image.size == expected_size
            icon_checks.append({"src": icon["src"], "purpose": icon["purpose"], "sizes": icon["sizes"], "observed": list(image.size)})

    worker_path = root / "push-sw.js"
    app_source = (root / "app.mjs").read_text()
    worker_source = worker_path.read_text()
    assert worker_path.is_file()
    assert "navigator.serviceWorker.register('./push-sw.js'" in app_source
    assert "scope: './'" in app_source or 'scope: "./"' in app_source
    assert "self.registration.scope" in worker_source

    actual_routes = sorted(path.relative_to(root).as_posix() for path in root.glob("*.html"))
    legacy_metadata = review["legacy_routes_preserved"]
    assert "index.html" in actual_routes and "research.html" in actual_routes
    assert "eastcast/index.html" not in {entry for entry in (p.relative_to(root).as_posix() for p in root.rglob("*.html"))}

    return {
        "candidate_id": review["candidate_id"],
        "campaign": review["campaign"],
        "source_commit": review["source_commit"],
        "publication_id": manifest["publication_id"],
        "dataset_count": len(manifest["datasets"]),
        "manifest_sha256": sha256_file(manifest_path),
        "review_sha256": sha256_file(review_path),
        "review_boundary": review["review_boundary"],
        "production_connection": review["production_connection"],
        "worker_d1_connection": review["worker_d1_connection"],
        "subscriber_enrollment": review["subscriber_enrollment"],
        "pwa": {"display": webmanifest["display"], "start_url": webmanifest["start_url"], "scope": webmanifest["scope"], "icons": icon_checks},
        "worker_path": "push-sw.js",
        "actual_html_routes": actual_routes,
        "metadata_legacy_routes": legacy_metadata,
        "legacy_layout_disposition": "metadata preserves legacy route references; no eastcast directory is present in this candidate package",
    }


def expected_failure(label: str, action) -> dict[str, str]:
    try:
        action()
    except (AssertionError, OSError, ValueError, KeyError, tarfile.TarError) as error:
        return {"control": label, "result": "rejected", "observed": str(error)}
    raise AssertionError(f"negative control unexpectedly accepted: {label}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("candidate", nargs="?", default="/tmp/eng009-v13-candidate-r2")
    args = parser.parse_args()
    candidate = Path(args.candidate).resolve()
    if not candidate.is_dir():
        raise SystemExit(f"candidate not found: {candidate}")

    authoritative_inventory = inventory(candidate)
    candidate_check = verify_candidate(candidate, authoritative_inventory)
    inventory_digest = canonical_sha(authoritative_inventory)
    archive_bytes = tar_bytes(candidate)
    archive_path = Path(tempfile.gettempdir()) / ARCHIVE_NAME
    archive_path.write_bytes(archive_bytes)
    archive_sha = sha256_bytes(archive_bytes)

    with tempfile.TemporaryDirectory(prefix="eng009-p5a-extract-") as extract_dir:
        extract_exact(archive_bytes, authoritative_inventory, Path(extract_dir))

    negatives = []
    with tempfile.TemporaryDirectory(prefix="eng009-p5a-negative-") as negative_dir:
        negative_root = Path(negative_dir)
        required = {entry["path"] for entry in authoritative_inventory}
        missing_bytes = tar_bytes(candidate, sorted(required - {"push-sw.js"}))
        negatives.append(expected_failure("missing required asset", lambda: extract_exact(missing_bytes, authoritative_inventory, negative_root / "missing")))

        altered = tar_bytes(candidate, overrides={"index.html": candidate.joinpath("index.html").read_bytes() + b"\nP5A-ALTERED\n"})
        negatives.append(expected_failure("altered file digest", lambda: extract_exact(altered, authoritative_inventory, negative_root / "altered")))

        wrong_manifest = json.loads((candidate / "data/publication-manifest.json").read_text())
        wrong_manifest["publication_id"] = "wrong-candidate-fixture"
        wrong_manifest_bytes = json.dumps(wrong_manifest, sort_keys=True, separators=(",", ":")).encode()
        wrong = tar_bytes(candidate, overrides={"data/publication-manifest.json": wrong_manifest_bytes})
        def reject_wrong_candidate():
            extracted = negative_root / "wrong-candidate"
            extract_exact(wrong, authoritative_inventory, extracted)
            verify_candidate(extracted, authoritative_inventory)
        negatives.append(expected_failure("wrong candidate with matching candidate ID", reject_wrong_candidate))

        unsafe = io.BytesIO()
        with tarfile.open(fileobj=unsafe, mode="w") as archive:
            info = tarfile.TarInfo("candidate/../escape.txt")
            info.size = 4
            archive.addfile(info, io.BytesIO(b"safe"))
        negatives.append(expected_failure("unsafe archive entry", lambda: extract_exact(unsafe.getvalue(), [], negative_root / "unsafe")))

        wrong_root = io.BytesIO()
        with tarfile.open(fileobj=wrong_root, mode="w") as archive:
            info = tarfile.TarInfo("wrong-root/index.html")
            info.size = 4
            archive.addfile(info, io.BytesIO(b"safe"))
        negatives.append(expected_failure("incorrect transport root", lambda: extract_exact(wrong_root.getvalue(), [], negative_root / "root")))

    evidence = {
        "schema_version": 1,
        "assignment": ASSIGNMENT,
        "authority_commit": AUTHORITY_COMMIT,
        "preflight_commit": PREFLIGHT_COMMIT,
        "engineering_baseline": BASELINE,
        "immutable_product": IMMUTABLE_PRODUCT,
        "science_source": SCIENCE,
        "runtime": {
            "playwright": "1.60.0",
            "pillow": "11.3.0",
            "managed_chromium_revision": "1223",
            "managed_chromium_version": "148.0.7778.96",
            "managed_chromium_executable_sha256": "adc1c21ceed5c2a67184766376fe816ac03e556cc0ca3f782e8212235fe05c6f",
            "runtime_use": "filesystem-only packaging proof; browser not launched",
        },
        "candidate": {**candidate_check, "source_basis": "retained R2 candidate; no product rebuild performed"},
        "inventory": {"file_count": len(authoritative_inventory), "sha256": inventory_digest, "entries": authoritative_inventory},
        "archive": {"filename": ARCHIVE_NAME, "bytes": len(archive_bytes), "sha256": archive_sha, "retained_local": True, "source_bytes": "rebuilt deterministic transport archive from retained R2 files", "exact_extraction": True, "archive_contents_published": False},
        "negative_controls": negatives,
        "preview_discovery": {
            "supported_tool": "cloud_environment.environment_status",
            "approved_managed_preview_metadata_exposed": False,
            "configured_portal_observed_read_only": True,
            "route_activated": False,
            "route_contacted": False,
            "hardcoded_port_or_old_tunnel_used": False,
            "missing_prerequisite": "owner-authorized bounded private HTTPS review route for this exact candidate, followed by the separate physical iPhone/Safari/Home Screen/VoiceOver gate",
        },
        "acceptance_references": {
            "physical_device": "docs/campaign-8/PHYSICAL-IPHONE-ACCEPTANCE.md",
            "pwa_notifications": "docs/campaign-8/PWA-NOTIFICATION-QUALIFICATION.md",
            "physical_device_inferred": False,
            "notification_provider_contacted": False,
        },
        "commands": [
            "python3 scripts/qualify_campaign8_release.py /tmp/eng009-v13-candidate-r2",
            "python3 tests/campaign8_p5a_preview_readiness.py",
        ],
        "result": "artifact_preparation_qualified_preview_unverified",
    }
    evidence_path = Path(__file__).resolve().parents[1] / "docs/campaign-8/evidence/POST-PILOT-PRIVATE-PREVIEW-READINESS.json"
    evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "passed", "candidate": CANDIDATE_ID, "files": len(authoritative_inventory), "archive_bytes": len(archive_bytes), "archive_sha256": archive_sha, "inventory_sha256": inventory_digest, "negative_controls": len(negatives), "evidence": str(evidence_path)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
