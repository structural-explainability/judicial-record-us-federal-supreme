"""Citation record construction and validation.

A citation record represents a reference from an opinion or decision to a
cited authority. Citation records identify the citing record and the cited
authority. They do not imply that the citing record relied on the cited
authority — that assertion belongs in a dependency record.

Conforms to:
- JR.CITATION.RECORD

The separation between citation and dependency is preserved by maintaining
citation_record and dependency_record as distinct record types. See
records/dependencies.py for dependency records.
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
    KIND_CITATION,
    KIND_SOURCE,
    KIND_SPAN,
    validate_identifier,
)
from judicial_record_us_federal_supreme.records.models.citation_record import (
    CitationRecord,
)

# Controlled vocabulary for citation types in the judicial domain.
CITATION_TYPE_VALUES = frozenset(
    {
        "case",
        "statute",
        "constitutional-provision",
        "regulation",
        "treatise",
        "law-review-article",
        "restatement",
        "secondary-source",
        "rule-of-procedure",
        "executive-order",
        "international-instrument",
    }
)


SCHEMA_ID = "judicial-record-part-citations-1"


def citations_from_toml(toml_data: dict[str, Any]) -> tuple[CitationRecord, ...]:
    """Construct citation records from parsed citations.toml data.

    Args:
        toml_data: Parsed TOML data with a "citations" array.

    Returns:
        Tuple of constructed citation records.

    Raises:
        ValueError: If schema is missing or unrecognized, or if any citation
            record fails validation.
    """
    validate_schema(toml_data, SCHEMA_ID, "citations")

    raw_citations = toml_data.get("citations", [])
    if not isinstance(raw_citations, list):
        raise ValueError("Expected 'citations' to be an array in citations.toml")

    return tuple(citation_from_dict(raw) for raw in raw_citations)


def citation_from_dict(raw: dict[str, Any]) -> CitationRecord:
    """Construct a single citation record from a TOML dictionary.

    Args:
        raw: One entry from the "citations" array in citations.toml.

    Returns:
        Constructed citation record.

    Raises:
        ValueError: If required fields are missing or invalid.
    """
    require_fields(
        raw,
        (
            "id",
            "record_slug",
            "source_id",
            "cited_work",
            "citation_text",
            "citation_type",
        ),
        "Citation",
    )

    citation = CitationRecord(
        id=raw["id"],
        record_slug=raw["record_slug"],
        source_id=raw["source_id"],
        cited_work=raw["cited_work"],
        citation_text=raw["citation_text"],
        citation_type=raw["citation_type"],
        source_span_id=raw.get("source_span_id"),
        status=raw.get("status", "draft"),
        notes=raw.get("notes"),
    )

    validate_citation(citation)

    return citation


def validate_citation(citation: CitationRecord) -> None:
    """Validate a citation record against domain constraints.

    Args:
        citation: Citation record to validate.

    Raises:
        ValueError: If any field is invalid.
    """
    validate_identifier(citation.id, KIND_CITATION)
    validate_identifier(citation.source_id, KIND_SOURCE)

    if citation.source_span_id is not None:
        validate_identifier(citation.source_span_id, KIND_SPAN)

    if citation.citation_type not in CITATION_TYPE_VALUES:
        raise ValueError(
            f"Invalid citation_type {citation.citation_type!r} in {citation.id}. "
            f"Must be one of: {sorted(CITATION_TYPE_VALUES)}"
        )

    if citation.status not in REVIEW_STATUS_VALUES:
        raise ValueError(
            f"Invalid status {citation.status!r} in {citation.id}. "
            f"Must be one of: {sorted(REVIEW_STATUS_VALUES)}"
        )

    if not citation.cited_work.strip():
        raise ValueError(f"Citation cited_work must not be empty in {citation.id}")

    if not citation.citation_text.strip():
        raise ValueError(f"Citation citation_text must not be empty in {citation.id}")

    if not citation.record_slug.strip():
        raise ValueError(f"Citation record_slug must not be empty in {citation.id}")

    _check_no_dependency_fields(citation)


def citation_to_export_dict(citation: CitationRecord) -> dict[str, Any]:
    """Serialize a citation record for export.

    Args:
        citation: Citation record to serialize.

    Returns:
        Dictionary suitable for inclusion in an export bundle.
    """
    payload = asdict(citation)

    # Add record-type discriminator and conformance information for the verifier.
    payload["record_type"] = "citation_record"
    payload["conforms_to"] = ["JR.CITATION.RECORD"]

    return strip_none(payload)


def citations_to_export_list(
    citations: tuple[CitationRecord, ...],
) -> list[dict[str, Any]]:
    """Serialize a collection of citation records for export.

    Args:
        citations: Citation records to serialize.

    Returns:
        List of dictionaries suitable for inclusion in an export bundle.
    """
    return [citation_to_export_dict(citation) for citation in citations]


def _check_no_dependency_fields(citation: CitationRecord) -> None:
    """Check that the citation record does not carry dependency-bearing fields.

    Citation records and dependency records must remain distinguishable.
    A citation record that carried a "depended_on" field or a "dependency_basis"
    field would collapse the two record types.

    This is a defensive check at the construction layer. The verifier performs
    the corresponding check (SVJR.CHECK.CITATION_DEPENDENCY_SEPARATION) at the
    export-bundle layer.

    Args:
        citation: Citation record to check.

    Raises:
        ValueError: If the record carries dependency-bearing fields.
    """
    # The dataclass schema doesn't permit dependency fields by construction,
    # so this check is a safeguard against future field additions that would
    # violate the separation. It examines the dataclass payload for any
    # unexpected field names that suggest dependency semantics.
    dependency_field_names = {
        "depended_on_id",
        "dependency_basis",
        "asserting_actor",
    }

    payload = asdict(citation)
    leaked = dependency_field_names & set(payload.keys())
    if leaked:
        raise ValueError(
            f"Citation {citation.id} carries dependency-bearing fields: {sorted(leaked)}. "
            f"Citation records and dependency records must remain distinct."
        )
