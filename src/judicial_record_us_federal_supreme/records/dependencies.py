"""Dependency record construction and validation.

A dependency record represents declared reliance of one or more judicial
records on a cited authority through a specific source. Dependency records
identify the originating source, the grounding citation, the kind of
dependency relationship, and the records the dependency supports. They do
not imply that the cited authority is correct, legitimate, or binding, or
that the supporting records are valid.

The distinction from citation records is load-bearing: a citation records
that a reference was made; a dependency records that one or more judicial
records rely on that citation in a declared way. Citation and dependency
records must remain distinct.

Conforms to:
- AR.DEPENDENCY.RECORD
- JR.DEPENDENCY.RECORD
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
    KIND_DEPENDENCY,
    KIND_SOURCE,
    validate_identifier,
)
from judicial_record_us_federal_supreme.records.models.dependency_record import (
    DependencyRecord,
)

# Controlled vocabulary for dependency types in the judicial domain.
DEPENDENCY_TYPE_VALUES = frozenset(
    {
        "constitutional-authority",
        "statutory-authority",
        "regulatory-authority",
        "precedent-binding",
        "precedent-persuasive",
        "precedent-context",
        "doctrinal-foundation",
        "procedural-rule",
        "secondary-support",
    }
)


SCHEMA_ID = "judicial-record-part-dependencies-1"


def dependencies_from_toml(toml_data: dict[str, Any]) -> tuple[DependencyRecord, ...]:
    """Construct dependency records from parsed dependencies.toml data.

    Args:
        toml_data: Parsed TOML data with a "dependencies" array.

    Returns:
        Tuple of constructed dependency records.

    Raises:
        ValueError: If schema is missing or unrecognized, or if any dependency
            record fails validation.
    """
    validate_schema(toml_data, SCHEMA_ID, "dependencies")

    raw_dependencies = toml_data.get("dependencies", [])
    if not isinstance(raw_dependencies, list):
        raise ValueError("Expected 'dependencies' to be an array in dependencies.toml")

    return tuple(dependency_from_dict(raw) for raw in raw_dependencies)


def dependency_from_dict(raw: dict[str, Any]) -> DependencyRecord:
    """Construct a single dependency record from a TOML dictionary.

    Args:
        raw: One entry from the "dependencies" array in dependencies.toml.

    Returns:
        Constructed dependency record.

    Raises:
        ValueError: If required fields are missing or invalid.
    """
    require_fields(
        raw,
        (
            "id",
            "record_slug",
            "source_id",
            "citation_id",
            "dependency_type",
        ),
        "Dependency",
    )

    supports = raw.get("supports", [])
    if not isinstance(supports, list):
        raise ValueError(
            f"Dependency {raw.get('id', '<unknown>')} 'supports' must be an array"
        )

    dependency = DependencyRecord(
        id=raw["id"],
        record_slug=raw["record_slug"],
        source_id=raw["source_id"],
        citation_id=raw["citation_id"],
        dependency_type=raw["dependency_type"],
        supports=tuple(supports),
        status=raw.get("status", "draft"),
        notes=raw.get("notes"),
    )

    validate_dependency(dependency)

    return dependency


def validate_dependency(dependency: DependencyRecord) -> None:
    """Validate a dependency record against domain constraints.

    Args:
        dependency: Dependency record to validate.

    Raises:
        ValueError: If any field is invalid.
    """
    validate_identifier(dependency.id, KIND_DEPENDENCY)
    validate_identifier(dependency.source_id, KIND_SOURCE)
    validate_identifier(dependency.citation_id, KIND_CITATION)

    if dependency.dependency_type not in DEPENDENCY_TYPE_VALUES:
        raise ValueError(
            f"Invalid dependency_type {dependency.dependency_type!r} in {dependency.id}. "
            f"Must be one of: {sorted(DEPENDENCY_TYPE_VALUES)}"
        )

    if dependency.status not in REVIEW_STATUS_VALUES:
        raise ValueError(
            f"Invalid status {dependency.status!r} in {dependency.id}. "
            f"Must be one of: {sorted(REVIEW_STATUS_VALUES)}"
        )

    if not dependency.record_slug.strip():
        raise ValueError(f"Dependency record_slug must not be empty in {dependency.id}")

    _check_no_citation_fields(dependency)


def dependency_to_export_dict(dependency: DependencyRecord) -> dict[str, Any]:
    """Serialize a dependency record for export.

    Args:
        dependency: Dependency record to serialize.

    Returns:
        Dictionary suitable for inclusion in an export bundle.
    """
    payload = asdict(dependency)

    # Add record-type discriminator and conformance information for the verifier.
    payload["record_type"] = "dependency_record"
    payload["conforms_to"] = ["AR.DEPENDENCY.RECORD", "JR.DEPENDENCY.RECORD"]

    return strip_none(payload)


def dependencies_to_export_list(
    dependencies: tuple[DependencyRecord, ...],
) -> list[dict[str, Any]]:
    """Serialize a collection of dependency records for export.

    Args:
        dependencies: Dependency records to serialize.

    Returns:
        List of dictionaries suitable for inclusion in an export bundle.
    """
    return [dependency_to_export_dict(dependency) for dependency in dependencies]


def _check_no_citation_fields(dependency: DependencyRecord) -> None:
    """Check that the dependency record does not carry citation-defining fields.

    Dependency records and citation records must remain distinguishable.
    A dependency record may *reference* a citation through citation_id, but
    must not carry the citation's own defining fields (cited_work,
    citation_text, citation_type). Those fields belong only to the citation
    record itself.

    This is a defensive check at the construction layer. The verifier performs
    the corresponding check (SVJR.CHECK.CITATION_DEPENDENCY_SEPARATION) at the
    export-bundle layer.

    Args:
        dependency: Dependency record to check.

    Raises:
        ValueError: If the record carries citation-defining fields.
    """
    citation_defining_field_names = {
        "cited_work",
        "citation_text",
        # Note: citation_type is the field on citation_record. Dependency
        # records use dependency_type instead, so the names don't collide.
        # If a future schema change introduced citation_type to a dependency
        # record, that would be a collapse and the check would catch it.
        "citation_type",
    }

    payload = asdict(dependency)
    leaked = citation_defining_field_names & set(payload.keys())
    if leaked:
        raise ValueError(
            f"Dependency {dependency.id} carries citation-defining fields: {sorted(leaked)}. "
            f"Dependency records and citation records must remain distinct."
        )
