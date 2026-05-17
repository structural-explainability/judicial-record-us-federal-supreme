"""Claim record construction and validation.

A claim record represents an assertion made within a judicial opinion.
Claim records reference the opinion in which the claim was made and the
source span where the claim text appears. They do not assert that the
claim is correct, binding, or controlling.

Conforms to:
- AR.CLAIM.RECORD
- JR.CLAIM.RECORD
"""

from dataclasses import asdict
from typing import Any

from judicial_record_us_federal_supreme.records._common import (
    require_fields,
    strip_none,
    validate_schema,
)
from judicial_record_us_federal_supreme.records.constants.review_status_values import (
    REVIEW_STATUS_VALUES,
)
from judicial_record_us_federal_supreme.records.identifiers import (
    KIND_CLAIM,
    KIND_SOURCE,
    KIND_SPAN,
    validate_identifier,
)
from judicial_record_us_federal_supreme.records.models.claim_record import ClaimRecord

# Controlled vocabulary for claim types in the judicial domain.
CLAIM_TYPE_VALUES = frozenset(
    {
        "judicial-claim",
        "constitutional-claim",
        "statutory-claim",
        "procedural-claim",
        "doctrinal-claim",
        "factual-claim",
    }
)


SCHEMA_ID = "judicial-record-part-claims-1"


def claims_from_toml(toml_data: dict[str, Any]) -> tuple[ClaimRecord, ...]:
    """Construct claim records from parsed claims.toml data.

    Args:
        toml_data: Parsed TOML data with a "claims" array.

    Returns:
        Tuple of constructed claim records.

    Raises:
        ValueError: If schema is missing or unrecognized, or if any claim
            record fails validation.
    """
    validate_schema(toml_data, SCHEMA_ID, "claims")

    raw_claims = toml_data.get("claims", [])
    if not isinstance(raw_claims, list):
        raise ValueError("Expected 'claims' to be an array in claims.toml")

    return tuple(claim_from_dict(raw) for raw in raw_claims)


def claim_from_dict(raw: dict[str, Any]) -> ClaimRecord:
    """Construct a single claim record from a TOML dictionary.

    Args:
        raw: One entry from the "claims" array in claims.toml.

    Returns:
        Constructed claim record.

    Raises:
        ValueError: If required fields are missing or invalid.
    """
    require_fields(
        raw,
        ("id", "record_slug", "source_id", "claim_type", "text", "status"),
        "Claim",
    )

    claim = ClaimRecord(
        id=raw["id"],
        record_slug=raw["record_slug"],
        source_id=raw["source_id"],
        source_span_id=raw.get("source_span_id"),
        claim_type=raw["claim_type"],
        text=raw["text"],
        status=raw["status"],
        notes=raw.get("notes"),
    )

    validate_claim(claim)

    return claim


def validate_claim(claim: ClaimRecord) -> None:
    """Validate a claim record against domain constraints.

    Args:
        claim: Claim record to validate.

    Raises:
        ValueError: If any field is invalid.
    """
    validate_identifier(claim.id, KIND_CLAIM)
    validate_identifier(claim.source_id, KIND_SOURCE)

    if claim.source_span_id is not None:
        validate_identifier(claim.source_span_id, KIND_SPAN)

    if claim.claim_type not in CLAIM_TYPE_VALUES:
        raise ValueError(
            f"Invalid claim_type {claim.claim_type!r} in {claim.id}. "
            f"Must be one of: {sorted(CLAIM_TYPE_VALUES)}"
        )

    if claim.status not in REVIEW_STATUS_VALUES:
        raise ValueError(
            f"Invalid status {claim.status!r} in {claim.id}. "
            f"Must be one of: {sorted(REVIEW_STATUS_VALUES)}"
        )

    if not claim.text.strip():
        raise ValueError(f"Claim text must not be empty in {claim.id}")

    if not claim.record_slug.strip():
        raise ValueError(f"Claim record_slug must not be empty in {claim.id}")


def claim_to_export_dict(claim: ClaimRecord) -> dict[str, Any]:
    """Serialize a claim record for export.

    Args:
        claim: Claim record to serialize.

    Returns:
        Dictionary suitable for inclusion in an export bundle.
    """
    payload = asdict(claim)

    # Add record-type discriminator and conformance information for the verifier.
    payload["record_type"] = "claim_record"
    payload["conforms_to"] = ["AR.CLAIM.RECORD", "JR.CLAIM.RECORD"]

    return strip_none(payload)


def claims_to_export_list(
    claims: tuple[ClaimRecord, ...],
) -> list[dict[str, Any]]:
    """Serialize a collection of claim records for export.

    Args:
        claims: Claim records to serialize.

    Returns:
        List of dictionaries suitable for inclusion in an export bundle.
    """
    return [claim_to_export_dict(claim) for claim in claims]
