"""Holding record helpers for Supreme Court judicial records.

Holding records describe legally operative propositions attributed to a case.

A holding record should identify the case, the proposition held, the grounding
citation or span, and any dependency records needed to support the holding.

OBS:
  Holdings are not free-floating claims. They should be grounded in a case
  record and supported by citation/provenance/dependency records as needed.
"""

from collections.abc import Mapping, Sequence
from typing import Any

from judicial_record_us_federal_supreme.records._common import (
    JsonObject,
    require_non_empty_string,
    require_optional_non_empty_string,
    require_string_sequence,
)
from judicial_record_us_federal_supreme.records.models.holding_record import (
    HoldingRecord,
)

# === DECLARE CONSTANTS ===

HOLDING_RECORD_TYPE = "JR.HOLDING.RECORD"

_ALLOWED_HOLDING_TYPES = {
    "rule",
    "standard",
    "test",
    "exception",
    "application",
    "jurisdictional_rule",
    "procedural_rule",
    "constitutional_rule",
    "statutory_rule",
    "interpretive_rule",
}

_ALLOWED_HOLDING_SCOPES = {
    "case_specific",
    "doctrinal",
    "jurisdictional",
    "procedural",
    "constitutional",
    "statutory",
    "interpretive",
}

_ALLOWED_CONFIDENCE_LEVELS = {
    "curated",
    "direct",
    "inferred",
    "provisional",
}


# === DECLARE EXPORTS ===

__all__ = [
    "HOLDING_RECORD_TYPE",
    "make_holding_record",
    "validate_holding_record",
]


# === RECORD CONSTRUCTION ===


def make_holding_record(
    *,
    record_id: str,
    case_record_id: str,
    holding_text: str,
    holding_type: str,
    holding_scope: str,
    confidence_level: str,
    grounding_citation_ids: Sequence[str],
    dependency_record_ids: Sequence[str],
    source_provenance_ids: Sequence[str],
    claim_record_ids: Sequence[str] | None = None,
    span_ids: Sequence[str] | None = None,
    legal_question: str | None = None,
    disposition_context: str | None = None,
    doctrinal_area: str | None = None,
    notes: str | None = None,
) -> HoldingRecord:
    """Create a holding record.

    Arguments:
        record_id: Stable holding record identifier.
        case_record_id: Case record that contains or supports the holding.
        holding_text: Curated statement of the holding.
        holding_type: Structural type of holding.
        holding_scope: Scope within which the holding operates.
        confidence_level: Curatorial confidence level for the holding.
        grounding_citation_ids: Citation records grounding the holding.
        dependency_record_ids: Dependency records needed by the holding.
        source_provenance_ids: Provenance records for supporting source material.
        claim_record_ids: Claim records associated with the holding.
        span_ids: Source text spans associated with the holding.
        legal_question: Legal question answered by the holding.
        disposition_context: Disposition context for the holding.
        doctrinal_area: Legal/doctrinal area, if identified.
        notes: Optional curatorial notes.

    Returns:
        A JSON-serializable holding record.
    """
    record: JsonObject = {
        "record_type": HOLDING_RECORD_TYPE,
        "record_id": record_id,
        "case_record_id": case_record_id,
        "holding_text": holding_text,
        "holding_type": holding_type,
        "holding_scope": holding_scope,
        "confidence_level": confidence_level,
        "grounding_citation_ids": list(grounding_citation_ids),
        "dependency_record_ids": list(dependency_record_ids),
        "source_provenance_ids": list(source_provenance_ids),
    }

    if claim_record_ids is not None:
        record["claim_record_ids"] = list(claim_record_ids)

    if span_ids is not None:
        record["span_ids"] = list(span_ids)

    optional_values = {
        "legal_question": legal_question,
        "disposition_context": disposition_context,
        "doctrinal_area": doctrinal_area,
        "notes": notes,
    }

    for key, value in optional_values.items():
        if value is not None:
            record[key] = value

    errors = validate_holding_record(record)
    if errors:
        joined = "\n".join(f"- {error}" for error in errors)
        raise ValueError(f"Invalid holding record:\n{joined}")

    return record


# === RECORD VALIDATION ===


def validate_holding_record(record: Mapping[str, Any]) -> list[str]:
    """Return validation errors for a holding record.

    Arguments:
        record: Candidate holding record.

    Returns:
        Validation error messages. An empty list means the record passed these
        structural checks.
    """
    errors: list[str] = []

    record_type = record.get("record_type")
    if record_type != HOLDING_RECORD_TYPE:
        errors.append(
            f"record_type must be {HOLDING_RECORD_TYPE!r}; got {record_type!r}."
        )

    _require_non_empty_string_field(errors, record, "record_id")
    _require_non_empty_string_field(errors, record, "case_record_id")
    _require_non_empty_string_field(errors, record, "holding_text")

    _require_enum_field(
        errors=errors,
        record=record,
        field_name="holding_type",
        allowed_values=_ALLOWED_HOLDING_TYPES,
    )
    _require_enum_field(
        errors=errors,
        record=record,
        field_name="holding_scope",
        allowed_values=_ALLOWED_HOLDING_SCOPES,
    )
    _require_enum_field(
        errors=errors,
        record=record,
        field_name="confidence_level",
        allowed_values=_ALLOWED_CONFIDENCE_LEVELS,
    )

    _require_string_sequence_field(errors, record, "grounding_citation_ids")
    _require_string_sequence_field(errors, record, "dependency_record_ids")
    _require_string_sequence_field(errors, record, "source_provenance_ids")

    for field_name in ("claim_record_ids", "span_ids"):
        if field_name in record:
            _require_string_sequence_field(errors, record, field_name)

    for field_name in (
        "legal_question",
        "disposition_context",
        "doctrinal_area",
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


def _require_enum_field(
    *,
    errors: list[str],
    record: Mapping[str, Any],
    field_name: str,
    allowed_values: set[str],
) -> None:
    """Append an error if a required enum field is missing or invalid."""
    value = record.get(field_name)

    if not isinstance(value, str) or not value.strip():
        errors.append(f"{field_name} must be a non-empty string.")
        return

    if value not in allowed_values:
        errors.append(
            f"{field_name} must be one of {sorted(allowed_values)!r}; got {value!r}."
        )
