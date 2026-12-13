#!/usr/bin/env python3
"""Build the isolated Campaign III Coastal Intelligence Platform artifact.

This builder is deliberately independent of the SacoCast Pages assembly.  It
captures bounded NOAA snapshots into a local, immutable publication with its
own product identity.  A source outage produces an explicit unavailable
dataset and never contaminates the other region or the existing product.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import shutil
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
UTC = dt.timezone.utc
MAX_BYTES = 2 * 1024 * 1024
COOPS_BASE = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
NDBC_BASE = "https://www.ndbc.noaa.gov/data/realtime2"
NWS_GRID = "https://api.weather.gov/gridpoints/GYX/70,49"
NWS_CAPE_MARINE_ZONE = "https://api.weather.gov/zones/marine/ANZ234"
UA = "SacoCast-Campaign-III/1.0 (public coastal research; github.com/nycguy/saco-coast-watch)"


def iso(value: dt.datetime) -> str:
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def get_bytes(url: str, limit: int = MAX_BYTES) -> bytes:
    request = Request(url, headers={"User-Agent": UA, "Accept": "application/json,text/plain"})
    with urlopen(request, timeout=18) as response:
        body = response.read(limit + 1)
    if len(body) > limit:
        raise ValueError("response exceeded bounded byte cap")
    return body


def fetch_json(url: str) -> dict:
    document = json.loads(get_bytes(url).decode("utf-8"))
    if not isinstance(document, dict):
        raise ValueError("source JSON must be an object")
    return document


def coops_snapshot(region: dict, at: dt.datetime, *, offline: bool = False) -> dict:
    station = region["water_level"]["station"]
    begin = (at - dt.timedelta(hours=24)).strftime("%Y%m%d")
    end = (at + dt.timedelta(days=1)).strftime("%Y%m%d")
    url = (f"{COOPS_BASE}?product=water_level&station={station}&begin_date={begin}"
           f"&end_date={end}&datum=MLLW&units=english&time_zone=gmt&format=json"
           f"&application=coastal-platform-campaign-3")
    if offline:
        return {"status": "unavailable", "station": station, "source": url, "observations": [], "reason": "offline deterministic build"}
    try:
        document = fetch_json(url)
        metadata = document.get("metadata") or {}
        if str(metadata.get("id")) != station or metadata.get("name") != region["water_level"]["name"]:
            raise ValueError("station identity mismatch")
        observations = []
        for item in document.get("data") or []:
            try:
                value = float(item["v"])
                timestamp = dt.datetime.strptime(item["t"], "%Y-%m-%d %H:%M").replace(tzinfo=UTC)
            except (KeyError, TypeError, ValueError):
                continue
            if -20 <= value <= 50:
                observations.append({"observed_at": iso(timestamp), "t": timestamp.strftime("%Y-%m-%d %H:%MZ"), "v": round(value, 3), "sigma": item.get("s")})
        return {"status": "available" if observations else "missing", "station": station, "name": metadata.get("name"), "datum": "MLLW", "source": url, "observations": observations[-240:], "retrieved_at": iso(at), "reason": None if observations else "no valid observations"}
    except Exception as exc:  # source isolation: a failed region remains explicit
        return {"status": "unavailable", "station": station, "source": url, "observations": [], "retrieved_at": iso(at), "reason": type(exc).__name__ + ": " + str(exc)[:160]}


def coops_tide_predictions(region: dict, at: dt.datetime, *, offline: bool = False) -> dict:
    station = region["water_level"]["station"]
    begin = at.strftime("%Y%m%d")
    end = (at + dt.timedelta(days=2)).strftime("%Y%m%d")
    url = (f"{COOPS_BASE}?product=predictions&station={station}&begin_date={begin}&end_date={end}"
           f"&datum=MLLW&units=english&time_zone=gmt&interval=hilo&format=json"
           f"&application=coastal-platform-campaign-3")
    base = {"schema_version": 1, "status": "unavailable", "station": station, "name": region["water_level"]["name"], "datum": "MLLW", "source": url, "predictions": [], "retrieved_at": iso(at), "reason": None, "role": "astronomical tide prediction; not an observation or flood forecast"}
    if offline:
        base["reason"] = "offline deterministic build"
        return base
    try:
        document = fetch_json(url)
        predictions = []
        for item in document.get("predictions") or []:
            try:
                timestamp = dt.datetime.strptime(item["t"], "%Y-%m-%d %H:%M").replace(tzinfo=UTC)
                value = float(item["v"])
            except (KeyError, TypeError, ValueError):
                continue
            if -20 <= value <= 50 and item.get("type") in {"H", "L"}:
                predictions.append({"valid_at": iso(timestamp), "value_ft_mllw": round(value, 3), "type": item["type"]})
        base["predictions"] = predictions
        base["status"] = "available" if predictions else "missing"
        base["reason"] = None if predictions else "no valid station predictions"
        return base
    except Exception as exc:
        base["reason"] = type(exc).__name__ + ": " + str(exc)[:160]
        return base


def ndbc_snapshot(region: dict, at: dt.datetime, *, offline: bool = False) -> dict:
    station = region["marine"]["station"]
    url = f"{NDBC_BASE}/{station}.txt"
    base = {"status": "unavailable", "station": station, "source": url, "observed_at": None, "significant_wave_height_ft": None, "dominant_period_sec": None, "average_period_sec": None, "direction_deg": None, "swell_1_height_ft": None, "swell_1_period_sec": None, "swell_1_direction_deg": None, "wind_wave_height_ft": None, "wind_wave_period_sec": None, "wind_wave_direction_deg": None, "direction_role": "Native offshore direction; no shoreline transformation."}
    if offline:
        base["reason"] = "offline deterministic build"
        return base


    try:
        lines = get_bytes(url).decode("utf-8", errors="replace").splitlines()
        header = next((line.lstrip("#").split() for line in lines if line.startswith("#") and "WVHT" in line), None)
        if not header:
            raise ValueError("NDBC response missing wave columns")
        for line in lines:
            if not line or line.startswith("#"):
                continue
            values = line.split()
            if len(values) < len(header):
                continue
            row = dict(zip(header, values))
            try:
                year = int(row.get("YY", row.get("YYYY")))
                if year < 100: year += 2000
                stamp = dt.datetime(year, int(row["MM"]), int(row["DD"]), int(row["hh"]), int(row["mm"]), tzinfo=UTC)
            except (KeyError, TypeError, ValueError):
                continue
            def num(key, scale=1):
                try:
                    value = float(row.get(key, ""))
                    return round(value * scale, 3) if value >= 0 and value < 999 else None
                except (TypeError, ValueError):
                    return None
            wave = {"status": "available", "station": station, "source": url, "observed_at": iso(stamp), "significant_wave_height_ft": num("WVHT", 3.280839895), "dominant_period_sec": num("DPD"), "average_period_sec": num("APD"), "direction_deg": num("MWD"), "swell_1_height_ft": num("SwH", 3.280839895), "swell_1_period_sec": num("SwP"), "swell_1_direction_deg": num("SwD"), "wind_wave_height_ft": num("WWH", 3.280839895), "wind_wave_period_sec": num("WWP"), "wind_wave_direction_deg": num("WWD"), "direction_role": "Native offshore direction; no shoreline transformation."}
            return wave
        raise ValueError("NDBC response contained no timestamped observation")
    except Exception as exc:
        base["reason"] = type(exc).__name__ + ": " + str(exc)[:160]
        return base


def cape_marine_zone(at: dt.datetime, *, offline: bool = False) -> dict:
    base = {"schema_version": 1, "status": "unavailable", "region_id": "cape-cod", "source": NWS_CAPE_MARINE_ZONE, "role": "official marine-zone geometry; not a shoreline, exposure, or inundation layer", "features": [], "retrieved_at": iso(at), "reason": None, "limitations": "Buzzards Bay marine-zone context is not a beach forecast or property-level hazard model."}
    if offline:
        base["reason"] = "offline deterministic build"
        return base
    try:
        feature = fetch_json(NWS_CAPE_MARINE_ZONE)
        if feature.get("type") != "Feature" or feature.get("geometry", {}).get("type") not in {"Polygon", "MultiPolygon"}:
            raise ValueError("official marine-zone response did not contain polygon geometry")
        properties = feature.get("properties") or {}
        if properties.get("id") != "ANZ234" or not properties.get("name"):
            raise ValueError("marine-zone identity mismatch")
        base["features"] = [feature]
        base["status"] = "available"
        return base
    except Exception as exc:
        base["reason"] = type(exc).__name__ + ": " + str(exc)[:160]
        return base


def build(output: Path, *, offline: bool = False, preserve_existing_data: bool = False, now: dt.datetime | None = None) -> dict:
    now = now or dt.datetime.now(UTC).replace(microsecond=0)
    output = output.resolve()
    preserved_data = {}
    if preserve_existing_data and output.exists():
        for existing in (output / "data").rglob("*"):
            if existing.is_file() and existing.suffix.lower() in {".json", ".geojson"} and existing.name != "publication-manifest.json":
                preserved_data[existing.relative_to(output).as_posix()] = existing.read_bytes()
    if output.exists():
        shutil.rmtree(output)
    (output / "data/regions").mkdir(parents=True)
    (output / "data/region-tides").mkdir(parents=True)
    for name in ("index.html", "styles.css", "app.mjs", "data-contract.mjs", "controls.mjs", "../time-format.mjs", "manifest.webmanifest", "push-sw.js", "coastal-intelligence-platform-icon.svg", "research.html", "research.css", "research.mjs"):
        source = (ROOT / "platform" / name).resolve()
        shutil.copy2(source, output / source.name)
    for name in ("apple-touch-icon.png", "sacocast-app-icon-192.png", "sacocast-app-icon-512.png", "sacocast-maskable-192.png", "sacocast-maskable-512.png"):
        shutil.copy2(ROOT / name, output / name)
    vendor_source = ROOT / "platform/vendor"
    if vendor_source.is_dir():
        shutil.copytree(vendor_source, output / "vendor")
    registry = json.loads((ROOT / "data/regions/v1.json").read_text(encoding="utf-8"))
    shutil.copy2(ROOT / "data/regions/v1.json", output / "data/regions/v1.json")
    for relative in ("locations/v1.json", "coastal-alerts.json"):
        source = ROOT / "data" / relative
        if source.is_file():
            target = output / "data" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
    wave_path = output / "data/wave-intelligence.json"
    guidance = {"schema_version": 1, "status": "unavailable", "generated_at": iso(now), "source": {"provider": "National Weather Service", "url": NWS_GRID, "grid_id": "GYX/70,49"}, "applicable_region_ids": ["saco-bay"], "lanes": [], "unsupported_fields": ["wave_height", "wave_period", "wave_direction", "primary_swell_height", "primary_swell_direction", "wind_wave_height", "wind_wave_period", "wind_wave_direction"], "reason": "not captured in this bounded build", "limitations": "Native coastal-grid guidance only; no beach transformation."}
    if not offline:
        try:
            from build_wave_intelligence import parse
            guidance = parse(fetch_json(NWS_GRID), now, source_url=NWS_GRID, grid_id="GYX/70,49", applicable_region_ids=["saco-bay"])
        except Exception as exc:
            guidance["reason"] = type(exc).__name__ + ": " + str(exc)[:160]
    wave_path.write_text(json.dumps(guidance, indent=2) + "\n", encoding="utf-8")
    wave_guidance_dir = output / "data/wave-guidance"
    wave_guidance_dir.mkdir(parents=True, exist_ok=True)
    if not offline:
        try:
            from build_wave_intelligence import parse, unavailable
            for region in registry["regions"]:
                configuration = region.get("wave_guidance")
                if not configuration:
                    continue
                url = configuration["url"]
                try:
                    regional_guidance = parse(fetch_json(url), now, source_url=url, grid_id=configuration["grid_id"], applicable_region_ids=configuration.get("applicable_region_ids", [region["id"]]))
                except Exception as exc:
                    regional_guidance = unavailable(type(exc).__name__ + ": " + str(exc)[:160], now, source_url=url, grid_id=configuration["grid_id"], applicable_region_ids=[region["id"]])
                (wave_guidance_dir / f"{region['id']}.json").write_text(json.dumps(regional_guidance, indent=2) + "\n", encoding="utf-8")
        except Exception:
            pass
    source_register = {"schema_version": 1, "generated_at": iso(now), "sources": [{"provider": "NOAA CO-OPS", "role": "water-level observation", "url": COOPS_BASE, "datum": "MLLW"}, {"provider": "NOAA NDBC", "role": "offshore spectral/wave observation", "url": NDBC_BASE}, {"provider": "National Weather Service", "role": "native coastal-grid wave guidance", "url": NWS_GRID}], "limitations": ["Observations and model guidance remain separate roles.", "Missing data is unavailable, not zero hazard."]}
    (output / "data/source-register.json").write_text(json.dumps(source_register, indent=2) + "\n", encoding="utf-8")
    map_output = output / "data/map-layers"
    map_output.mkdir(parents=True, exist_ok=True)
    (map_output / "cape-cod-buzzards-bay-marine-zone.geojson").write_text(json.dumps(cape_marine_zone(now, offline=offline), indent=2) + "\n", encoding="utf-8")
    history_source = ROOT / "data/historical-storms.json"
    if history_source.is_file():
        shutil.copy2(history_source, output / "data/historical-storms.json")
    else:
        (output / "data/historical-storms.json").write_text(json.dumps({"schema_version": 1, "library_id": "coastal-storm-observations-v1", "generated_at": iso(now), "events": [], "status": "unavailable", "limitation": "No bounded historical storm capture has been published."}, indent=2) + "\n", encoding="utf-8")
    for filename, fallback in (("historical-catalog.json", {"schema_version": 1, "catalog_id": "portland-threshold-episodes-v1", "status": "unavailable", "episodes": []}), ("historical-statistics.json", {"schema_version": 1, "statistics_id": "portland-historical-descriptive-v1", "status": "unavailable"})):
        source = ROOT / "data" / filename
        target = output / "data" / filename
        if source.is_file():
            shutil.copy2(source, target)
        else:
            target.write_text(json.dumps(fallback, indent=2) + "\n", encoding="utf-8")
    for filename in ("historical-provenance.json", "historical-export-manifest.json"):
        source = ROOT / "data" / filename
        target = output / "data" / filename
        if source.is_file():
            shutil.copy2(source, target)
    export_source = ROOT / "data/historical-export.csv.gz"
    if export_source.is_file():
        shutil.copy2(export_source, output / "data/historical-export.csv.gz")
    cape_history_source = ROOT / "data/historical-storms-cape-cod.json"
    if cape_history_source.is_file():
        shutil.copy2(cape_history_source, output / "data/historical-storms-cape-cod.json")
    geographic_source = ROOT / "data/geographic-context.json"
    if geographic_source.is_file():
        shutil.copy2(geographic_source, output / "data/geographic-context.json")
        for layer_name in ("mgs-shoreline-saco-bay.geojson", "anz154-marine-zone.geojson"):
            layer_source = ROOT / "data/map-layers" / layer_name
            if layer_source.is_file():
                shutil.copy2(layer_source, map_output / layer_name)
    else:
        (output / "data/geographic-context.json").write_text(json.dumps({"schema_version": 1, "status": "unavailable", "beach_comparisons": [], "limitations": ["No bounded geographic context has been published."]}, indent=2) + "\n", encoding="utf-8")
    river_source = ROOT / "data/river-context.json"
    if river_source.is_file():
        shutil.copy2(river_source, output / "data/river-context.json")
    else:
        (output / "data/river-context.json").write_text(json.dumps({"schema_version": 1, "status": "unavailable", "observations": [], "reason": "No bounded river context has been published."}, indent=2) + "\n", encoding="utf-8")
    camera_source = ROOT / "data/camera-status.json"
    if camera_source.is_file():
        shutil.copy2(camera_source, output / "data/camera-status.json")
    else:
        (output / "data/camera-status.json").write_text(json.dumps({"schema_version": 1, "status": "unavailable", "cameras": {}}, indent=2) + "\n", encoding="utf-8")
    une_source = ROOT / "data/une-monitoring-registry.json"
    if une_source.is_file():
        shutil.copy2(une_source, output / "data/une-monitoring-registry.json")
    usgs_source = ROOT / "data/usgs-camp-ellis.json"
    if usgs_source.is_file():
        shutil.copy2(usgs_source, output / "data/usgs-camp-ellis.json")
    usgs_events_source = ROOT / "data/usgs-camp-ellis-event-samples.json"
    if usgs_events_source.is_file():
        shutil.copy2(usgs_events_source, output / "data/usgs-camp-ellis-event-samples.json")
    archive_source = ROOT / "data/forecast-archive.json"
    if archive_source.is_file():
        shutil.copy2(archive_source, output / "data/forecast-archive.json")
    else:
        (output / "data/forecast-archive.json").write_text(json.dumps({"schema_version": 1, "status": "unavailable", "runs": [], "run_count": 0, "limitation": "No issued forecast capture has been published."}, indent=2) + "\n", encoding="utf-8")
    try:
        try:
            from scripts.forecast_verification import verify
        except ModuleNotFoundError:
            from forecast_verification import verify
        archive = json.loads((output / "data/forecast-archive.json").read_text(encoding="utf-8"))
        runs = archive.get("runs", []) if isinstance(archive, dict) else []
        verification = verify(runs, [])
    except Exception as exc:
        verification = {"schema_version": 1, "status": "collecting", "display_status": "unavailable", "coverage": {"forecast_run_count": 0, "eligible_run_count": 0, "observation_count": 0, "matched_pair_count": 0, "independent_day_count": 0}, "metrics": {"overall": {"sample_count": 0, "mae": None, "rmse": None, "mean_bias": None}}, "limitations": "Verification unavailable: " + type(exc).__name__ + ": " + str(exc)[:160]}
    (output / "data/forecast-verification.json").write_text(json.dumps(verification, indent=2) + "\n", encoding="utf-8")
    cape_archive_source = ROOT / "data/forecast-archive-cape-cod.json"
    if cape_archive_source.is_file():
        shutil.copy2(cape_archive_source, output / "data/forecast-archive-cape-cod.json")
        try:
            cape_archive = json.loads(cape_archive_source.read_text(encoding="utf-8"))
            cape_verification = verify(cape_archive.get("runs", []), [])
        except Exception as exc:
            cape_verification = {"schema_version": 1, "status": "collecting", "display_status": "unavailable", "coverage": {"forecast_run_count": 0, "eligible_run_count": 0, "observation_count": 0, "matched_pair_count": 0, "independent_day_count": 0}, "metrics": {"overall": {"sample_count": 0, "mae": None, "rmse": None, "mean_bias": None}}, "limitations": "Cape Cod verification unavailable: " + type(exc).__name__ + ": " + str(exc)[:160]}
        (output / "data/forecast-verification-cape-cod.json").write_text(json.dumps(cape_verification, indent=2) + "\n", encoding="utf-8")
    if offline:
        for region in registry["regions"]:
            configuration = region.get("wave_guidance")
            if configuration:
                (wave_guidance_dir / f"{region['id']}.json").write_text(json.dumps({"schema_version": 1, "status": "unavailable", "generated_at": iso(now), "source": {"provider": configuration["provider"], "url": configuration["url"], "grid_id": configuration["grid_id"]}, "applicable_region_ids": configuration.get("applicable_region_ids", [region["id"]]), "lanes": [], "reason": "offline deterministic build", "limitations": "Native NWS grid guidance only; no beach transformation."}, indent=2) + "\n", encoding="utf-8")
    # Campaign V qualified inputs are copied as immutable, bounded datasets.
    # The UI reads these by explicit path; no private UNE material or live
    # adapter response is silently promoted into the publication.
    for research_name in ("live-001", "impact-001", "gis-005", "sci-002", "sci-002-extension-iv", "sci-002-extension-v", "sci-002-extension-vi", "sci-002-extension-vii", "sci-002-extension-viii", "sci-002-full-backlog"):
        source_root = ROOT / "data/research" / research_name
        relative_root = Path("data/research") / research_name
        if research_name == "sci-002-full-backlog" and not source_root.is_dir():
            source_root = ROOT / "research/sci-002-full-backlog"
        if not source_root.is_dir():
            continue
        for source in source_root.rglob("*"):
            if source.is_file() and source.suffix.lower() in {".json", ".geojson", ".csv"}:
                target = output / relative_root / source.relative_to(source_root)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
    # The full-backlog consumer is kept in data/research for application
    # provenance, while its sanitized compact products remain under research/
    # so the source tree does not resemble a live operational feed. Include
    # both in the immutable review artifact; raw archives are not present.
    full_backlog_source = ROOT / "research/sci-002-full-backlog"
    if full_backlog_source.is_dir():
        for source in full_backlog_source.rglob("*"):
            if source.is_file() and source.suffix.lower() in {".json", ".geojson", ".csv"}:
                target = output / "data/research/sci-002-full-backlog" / source.relative_to(full_backlog_source)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
    road_source = ROOT / "research/sci-002-full-backlog/results/continuation/roads"
    if road_source.is_dir():
        for filename in (
            "ROAD-DERIVATIVE-IDENTITY-HANDOFF.md",
            "island-view-street-derivative-identity.json",
            "island-view-street-longitudinal-profile.csv",
            "island-view-street-longitudinal-profile.png",
            "island-view-street-verified-locations-map.png",
        ):
            source = road_source / filename
            if source.is_file():
                target = output / "data/research/sci-002-full-backlog/results/continuation/roads" / filename
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
    supplemental_impact = ROOT / "research/coastal-impact-evidence/IMPACT-001-EVIDENCE.json"
    if supplemental_impact.is_file():
        target = output / "data/research/impact-001/supplemental-evidence.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(supplemental_impact, target)
    for region in registry["regions"]:
        snapshot = {"schema_version": 1, "region_id": region["id"], "retrieved_at": iso(now), "water_level": coops_snapshot(region, now, offline=offline), "wave": ndbc_snapshot(region, now, offline=offline), "limitations": region["limitations"]}
        (output / f"data/regions/{region['id']}.json").write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
        if region.get("tide_predictions"):
            tide = coops_tide_predictions(region, now, offline=offline)
            (output / f"data/region-tides/{region['id']}.json").write_text(json.dumps(tide, indent=2) + "\n", encoding="utf-8")
    if preserve_existing_data:
        preserve_exclude = {
            "data/historical-catalog.json",
            "data/historical-statistics.json",
            "data/historical-provenance.json",
            "data/historical-export-manifest.json",
        }
        for relative, raw in preserved_data.items():
            target = output / relative
            if relative in preserve_exclude:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
    datasets = {}
    for path in sorted((output / "data").rglob("*")):
        if path.suffix.lower() not in {".json", ".geojson", ".csv"}:
            continue
        relative = path.relative_to(output).as_posix()
        datasets[relative] = {"path": relative, "bytes": path.stat().st_size, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "max_bytes": MAX_BYTES}
    # The Island View consumer displays two local PNGs and cites one handoff
    # text artifact. Keep their response bytes in the same immutable
    # publication manifest as the JSON/CSV inputs; the browser still checks
    # the independent hard-coded pins before activating that panel.
    road_artifact_root = output / "data/research/sci-002-full-backlog/results/continuation/roads"
    for filename in (
        "ROAD-DERIVATIVE-IDENTITY-HANDOFF.md",
        "island-view-street-derivative-identity.json",
        "island-view-street-longitudinal-profile.csv",
        "island-view-street-longitudinal-profile.png",
        "island-view-street-verified-locations-map.png",
    ):
        path = road_artifact_root / filename
        if not path.is_file():
            continue
        relative = path.relative_to(output).as_posix()
        datasets[relative] = {"path": relative, "bytes": path.stat().st_size, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "max_bytes": MAX_BYTES}
    manifest = {"protocol": "immutable-local-v1", "product_id": "coastal-intelligence-platform", "product_display_name": "Coastal Intelligence Platform", "publication_id": hashlib.sha256((iso(now) + json.dumps(datasets, sort_keys=True)).encode()).hexdigest()[:16], "published_at": iso(now), "datasets": datasets, "failure_isolation": "Each region and optional source has an independent status; a failed source cannot activate unverified bytes from another dataset.", "release_boundary": "development-only; no production target"}
    (output / "data/publication-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/coastal-intelligence-platform")
    parser.add_argument("--offline", action="store_true", help="use explicit unavailable source states without network requests")
    parser.add_argument("--preserve-existing-data", action="store_true", help="retain already captured artifact data while refreshing code and manifest")
    args = parser.parse_args()
    manifest = build(args.output, offline=args.offline, preserve_existing_data=args.preserve_existing_data)
    print(json.dumps({"artifact": str(args.output), "publication_id": manifest["publication_id"], "datasets": len(manifest["datasets"]), "offline": args.offline, "preserve_existing_data": args.preserve_existing_data}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
