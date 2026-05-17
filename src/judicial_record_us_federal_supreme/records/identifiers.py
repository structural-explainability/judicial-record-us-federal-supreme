"""Identifier patterns and validation for judicial records.

Identifiers in this implementation follow the patterns established in the
judicial-record-spec and the AR contract. Each identifier kind has a stable
prefix and a structured suffix.

Patterns:
- Record identity:   JR.US.SCOTUS.<RECORD_SLUG_UPPER>
- Source:            SOURCE.US.SCOTUS.<RECORD_SLUG_UPPER>.<PART>
- Source span:       SPAN.<RECORD_SLUG_UPPER>.<SOURCE_PART>.<NNN>
- Claim:             CLAIM.<RECORD_SHORT_UPPER>.<NNN>
- Holding:           HOLDING.<RECORD_SHORT_UPPER>.<NNN>
- Citation:          CITATION.<RECORD_SHORT_UPPER>.<NNN>
- Dependency:        DEPENDENCY.<RECORD_SHORT_UPPER>.<NNN>
- Later treatment:   LATER_TREATMENT.<RECORD_SHORT_UPPER>.<NNN>
- Provenance:        PROVENANCE.<RECORD_SHORT_UPPER>.<NNN>

The RECORD_SHORT_UPPER form is a curator-chosen short identifier for the
case (e.g., "BROWN" for Brown v. Board of Education). It is recorded in
the case identity record and used as the prefix for case-scoped record
items.
"""

from dataclasses import dataclass
import re

# Identifier kind prefixes.
KIND_RECORD = "JR"
KIND_SOURCE = "SOURCE"
KIND_SPAN = "SPAN"
KIND_CLAIM = "CLAIM"
KIND_HOLDING = "HOLDING"
KIND_CITATION = "CITATION"
KIND_DEPENDENCY = "DEPENDENCY"
KIND_LATER_TREATMENT = "LATER_TREATMENT"
KIND_PROVENANCE = "PROVENANCE"


# Identifier component patterns.
_SEGMENT_PATTERN = r"[A-Z0-9_]+"
_SERIAL_PATTERN = r"[0-9]{3,}"


_RECORD_ID_PATTERN = re.compile(
    rf"^{KIND_RECORD}\.{_SEGMENT_PATTERN}(\.{_SEGMENT_PATTERN})+$"
)

_SOURCE_ID_PATTERN = re.compile(
    rf"^{KIND_SOURCE}\.{_SEGMENT_PATTERN}(\.{_SEGMENT_PATTERN})+$"
)

_SPAN_ID_PATTERN = re.compile(
    rf"^{KIND_SPAN}\.{_SEGMENT_PATTERN}(\.{_SEGMENT_PATTERN})+\.{_SERIAL_PATTERN}$"
)

_CASE_SCOPED_PATTERN = re.compile(
    rf"^(?P<kind>{_SEGMENT_PATTERN})\."
    rf"(?P<scope>{_SEGMENT_PATTERN})\."
    rf"(?P<serial>{_SERIAL_PATTERN})$"
)


# Kinds that follow the case-scoped pattern (KIND.SHORT.NNN).
_CASE_SCOPED_KINDS = frozenset(
    {
        KIND_CLAIM,
        KIND_HOLDING,
        KIND_CITATION,
        KIND_DEPENDENCY,
        KIND_LATER_TREATMENT,
        KIND_PROVENANCE,
    }
)


@dataclass(frozen=True)
class ParsedIdentifier:
    """Parsed components of a structured identifier.

    Attributes:
        kind: Identifier kind prefix (e.g., "CLAIM").
        scope: Scope segment (e.g., "BROWN" for case-scoped identifiers).
        serial: Serial number for case-scoped identifiers, or None.
        full: The full identifier string as parsed.
    """

    kind: str
    scope: str
    serial: str | None
    full: str


def is_record_id(identifier: str) -> bool:
    """Return True if the identifier matches the record identity pattern."""
    return bool(_RECORD_ID_PATTERN.match(identifier))


def is_source_id(identifier: str) -> bool:
    """Return True if the identifier matches the source pattern."""
    return bool(_SOURCE_ID_PATTERN.match(identifier))


def is_span_id(identifier: str) -> bool:
    """Return True if the identifier matches the source span pattern."""
    return bool(_SPAN_ID_PATTERN.match(identifier))


def is_case_scoped_id(identifier: str, expected_kind: str | None = None) -> bool:
    """Return True if the identifier matches a case-scoped pattern.

    Args:
        identifier: Identifier string to check.
        expected_kind: If provided, also require the kind to match.

    Returns:
        True if the identifier matches the pattern (and the kind, if specified).
    """
    match = _CASE_SCOPED_PATTERN.match(identifier)
    if not match:
        return False

    kind = match.group("kind")
    if kind not in _CASE_SCOPED_KINDS:
        return False

    return expected_kind is None or kind == expected_kind


def parse_case_scoped_id(identifier: str) -> ParsedIdentifier:
    """Parse a case-scoped identifier into its components.

    Args:
        identifier: Identifier string of the form KIND.SCOPE.NNN.

    Returns:
        Parsed identifier components.

    Raises:
        ValueError: If the identifier does not match a case-scoped pattern.
    """
    match = _CASE_SCOPED_PATTERN.match(identifier)
    if not match:
        raise ValueError(f"Not a case-scoped identifier: {identifier}")

    kind = match.group("kind")
    if kind not in _CASE_SCOPED_KINDS:
        raise ValueError(
            f"Identifier kind {kind} is not a case-scoped kind: {identifier}"
        )

    return ParsedIdentifier(
        kind=kind,
        scope=match.group("scope"),
        serial=match.group("serial"),
        full=identifier,
    )


def validate_identifier(identifier: str, expected_kind: str) -> None:
    """Validate that an identifier matches the expected kind.

    Args:
        identifier: Identifier string to validate.
        expected_kind: Expected identifier kind prefix.

    Raises:
        ValueError: If the identifier does not match the expected kind.
    """
    if expected_kind == KIND_RECORD:
        if not is_record_id(identifier):
            raise ValueError(f"Invalid record identifier: {identifier}")
        return

    if expected_kind == KIND_SOURCE:
        if not is_source_id(identifier):
            raise ValueError(f"Invalid source identifier: {identifier}")
        return

    if expected_kind == KIND_SPAN:
        if not is_span_id(identifier):
            raise ValueError(f"Invalid source span identifier: {identifier}")
        return

    if expected_kind in _CASE_SCOPED_KINDS:
        if not is_case_scoped_id(identifier, expected_kind=expected_kind):
            raise ValueError(
                f"Invalid {expected_kind.lower()} identifier: {identifier}"
            )
        return

    raise ValueError(f"Unknown expected kind: {expected_kind}")


def case_scope_from_id(identifier: str) -> str:
    """Extract the case scope segment from a case-scoped identifier.

    Args:
        identifier: A case-scoped identifier (e.g., "CLAIM.BROWN.001").

    Returns:
        The scope segment (e.g., "BROWN").

    Raises:
        ValueError: If the identifier is not case-scoped.
    """
    parsed = parse_case_scoped_id(identifier)
    return parsed.scope
