"""Source span reference construction and validation.

Source spans identify specific locations within source documents. They are
referenced by claim, holding, citation, dependency, and later-treatment
records to support pinpoint attribution.
"""

from dataclasses import dataclass
import re

# Controlled vocabulary for source span location types.
LOCATION_TYPE_VALUES = frozenset(
    {
        "paragraph",
        "page",
        "section",
        "footnote",
        "headnote",
        "syllabus",
        "opinion-body",
        "dissent",
        "concurrence",
        "majority",
        "per-curiam",
    }
)


_SPAN_ID_PATTERN = re.compile(r"^SPAN\.[A-Z0-9_]+(\.[A-Z0-9_]+)+\.[0-9]{3,}$")


@dataclass(frozen=True)
class SourceSpanComponents:
    """Components parsed from a source span identifier.

    Attributes:
        record_scope: Case scope segment (e.g., "BROWN").
        source_part: Source part segment (e.g., "OPINION").
        serial: Serial number (e.g., "001").
        full: The full identifier as parsed.
    """

    record_scope: str
    source_part: str
    serial: str
    full: str


def build_span_id(
    *,
    record_scope: str,
    source_part: str,
    serial: int,
) -> str:
    """Construct a source span identifier.

    Args:
        record_scope: Case scope segment (e.g., "BROWN").
        source_part: Source part segment (e.g., "OPINION").
        serial: Serial number for the span within the source.

    Returns:
        Source span identifier of the form SPAN.<scope>.<part>.<NNN>.

    Raises:
        ValueError: If scope or part contain invalid characters or serial is non-positive.
    """
    _validate_segment(record_scope, "record_scope")
    _validate_segment(source_part, "source_part")

    if serial < 1:
        raise ValueError(f"Serial must be positive: {serial}")

    return f"SPAN.{record_scope}.{source_part}.{serial:03d}"


def parse_span_id(span_id: str) -> SourceSpanComponents:
    """Parse a source span identifier into its components.

    Args:
        span_id: Source span identifier.

    Returns:
        Parsed components.

    Raises:
        ValueError: If the identifier does not match the source span pattern.
    """
    match = _SPAN_ID_PATTERN.match(span_id)
    if not match:
        raise ValueError(f"Invalid source span identifier: {span_id}")

    parts = span_id.split(".")
    # SPAN.<scope>.<part-segments...>.<serial>
    # Minimum: SPAN, scope, part, serial (4 parts)
    # The serial is always the last segment.
    if len(parts) < 4:
        raise ValueError(f"Invalid source span identifier: {span_id}")

    serial = parts[-1]
    record_scope = parts[1]
    source_part = ".".join(parts[2:-1])

    return SourceSpanComponents(
        record_scope=record_scope,
        source_part=source_part,
        serial=serial,
        full=span_id,
    )


def validate_location_type(location_type: str) -> None:
    """Validate that a location type is in the controlled vocabulary.

    Args:
        location_type: Location type string.

    Raises:
        ValueError: If the location type is not in LOCATION_TYPE_VALUES.
    """
    if location_type not in LOCATION_TYPE_VALUES:
        raise ValueError(
            f"Invalid location type {location_type!r}. "
            f"Must be one of: {sorted(LOCATION_TYPE_VALUES)}"
        )


def is_span_id(value: str) -> bool:
    """Return True if the string matches the source span identifier pattern."""
    return bool(_SPAN_ID_PATTERN.match(value))


def _validate_segment(segment: str, label: str) -> None:
    """Validate that an identifier segment uses allowed characters.

    Args:
        segment: Segment string to validate.
        label: Label for the segment (for error messages).

    Raises:
        ValueError: If the segment is empty or contains invalid characters.
    """
    if not segment:
        raise ValueError(f"{label} must not be empty")

    if not re.match(r"^[A-Z0-9_]+$", segment):
        raise ValueError(
            f"{label} must use uppercase letters, digits, and underscores only: {segment!r}"
        )
