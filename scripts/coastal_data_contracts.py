"""Small, dependency-free validation helpers for cross-source coastal data."""
from __future__ import annotations

class ContractError(ValueError):
    """Raised when a record cannot be safely interpreted."""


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
