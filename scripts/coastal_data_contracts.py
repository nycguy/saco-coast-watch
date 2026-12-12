"""Small, dependency-free validation helpers for cross-source coastal data."""
from __future__ import annotations

class ContractError(ValueError):
    """Raised when a record cannot be safely interpreted."""


HISTORICAL_SCHEMA_VERSION = 1
HISTORICAL_DATA_ROLES = {"measured_observation", "astronomical_prediction", "derived_statistic"}
HISTORICAL_SOURCES = {"NOAA CO-OPS", "USGS", "NDBC/NCEI"}


def require_record(record: dict) -> None:
    required = ("source_id", "station_id", "observation_time_utc", "retrieved_at_utc", "value", "unit", "vertical_reference", "quality_state", "provenance_ref", "data_role", "version")
    missing = [key for key in required if key not in record]
    if missing:
        raise ContractError("record missing required fields: " + ", ".join(missing))
    if not record["source_id"] or not record["station_id"] or not record["provenance_ref"]:
        raise ContractError("source, station and provenance identity are required")
    if not record["vertical_reference"] or str(record["vertical_reference"]).lower() in {"unknown", "unlabeled", "n/a"}:
        raise ContractError("vertical reference must be explicit")
    if record["data_role"] not in {"measured", "predicted", "modeled", "derived", "reported"}:
        raise ContractError("unsupported data role")


def ensure_compatible(left: dict, right: dict, operation: str = "comparison") -> None:
    require_record(left)
    require_record(right)
    if left["unit"] != right["unit"] and operation in {"subtract", "comparison"}:
        raise ContractError(f"unit mismatch for {operation}: {left['unit']} vs {right['unit']}")
    if left["vertical_reference"] != right["vertical_reference"]:
        raise ContractError(f"vertical datum mismatch for {operation}: {left['vertical_reference']} vs {right['vertical_reference']}")
    if left["data_role"] == "measured" and right["data_role"] == "modeled" and operation == "subtract":
        raise ContractError("measured and modeled values require an explicit derived contract")


def ensure_portland_camp_ellis_safe(portland: dict, camp_ellis: dict, operation: str = "subtract") -> None:
    ensure_compatible(portland, camp_ellis, operation)


def require_historical_record(record: dict) -> None:
    """Validate a row in the public historical export contract.

    The contract keeps source-native measurements usable without implying that
    unlike vertical references or offshore wave roles can be compared.
    """
    required = ("source", "station_id", "observed_at", "value", "unit", "vertical_reference", "quality_state", "data_role", "source_file")
    missing = [key for key in required if key not in record]
    if missing:
        raise ContractError("historical record missing required fields: " + ", ".join(missing))
    if record["source"] not in HISTORICAL_SOURCES:
        raise ContractError("unsupported historical source: " + str(record["source"]))
    if not record["station_id"] or not record["observed_at"] or not record["source_file"]:
        raise ContractError("historical source, station, time and source-file identity are required")
    if not record["unit"] or not record["vertical_reference"] or not record["quality_state"]:
        raise ContractError("historical unit, vertical reference and quality state are required")
    if record["data_role"] not in HISTORICAL_DATA_ROLES:
        raise ContractError("unsupported historical data role: " + str(record["data_role"]))
    if record["source"] == "NOAA CO-OPS" and record["vertical_reference"] != "MLLW":
        raise ContractError("NOAA Portland records must declare MLLW")
    if record["source"] == "USGS" and "native gage" not in str(record["vertical_reference"]).lower():
        raise ContractError("USGS Camp Ellis records must retain the native gage reference")
    if record["source"] == "NDBC/NCEI" and "offshore" not in str(record["vertical_reference"]).lower():
        raise ContractError("NDBC records must retain the offshore observation role")


def require_historical_export_manifest(manifest: dict) -> None:
    """Validate the small JSON sidecar that describes the compressed export."""
    export = manifest.get("export") if isinstance(manifest, dict) else None
    required = ("path", "bytes", "sha256", "row_count", "compression", "columns")
    if not isinstance(export, dict) or any(key not in export for key in required):
        raise ContractError("historical export manifest is incomplete")
    if export["compression"] != "gzip" or not str(export["path"]).endswith(".csv.gz"):
        raise ContractError("historical export must be a gzip CSV")
    if int(export["bytes"]) <= 0 or int(export["row_count"]) <= 0 or len(str(export["sha256"])) != 64:
        raise ContractError("historical export size, row count or hash is invalid")
    if manifest.get("restricted_une_included") is not False:
        raise ContractError("restricted UNE material must be excluded from the public export")
