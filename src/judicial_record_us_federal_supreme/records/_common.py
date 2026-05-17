"""_common.py - Shared helpers for record-type-specific modules.

These functions are used by every record-type module in this package
(claims, citations, holdings, dependencies, later_treatment, provenance).
They encapsulate patterns that are independent of any specific record type.
"""

from typing import Any


def validate_schema(
    toml_data: dict[str, Any], expected_schema: str, label: str
) -> None:
    """Validate the schema declaration in a parsed TOML file.

    Args:
        toml_data: Parsed TOML data.
        expected_schema: The expected schema identifier (e.g., "judicial-record-part-claims-1").
        label: Label for the record part (e.g., "claims", "citations") for error messages.

    Raises:
        ValueError: If the schema is missing or does not match the expected value.
    """
    declared = toml_data.get("schema")
    if declared != expected_schema:
        raise ValueError(
            f"Unexpected {label} schema: got {declared!r}, expected {expected_schema!r}"
        )


def require_fields(
    raw: dict[str, Any],
    fields: tuple[str, ...],
    record_label: str,
) -> None:
    """Require that a dictionary contains the named fields.

    Args:
        raw: Dictionary to check.
        fields: Required field names.
        record_label: Label for the record kind (e.g., "Claim", "Citation") for error messages.

    Raises:
        ValueError: If any required field is missing.
    """
    missing = [name for name in fields if name not in raw]
    if missing:
        identifier = raw.get("id", "<unknown>")
        raise ValueError(
            f"{record_label} {identifier} is missing required fields: {missing}"
        )


def strip_none(payload: dict[str, Any]) -> dict[str, Any]:
    """Remove keys whose values are None.

    Args:
        payload: Dictionary to filter.

    Returns:
        Dictionary with None-valued keys removed.
    """
    return {key: value for key, value in payload.items() if value is not None}
