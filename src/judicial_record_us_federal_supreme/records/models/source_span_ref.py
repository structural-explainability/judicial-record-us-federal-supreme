"""SourceSpanRef data structure for judicial records.

Records are constructed from TOML
data by the record-type-specific modules in this package.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class SourceSpanRef:
    """Reference to a specific location within a source.

    Mirrors the JR.SOURCE_SPAN.REFERENCE record type.

    Attributes:
        id: Stable source span identifier.
        source_id: Source identifier the span belongs to.
        location_type: Type of location (paragraph, page, section, etc.).
        location_value: Value of the location (e.g., "12" for paragraph 12).
        excerpt: Optional excerpt from the referenced location.
    """

    id: str
    source_id: str
    location_type: str
    location_value: str
    excerpt: str | None = None
