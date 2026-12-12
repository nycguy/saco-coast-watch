"""General-purpose NERACOOS/ERDDAP acquisition connector.

This module owns transport, discovery, query construction, normalization and
bounded recovery.  Dataset names, station identifiers and variable names are
configuration, not code paths, so new IOOS datasets can use the same contract.
It deliberately does not publish, schedule or infer coastal risk.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
import math
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import OrderedDict
from typing import Any, Callable, Iterable

from scripts.coastal_operational_adapters import _source_time, iso, utc_now

DEFAULT_ERDDAP_URL = "https://data.neracoos.org/erddap"
DATASET_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")


class ERDDAPError(RuntimeError):
    """A source response cannot be safely acquired or interpreted."""


def _number(value: Any) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _scalar(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, str):
        text = value.strip()
        if text in {"", "NaN", "nan", "null", "NULL"}:
            return None
        numeric = _number(text)
        if numeric is not None and re.fullmatch(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", text):
            return numeric
        return text
    return value


class ERDDAPConnector:
    """Dependency-free ERDDAP client with testable transport and bounded cache."""

    def __init__(
        self,
        base_url: str = DEFAULT_ERDDAP_URL,
        *,
        timeout_seconds: int = 20,
        retries: int = 2,
        backoff_seconds: float = 0.25,
        cache_ttl_seconds: int = 300,
        max_cache_items: int = 32,
        fetcher: Callable[[str], bytes] | None = None,
        sleeper: Callable[[float], None] = time.sleep,
        clock: Callable[[], dt.datetime] = utc_now,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.retries = max(0, retries)
        self.backoff_seconds = max(0.0, backoff_seconds)
        self.cache_ttl_seconds = max(0, cache_ttl_seconds)
        self.max_cache_items = max(1, max_cache_items)
        self.fetcher = fetcher
        self.sleeper = sleeper
        self.clock = clock
        self._cache: OrderedDict[str, tuple[dt.datetime, bytes, dict[str, Any]]] = OrderedDict()

    def _validate_dataset(self, dataset: str) -> str:
        if not DATASET_RE.fullmatch(dataset or ""):
            raise ERDDAPError("Invalid ERDDAP dataset identifier.")
        return dataset

    def _url(self, path: str, **params: Any) -> str:
        query = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
        return f"{self.base_url}/{path.lstrip('/')}" + (f"?{query}" if query else "")

    def _default_fetcher(self, url: str) -> bytes:
        request = urllib.request.Request(url, headers={"User-Agent": "SacoCoastWatch-LIVE-001/1.0", "Accept": "*/*"})
        with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
            return response.read()

    def _fetch_bytes(self, url: str, accept: str = "*/*") -> tuple[bytes, dict[str, Any]]:
        now = self.clock()
        cached = self._cache.get(url)
        if cached:
            cached_at, body, provenance = cached
            if self.cache_ttl_seconds and (now - cached_at).total_seconds() <= self.cache_ttl_seconds:
                self._cache.move_to_end(url)
                return body, {**provenance, "cache": "hit"}
            self._cache.pop(url, None)

        last_error: Exception | None = None
        for attempt in range(self.retries + 1):
            try:
                if self.fetcher:
                    body = self.fetcher(url)
                else:
                    request = urllib.request.Request(url, headers={"User-Agent": "SacoCoastWatch-LIVE-001/1.0", "Accept": accept})
                    with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                        body = response.read()
                if not isinstance(body, (bytes, bytearray)):
                    raise ERDDAPError("Injected ERDDAP fetcher must return bytes.")
                body = bytes(body)
                provenance = {"url": url, "retrieved_at": iso(now), "sha256": hashlib.sha256(body).hexdigest(), "cache": "miss", "attempt": attempt + 1}
                self._cache[url] = (now, body, provenance)
                self._cache.move_to_end(url)
                while len(self._cache) > self.max_cache_items:
                    self._cache.popitem(last=False)
                return body, provenance
            except urllib.error.HTTPError as exc:
                last_error = exc
                retryable = exc.code == 429 or 500 <= exc.code <= 599
                if not retryable or attempt >= self.retries:
                    break
                retry_after = None
                if exc.headers:
                    try:
                        retry_after = float(exc.headers.get("Retry-After"))
                    except (TypeError, ValueError):
                        retry_after = None
                self.sleeper(min(4.0, retry_after if retry_after is not None else self.backoff_seconds * (2 ** attempt)))
            except (OSError, TimeoutError, ERDDAPError) as exc:
                last_error = exc
                if attempt >= self.retries:
                    break
                self.sleeper(min(4.0, self.backoff_seconds * (2 ** attempt)))
        raise ERDDAPError(f"ERDDAP request failed after retries: {type(last_error).__name__ if last_error else 'unknown'}") from last_error

    @staticmethod
    def _table(body: bytes, response_format: str) -> tuple[list[str], list[list[Any]]]:
        if response_format == "json":
            try:
                doc = json.loads(body.decode("utf-8"))
                table = doc.get("table") or {}
                columns, rows = table.get("columnNames"), table.get("rows")
            except (UnicodeDecodeError, json.JSONDecodeError, AttributeError) as exc:
                raise ERDDAPError("Malformed ERDDAP JSON response.") from exc
            if not isinstance(columns, list) or not isinstance(rows, list):
                raise ERDDAPError("ERDDAP JSON response is missing table columns or rows.")
            return [str(column) for column in columns], rows
        try:
            reader = csv.reader(io.StringIO(body.decode("utf-8-sig")))
            rows = list(reader)
        except (UnicodeDecodeError, csv.Error) as exc:
            raise ERDDAPError("Malformed ERDDAP CSV response.") from exc
        if not rows:
            return [], []
        return rows[0], rows[1:]

    def _table_result(self, url: str, body: bytes, provenance: dict[str, Any], response_format: str) -> dict[str, Any]:
        columns, rows = self._table(body, response_format)
        records = [dict(zip(columns, (_scalar(value) for value in row))) for row in rows if isinstance(row, (list, tuple)) and len(row) >= len(columns)]
        return {"columns": columns, "records": records, "response_format": response_format, "provenance": provenance}

    def discover_catalog(self, page_size: int = 1000, include_catalog_dataset: bool = False) -> dict[str, Any]:
        """Inventory all active datasets through ERDDAP's catalog endpoint."""
        if page_size < 1 or page_size > 1000:
            raise ERDDAPError("page_size must be between 1 and 1000.")
        all_records: list[dict[str, Any]] = []
        pages: list[dict[str, Any]] = []
        page = 1
        while True:
            url = self._url("info/index.json", page=page, itemsPerPage=page_size)
            body, provenance = self._fetch_bytes(url, "application/json")
            table = self._table_result(url, body, provenance, "json")
            rows = table["records"]
            pages.append({"page": page, "count": len(rows), "provenance": provenance})
            all_records.extend(rows)
            if len(rows) < page_size:
                break
            page += 1
        if not include_catalog_dataset:
            all_records = [row for row in all_records if row.get("Dataset ID") != "allDatasets"]
        return {"schema_version": 1, "source": "NERACOOS ERDDAP", "catalog_url": self._url("info/index.json"), "dataset_count": len(all_records), "pages": pages, "datasets": all_records}

    def get_metadata(self, dataset: str) -> dict[str, Any]:
        dataset = self._validate_dataset(dataset)
        url = self._url(f"info/{dataset}/index.json")
        body, provenance = self._fetch_bytes(url, "application/json")
        table = self._table_result(url, body, provenance, "json")
        variables: list[str] = []
        attributes: dict[str, dict[str, Any]] = {}
        for row in table["records"]:
            variable = str(row.get("Variable Name") or "")
            row_type = str(row.get("Row Type") or "")
            attr = str(row.get("Attribute Name") or "")
            if row_type == "variable" and variable and variable not in variables:
                variables.append(variable)
            if row_type == "attribute" and variable and attr:
                attributes.setdefault(variable, {})[attr] = row.get("Value")
        return {"schema_version": 1, "dataset": dataset, "url": url, "provenance": provenance, "variables": variables, "attributes": attributes, "raw_records": table["records"]}

    def discover_variables(self, dataset: str) -> list[str]:
        return self.get_metadata(dataset)["variables"]

    def _query_url(self, service: str, dataset: str, variables: Iterable[str] | str | None, constraints: Iterable[str] | None, response_format: str) -> str:
        dataset = self._validate_dataset(dataset)
        if service not in {"tabledap", "griddap"}:
            raise ERDDAPError("Unsupported ERDDAP service.")
        suffix = {"json": "json", "csv": "csv", "netcdf": "nc"}.get(response_format)
        if suffix is None:
            raise ERDDAPError("response_format must be json, csv, or netcdf.")
        path = f"{service}/{dataset}.{suffix}"
        if service == "griddap":
            expression = str(variables or "")
            if constraints:
                expression += "&" + "&".join(str(item) for item in constraints)
            return f"{self.base_url}/{path}?{expression}" if expression else f"{self.base_url}/{path}"
        if isinstance(variables, str):
            select = variables
        else:
            select = ",".join(variables or [])
        query = urllib.parse.quote(select, safe=",()")
        if constraints:
            query += "&" + "&".join(urllib.parse.quote(str(item), safe="=><!:+-_.()'\"") for item in constraints)
        return f"{self.base_url}/{path}?{query}" if query else f"{self.base_url}/{path}"

    def query_tabledap(self, dataset: str, variables: Iterable[str] | str, constraints: Iterable[str] | None = None, response_format: str = "json") -> dict[str, Any]:
        url = self._query_url("tabledap", dataset, variables, constraints, response_format)
        body, provenance = self._fetch_bytes(url, "application/json" if response_format == "json" else "text/csv")
        if response_format == "netcdf":
            return {"schema_version": 1, "dataset": dataset, "response_format": response_format, "bytes": len(body), "provenance": provenance}
        result = self._table_result(url, body, provenance, response_format)
        return {"schema_version": 1, "dataset": dataset, "url": url, **result}

    def query_griddap(self, dataset: str, expression: str, response_format: str = "csv") -> dict[str, Any]:
        url = self._query_url("griddap", dataset, expression, None, response_format)
        body, provenance = self._fetch_bytes(url, "application/octet-stream" if response_format == "netcdf" else "text/csv")
        if response_format == "netcdf":
            return {"schema_version": 1, "dataset": dataset, "response_format": response_format, "bytes": len(body), "provenance": provenance}
        result = self._table_result(url, body, provenance, response_format)
        return {"schema_version": 1, "dataset": dataset, "url": url, **result}

    @staticmethod
    def normalize_records(records: Iterable[dict[str, Any]], time_field: str = "time", dedupe_fields: Iterable[str] = ("station", "stationID", "latitude", "longitude")) -> list[dict[str, Any]]:
        normalized: list[dict[str, Any]] = []
        for source in records:
            row = dict(source)
            timestamp = _source_time(row.get(time_field))
            if not timestamp:
                continue
            if time_field != "observation_time_utc":
                row.pop(time_field, None)
            row["observation_time_utc"] = iso(timestamp)
            normalized.append(row)
        seen: dict[tuple[Any, ...], dict[str, Any]] = {}
        for row in normalized:
            key = (row["observation_time_utc"],) + tuple(row.get(field) for field in dedupe_fields if field in row)
            seen[key] = row
        return sorted(seen.values(), key=lambda row: row["observation_time_utc"])

    @staticmethod
    def filter_quality_control(records: Iterable[dict[str, Any]], accepted_values: Iterable[Any] = (1, 2), qc_fields: Iterable[str] | None = None) -> list[dict[str, Any]]:
        accepted = {str(value).lower() for value in accepted_values}
        filtered: list[dict[str, Any]] = []
        for row in records:
            fields = list(qc_fields or [key for key in row if any(token in key.lower() for token in ("_qc", "qartod", "quality_flag"))])
            reject = False
            for field in fields:
                if field not in row or row[field] is None:
                    continue
                value = str(row[field]).strip().lower()
                if value not in accepted and value not in {"pass", "good"}:
                    reject = True
                    break
            if not reject:
                filtered.append(dict(row))
        return filtered

    @staticmethod
    def _freshness(records: list[dict[str, Any]], retrieved_at: dt.datetime, max_age_seconds: int | None) -> dict[str, Any]:
        observed = max((_source_time(row.get("observation_time_utc")) for row in records), default=None)
        age = (retrieved_at - observed).total_seconds() if observed else None
        status = "unknown" if observed is None else ("future_dated" if age < -300 else ("fresh" if max_age_seconds is None or age <= max_age_seconds else "stale"))
        return {"status": status, "observed_at": iso(observed), "age_seconds": round(age, 3) if age is not None else None, "max_age_seconds": max_age_seconds}

    def query_normalized(self, dataset: str, variables: Iterable[str] | str, constraints: Iterable[str] | None = None, *, response_format: str = "json", time_field: str = "time", max_age_seconds: int | None = 7200, qc_fields: Iterable[str] | None = None) -> dict[str, Any]:
        retrieved_at = self.clock()
        try:
            raw = self.query_tabledap(dataset, variables, constraints, response_format)
            rows = self.filter_quality_control(raw.get("records", []), qc_fields=qc_fields)
            rows = self.normalize_records(rows, time_field=time_field)
            freshness = self._freshness(rows, retrieved_at, max_age_seconds)
            status = "available" if rows and freshness["status"] not in {"stale", "future_dated"} else ("stale" if rows else "missing")
            return {"schema_version": 1, "dataset": dataset, "source_status": {"status": status, "detail": None if rows else "No usable records returned."}, "retrieved_at": iso(retrieved_at), "freshness": freshness, "records": rows, "record_count": len(rows), "provenance": raw.get("provenance")}
        except ERDDAPError as exc:
            return {"schema_version": 1, "dataset": dataset, "source_status": {"status": "unavailable", "detail": str(exc)}, "retrieved_at": iso(retrieved_at), "freshness": {"status": "unknown"}, "records": [], "record_count": 0}

    def query_incremental(self, dataset: str, variables: Iterable[str] | str, cursor: Any | None, until: Any | None = None, **kwargs: Any) -> dict[str, Any]:
        constraints = []
        if cursor is not None:
            constraints.append(f"time>{iso(_source_time(cursor)) or cursor}")
        if until is not None:
            constraints.append(f"time<={iso(_source_time(until)) or until}")
        return self.query_normalized(dataset, variables, constraints, **kwargs)

    def historical_backfill(self, dataset: str, variables: Iterable[str] | str, start: Any, end: Any, *, chunk_hours: int = 24, max_chunks: int = 366, **kwargs: Any) -> dict[str, Any]:
        begin, finish = _source_time(start), _source_time(end)
        if not begin or not finish or finish <= begin or chunk_hours < 1:
            raise ERDDAPError("Backfill requires a valid increasing time range and positive chunk size.")
        chunks: list[dict[str, Any]] = []
        all_rows: list[dict[str, Any]] = []
        cursor = begin
        while cursor < finish and len(chunks) < max_chunks:
            chunk_end = min(finish, cursor + dt.timedelta(hours=chunk_hours))
            result = self.query_normalized(dataset, variables, [f"time>={iso(cursor)}", f"time<{iso(chunk_end)}"], **kwargs)
            chunks.append({"start": iso(cursor), "end": iso(chunk_end), "status": result["source_status"], "record_count": result["record_count"], "provenance": result.get("provenance")})
            all_rows.extend(result["records"])
            cursor = chunk_end
        deduped = self.normalize_records(all_rows, time_field="observation_time_utc")
        return {"schema_version": 1, "dataset": dataset, "start": iso(begin), "end": iso(finish), "chunks": chunks, "records": deduped, "record_count": len(deduped), "truncated": cursor < finish}

