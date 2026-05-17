"""HoldingRecord data structure for judicial records.

Records are constructed from TOML
data by the record-type-specific modules in this package.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class HoldingRecord:
    """Controlling determination of a decision.

    Mirrors the JR.HOLDING.RECORD type.

    Attributes:
        id: Stable holding identifier.
        record_slug: Record directory slug.
        source_id: Source from which the holding is drawn.
        source_span_id: Optional source span pinpoint reference.
        text: The holding text.
        status: Review status of the holding record.
        notes: Optional curator notes.
    """

    id: str
    record_slug: str
    source_id: str
    source_span_id: str | None
    text: str
    status: str
    notes: str | None = None
