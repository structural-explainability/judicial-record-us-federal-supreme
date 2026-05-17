"""LaterTreatmentRecord data structure for judicial records.

Records are constructed from TOML
data by the record-type-specific modules in this package.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class LaterTreatmentRecord:
    """Subsequent reference, distinction, follow, limit, or overrule.

    Mirrors the JR.LATER_TREATMENT.RECORD type.

    Attributes:
        id: Stable later-treatment identifier.
        record_slug: Record directory slug (the treated record).
        treating_record_id: Identifier of the treating record.
        treated_record_id: Identifier of the treated record.
        treatment_type: Declared treatment type
            (followed, distinguished, limited, criticized, overruled, superseded, cited-without-comment).
        treatment_text: Description of the treatment.
        source_span_id: Optional source span in the treating record.
        status: Review status of the later-treatment record.
        notes: Optional curator notes.
    """

    id: str
    record_slug: str
    treating_record_id: str
    treated_record_id: str
    treatment_type: str
    treatment_text: str
    source_span_id: str | None = None
    status: str = "draft"
    notes: str | None = None
