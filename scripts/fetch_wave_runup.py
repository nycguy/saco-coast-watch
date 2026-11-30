#!/usr/bin/env python3
"""Publish NWS Gray's Camp Ellis total-water forecast without reinterpretation.

RR9 is NWS Gray's ``TOTAL WATER LEVEL FORECAST`` product.  The Camp Ellis
entry is labelled by NWS as a "WAVE RUNUP SITE", but this feed does not
separately expose tide, surge, setup, or runup components.  This collector
therefore preserves the official total-water series and its limitations; it
does not calculate a local flood, splashover, dune, or overwash classification.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import re
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = "https://api.weather.gov/products/types/RR9/locations/GYX/latest"
UA = "SacoCast/1.0 (public coastal dashboard; github.com/nycguy/saco-coast-watch)"
SITE_ID = "CAMP_ELLIS_SPLASHOVER"


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso(value: dt.datetime) -> str:
    return value.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")


def parse_time(value: str | None) -> dt.datetime | None:
    try:
        parsed = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return parsed.astimezone(dt.timezone.utc) if parsed.tzinfo else None
    except (TypeError, ValueError):
        return None


def value(token: str) -> float | None:
    token = token.strip()
    if token.upper() in {"", "M", "MM", "NA", "-9999", "-999"}:
        return None
    try:
        parsed = float(token)
    except ValueError:
        return None
    return parsed if math.isfinite(parsed) and -20 <= parsed <= 40 else None


def shef_start(match: re.Match[str], issued_at: dt.datetime) -> dt.datetime:
    """Resolve RR9's MMDD + DHhh SHEF start in UTC near its issuance."""
    month, day, hour = (int(match.group(name)) for name in ("month", "day", "hour"))
    options = []
    for year in (issued_at.year - 1, issued_at.year, issued_at.year + 1):
        try:
            options.append(dt.datetime(year, month, day, hour, tzinfo=dt.timezone.utc))
        except ValueError:
            pass
    if not options:
        raise ValueError("RR9 start date is invalid")
    return min(options, key=lambda item: abs((item - issued_at).total_seconds()))


def parse_product(product: dict, retrieved_at: dt.datetime | None = None) -> dict:
    """Normalize the exact Camp Ellis RR9 block, retaining unavailable state."""
    retrieved_at = retrieved_at or utc_now()
    issued_at = parse_time(product.get("issuanceTime"))
    text = product.get("productText")
    base = {
        "schema_version": 1,
        "generated_at": iso(retrieved_at),
        "source": {
            "organization": "National Weather Service, Gray ME",
            "product": "RR9 / Hydro-Met Data Report Part 9",
            "product_name": product.get("productName") or "Hydro-Met Data Report Part 9",
            "url": URL,
            "product_id": product.get("id"),
            "issued_at": iso(issued_at) if issued_at else None,
            "retrieved_at": iso(retrieved_at),
        },
        "site": {
            "id": SITE_ID,
            "name": "Camp Ellis, ME · NWS wave-runup site",
            "latitude": 43.50,
            "longitude": -70.37,
            "geographic_applicability": "NWS forecast point only; not continuous Saco Bay coverage.",
        },
        "measurement": {
            "official_label": "Total Water Level Forecast",
            "units": "ft MLLW",
            "vertical_datum": "Mean Lower Low Water (MLLW)",
            "shef_parameter": "HMIFEZ",
            "time_increment": "DIH1",
            "temporal_resolution": "1 hour",
            "interpretation": "NWS publishes a total-water forecast for this point. The product does not expose separate tide, surge, wave setup, or runup components. SacoCast does not treat this as an observed water level or as a standalone wave run-up height.",
            "limitations": [
                "NWS states these tables are not valid for long-period swell events.",
                "NWS states wave action at this location can cause flood impacts before established flood-category water levels are reached.",
                "This forecast point does not establish conditions at Ferry Beach, Old Orchard Beach, Pine Point, or an individual property.",
            ],
        },
        "source_status": {"status": "unavailable", "detail": "NWS RR9 product was unavailable."},
        "series": [],
        "summary": {"peak_ft_mllw": None, "peak_at": None, "forecast_hours": 0},
    }
    if not isinstance(text, str) or not text.strip():
        base["source_status"] = {"status": "malformed", "detail": "NWS RR9 response did not include product text."}
        return base
    if not issued_at:
        base["source_status"] = {"status": "malformed", "detail": "NWS RR9 response did not include a valid issuance time."}
        return base
    pattern = re.compile(
        r"^\.E\s+" + re.escape(SITE_ID) + r"\s+(?P<month>\d{2})(?P<day>\d{2})\s+Z\s+DH(?P<hour>\d{2})/[^\n]*?/DIH1/\s*\n(?P<values>(?:\.E\d+[^\n]*\n?)+)",
        re.MULTILINE,
    )
    match = pattern.search(text)
    if not match:
        base["source_status"] = {"status": "missing", "detail": "Camp Ellis is not present in this NWS RR9 product."}
        return base
    try:
        start = shef_start(match, issued_at)
    except ValueError as exc:
        base["source_status"] = {"status": "malformed", "detail": str(exc)}
        return base
    tokens = []
    for line in match.group("values").splitlines():
        part = re.sub(r"^\.E\d+\s*", "", line).strip().strip("/")
        tokens.extend(part.split("/"))
    rows = []
    for index, token in enumerate(tokens):
        height = value(token)
        if height is not None:
            rows.append({"time": iso(start + dt.timedelta(hours=index)), "total_water_ft_mllw": height})
    if not rows:
        base["source_status"] = {"status": "missing", "detail": "Camp Ellis RR9 block contained no usable forecast values."}
        return base
    peak = max(rows, key=lambda row: row["total_water_ft_mllw"])
    base["source_status"] = {"status": "available", "detail": None}
    base["series"] = rows
    base["summary"] = {
        "peak_ft_mllw": peak["total_water_ft_mllw"],
        "peak_at": peak["time"],
        "forecast_hours": len(tokens),
    }
    return base


def fetch_product(url: str = URL) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/geo+json, application/json"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def build(url: str = URL, retrieved_at: dt.datetime | None = None) -> dict:
    retrieved_at = retrieved_at or utc_now()
    try:
        return parse_product(fetch_product(url), retrieved_at)
    except json.JSONDecodeError as exc:
        result = parse_product({}, retrieved_at)
        result["source_status"] = {"status": "malformed", "detail": "NWS RR9 response was not valid JSON: " + str(exc)[:120]}
        return result
    except urllib.error.HTTPError as exc:
        result = parse_product({}, retrieved_at)
        result["source_status"] = {"status": "unavailable", "detail": f"NWS RR9 returned HTTP {exc.code}."}
        return result
    except Exception as exc:
        result = parse_product({}, retrieved_at)
        result["source_status"] = {"status": "unavailable", "detail": "NWS RR9 request failed: " + type(exc).__name__}
        return result


def main() -> None:
    output = ROOT / "data" / "wave-runup.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(build(), indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
