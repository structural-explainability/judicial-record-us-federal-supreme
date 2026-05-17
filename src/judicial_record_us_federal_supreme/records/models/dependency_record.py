"""DependencyRecord data structure for judicial records.

Records are constructed from TOML
data by the record-type-specific modules in this package.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class DependencyRecord:
    """Declared reliance of one record on another.

    Mirrors the AR.DEPENDENCY.RECORD and JR.DEPENDENCY.RECORD types.

    Attributes:
        id: Stable dependency identifier.
        record_slug: Record directory slug.
        dependent_id: Identifier of the dependent record.
        depended_on_id: Identifier of the depended-on record.
        basis: Stated basis for the asserted reliance.
        asserting_actor: Identifier of the curator or framework asserting the dependency.
        source_span_id: Optional source span supporting the dependency.
        status: Review status of the dependency record.
        notes: Optional curator notes.
    """

    id: str
    record_slug: str
    dependent_id: str
    depended_on_id: str
    basis: str
    asserting_actor: str
    source_span_id: str | None = None
    status: str = "draft"
    notes: str | None = None
