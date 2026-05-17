"""RecordIdentity data structure for judicial records.

Records are constructed from TOML
data by the record-type-specific modules in this package.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class RecordIdentity:
    """Case identity and top-level record metadata.

    Mirrors the [case] and [record_identity] sections of record.toml.

    Attributes:
        record_id: Stable identifier for the case record.
        record_family: Record family ("judicial-record").
        implementation: Implementation identifier (e.g., "us-federal-supreme").
        record_slug: Directory slug for the record.
        record_status: Review status of the record as a whole.
        case_name: Full case name.
        short_name: Curator-chosen short name (used in case-scoped identifiers).
        decision_year: Year of decision.
        citation: Standard citation form.
        court: Issuing court or tribunal.
        jurisdiction: Jurisdiction identifier.
        scope_included: List of record contents included.
        scope_excluded: List of record contents excluded.
    """

    record_id: str
    record_family: str
    implementation: str
    record_slug: str
    record_status: str
    case_name: str
    short_name: str
    decision_year: str
    citation: str
    court: str
    jurisdiction: str
    scope_included: tuple[str, ...] = ()
    scope_excluded: tuple[str, ...] = ()
