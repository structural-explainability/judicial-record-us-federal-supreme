"""CitationRecord data structure for judicial records.

Records are constructed from TOML
data by the record-type-specific modules in this package.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class CitationRecord:
    """Reference from an opinion or decision to a cited authority.

    Mirrors the JR.CITATION.RECORD type.

    Attributes:
        id: Stable citation identifier.
        record_slug: Record directory slug.
        source_id: Source in which the citation appears.
        cited_work: Title or identifier of the cited authority.
        citation_text: Citation text as written.
        citation_type: Declared citation type (case, statute, constitutional-provision, etc.).
        source_span_id: Optional source span pinpoint reference.
        status: Review status of the citation record.
        notes: Optional curator notes.
    """

    id: str
    record_slug: str
    source_id: str
    cited_work: str
    citation_text: str
    citation_type: str
    source_span_id: str | None = None
    status: str = "draft"
    notes: str | None = None
