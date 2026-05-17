"""Controlled vocabulary for review status values.

Mirrors the AR review status enumeration.
"""

# Controlled vocabulary for review status values.
# Mirrors the AR review status enumeration.
REVIEW_STATUS_VALUES = frozenset(
    {
        "draft",
        "machine-suggested",
        "curated",
        "reviewed",
        "disputed",
        "deprecated",
        "superseded",
        "planned",
    }
)
