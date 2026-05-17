"""Provenance record helpers for Supreme Court judicial records.

Provenance records describe where a record came from and how it was obtained or
normalized. They do not decide whether the legal content is correct.

OBS:
  Provenance is intentionally distinct from citation, claim, dependency, and
  conformance logic.
"""

from collections.abc import Mapping, Sequence
from typing import Any

from judicial_record_us_federal_supreme.records._common import (
    JsonObject,
    require_non_empty_string,
    require_optional_non_empty_string,
    require_string_sequence,
)

# === DECLARE CONSTANTS ===

PROVENANCE_RECORD_TYPE = "JR.PROVENANCE.RECORD"

_ALLOWED_SOURCE_ROLES = {
    "authoritative_source",
    "primary_source",
    "secondary_source",
    "curatorial_source",
    "derived_source",
}

_ALLOWED_ACCESS_METHODS = {
    "manual_review",
    "download",
    "api",
    "repository_checkout",
    "local_fixture",
}

_ALLOWED_NORMALIZATION_LEVELS = {
    "none",
    "format_only",
    "field_mapping",
    "curated",
}


# === DECLARE EXPORTS ===

__all__ = [
    "PROVENANCE_RECORD_TYPE",
    "make_provenance_record",
    "validate_provenance_record",
]


# === RECORD CONSTRUCTION ===


def make_provenance_record(
    *,
    record_id: str,
    source_id: str,
    source_role: str,
    access_method: str,
    normalization_level: str,
    supports_record_ids: Sequence[str],
    source_label: str | None = None,
    source_url: str | None = None,
    source_version: str | None = None,
    retrieved_at: str | None = None,
    normalized_at: str | None = None,
    normalized_by: str | None = None,
    notes: str | None = None,
) -> JsonObject:
    """Create a provenance record.

    Arguments:
        record_id: Stable provenance record identifier.
        source_id: Stable identifier for the originating source.
        source_role: Role the source plays in the record system.
        access_method: How the source was accessed.
        normalization_level: Degree of normalization applied.
        supports_record_ids: Records supported by this provenance entry.
        source_label: Human-readable source label.
        source_url: URL for the source, when applicable.
        source_version: Source version, snapshot, release, or revision.
        retrieved_at: Retrieval timestamp, if known.
        normalized_at: Normalization timestamp, if known.
        normalized_by: Person, process, or tool responsible for normalization.
        notes: Optional curatorial notes.

    Returns:
        A JSON-serializable provenance record.
    """
    record = {
        "record_type": PROVENANCE_RECORD_TYPE,
        "record_id": record_id,
        "source_id": source_id,
        "source_role": source_role,
        "access_method": access_method,
        "normalization_level": normalization_level,
        "supports_record_ids": list(supports_record_ids),
    }

    optional_values = {
        "source_label": source_label,
        "source_url": source_url,
        "source_version": source_version,
        "retrieved_at": retrieved_at,
        "normalized_at": normalized_at,
        "normalized_by": normalized_by,
        "notes": notes,
    }

    for key, value in optional_values.items():
        if value is not None:
            record[key] = value

    validate_provenance_record(record)
    return record


# === RECORD VALIDATION ===


def validate_provenance_record(record: Mapping[str, Any]) -> list[str]:
    """Return validation errors for a provenance record.

    Arguments:
        record: Candidate provenance record.

    Returns:
        Validation error messages. An empty list means the record passed these
        structural checks.
    """
    errors: list[str] = []

    record_type = record.get("record_type")
    if record_type != PROVENANCE_RECORD_TYPE:
        errors.append(
            f"record_type must be {PROVENANCE_RECORD_TYPE!r}; got {record_type!r}."
        )

    _require_non_empty_string_field(errors, record, "record_id")
    _require_non_empty_string_field(errors, record, "source_id")

    source_role = record.get("source_role")
    if not isinstance(source_role, str) or not source_role.strip():
        errors.append("source_role must be a non-empty string.")
    elif source_role not in _ALLOWED_SOURCE_ROLES:
        errors.append(
            "source_role must be one of "
            f"{sorted(_ALLOWED_SOURCE_ROLES)!r}; got {source_role!r}."
        )

    access_method = record.get("access_method")
    if not isinstance(access_method, str) or not access_method.strip():
        errors.append("access_method must be a non-empty string.")
    elif access_method not in _ALLOWED_ACCESS_METHODS:
        errors.append(
            "access_method must be one of "
            f"{sorted(_ALLOWED_ACCESS_METHODS)!r}; got {access_method!r}."
        )

    normalization_level = record.get("normalization_level")
    if not isinstance(normalization_level, str) or not normalization_level.strip():
        errors.append("normalization_level must be a non-empty string.")
    elif normalization_level not in _ALLOWED_NORMALIZATION_LEVELS:
        errors.append(
            "normalization_level must be one of "
            f"{sorted(_ALLOWED_NORMALIZATION_LEVELS)!r}; "
            f"got {normalization_level!r}."
        )

    _require_string_sequence_field(errors, record, "supports_record_ids")

    for field_name in (
        "source_label",
        "source_url",
        "source_version",
        "retrieved_at",
        "normalized_at",
        "normalized_by",
        "notes",
    ):
        _require_optional_non_empty_string_field(errors, record, field_name)

    return errors


# === LOCAL VALIDATION HELPERS ===


def _require_non_empty_string_field(
    errors: list[str],
    record: Mapping[str, Any],
    field_name: str,
) -> None:
    """Append an error if a required string field is missing or empty."""
    value = record.get(field_name)
    try:
        require_non_empty_string(value, field_name)
    except ValueError as exc:
        errors.append(str(exc))


def _require_optional_non_empty_string_field(
    errors: list[str],
    record: Mapping[str, Any],
    field_name: str,
) -> None:
    """Append an error if an optional string field is present but empty."""
    value = record.get(field_name)
    try:
        require_optional_non_empty_string(value, field_name)
    except ValueError as exc:
        errors.append(str(exc))


def _require_string_sequence_field(
    errors: list[str],
    record: Mapping[str, Any],
    field_name: str,
) -> None:
    """Append an error if a required string sequence is missing or invalid."""
    value = record.get(field_name)
    try:
        require_string_sequence(value, field_name)
    except ValueError as exc:
        errors.append(str(exc))
