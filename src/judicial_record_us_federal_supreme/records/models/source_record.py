"""SourceRecord data structure for judicial records.

Records are constructed from TOML
data by the record-type-specific modules in this package.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class SourceRecord:
    """Source document used by the record system.

    Mirrors one entry under [[sources]] in sources.toml.

    Attributes:
        id: Stable source identifier.
        record_slug: Record directory slug.
        source_type: Declared source type (e.g., "judicial-opinion").
        source_title: Human-readable title.
        source_authority: Authority that produced the source.
        citation: Standard citation form for the source.
        decision_year: Year associated with the source.
        status: Review status of the source record.
        raw_path: Path to the raw source file.
        normalized_path: Path to the normalized source file.
        external_urls: External URLs that reference this source.
    """

    id: str
    record_slug: str
    source_type: str
    source_title: str
    source_authority: str
    citation: str
    decision_year: str
    status: str
    raw_path: str | None = None
    normalized_path: str | None = None
    external_urls: tuple[dict[str, str], ...] = ()
