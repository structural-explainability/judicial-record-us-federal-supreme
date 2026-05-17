"""ProvenanceRecord data structure for judicial records.

Records are constructed from TOML
data by the record-type-specific modules in this package.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ProvenanceRecord:
    """Trace from a source document to one or more derived records.

    Mirrors the AR.PROVENANCE record type.

    Attributes:
        id: Stable provenance identifier.
        record_slug: Record directory slug.
        originating_source_id: Source from which records were derived.
        derived_record_ids: Identifiers of the derived records.
        derivation_method: Description of the derivation method.
        asserting_actor: Identifier of the curator or system asserting the provenance.
        status: Review status of the provenance record.
        notes: Optional curator notes.
    """

    id: str
    record_slug: str
    originating_source_id: str
    derived_record_ids: tuple[str, ...]
    derivation_method: str
    asserting_actor: str
    status: str = "draft"
    notes: str | None = None
