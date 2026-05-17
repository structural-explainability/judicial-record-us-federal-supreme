"""ClaimRecord data structure for judicial records.

Records are constructed from TOML
data by the record-type-specific modules in this package.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ClaimRecord:
    """Assertion drawn from a judicial source.

    Mirrors the AR.CLAIM.RECORD type as applied in the judicial domain.

    Attributes:
        id: Stable claim identifier.
        record_slug: Record directory slug.
        source_id: Source from which the claim is drawn.
        source_span_id: Optional source span pinpoint reference.
        claim_type: Declared claim type.
        text: The claim text.
        status: Review status of the claim record.
        notes: Optional curator notes.
    """

    id: str
    record_slug: str
    source_id: str
    source_span_id: str | None
    claim_type: str
    text: str
    status: str
    notes: str | None = None
