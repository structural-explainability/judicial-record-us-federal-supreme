"""load_records.py - Load curated Supreme Court judicial records."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from judicial_record_us_federal_supreme.utils.load_utils import (
    load_text,
    load_toml,
)
from judicial_record_us_federal_supreme.utils.path_utils import require_directory

JURISDICTION_SLUG = "us-federal-supreme"

REQUIRED_RECORD_PARTS = [
    "record",
    "sources",
    "claims",
    "holdings",
    "citations",
    "dependencies",
    "later-treatment",
    "provenance",
]

REQUIRED_RECORD_FILES = [f"{part}.toml" for part in REQUIRED_RECORD_PARTS]

OPTIONAL_RECORD_FILES = [
    "notes.md",
]


@dataclass(frozen=True)
class LoadedRecord:
    """Loaded judicial record directory.

    Attributes:
        slug: Record directory slug.
        path: Path to the record directory.
        record: Case identity and top-level record metadata.
        sources: Source records.
        claims: Claim records.
        holdings: Holding records.
        citations: Citation records.
        dependencies: Declared dependency records.
        later_treatment: Later-treatment records.
        provenance: Provenance records.
        notes: Optional curator notes.
    """

    slug: str
    path: Path
    record: dict[str, Any]
    sources: dict[str, Any]
    claims: dict[str, Any]
    holdings: dict[str, Any]
    citations: dict[str, Any]
    dependencies: dict[str, Any]
    later_treatment: dict[str, Any]
    provenance: dict[str, Any]
    notes: str | None = None


def records_root(root: Path) -> Path:
    """Return the records root for this jurisdiction.

    Args:
        root: Repository root.

    Returns:
        Records root path.
    """
    return root / "data" / "records" / JURISDICTION_SLUG


def list_record_dirs(root: Path) -> list[Path]:
    """List curated record directories.

    Args:
        root: Repository root.

    Returns:
        Sorted record directories.

    Raises:
        FileNotFoundError: If the records root does not exist.
        NotADirectoryError: If the records root path is not a directory.
    """
    base = require_directory(
        records_root(root),
        label=f"{JURISDICTION_SLUG} records root",
    )

    return sorted(path for path in base.iterdir() if path.is_dir())


def list_record_slugs(root: Path) -> list[str]:
    """List curated record slugs.

    Args:
        root: Repository root.

    Returns:
        Sorted record directory slugs.
    """
    return [path.name for path in list_record_dirs(root)]


def load_all_records(root: Path) -> list[LoadedRecord]:
    """Load all curated records.

    Args:
        root: Repository root.

    Returns:
        Loaded records.

    Raises:
        FileNotFoundError: If required files are missing.
        ValueError: If any required JSON file is invalid.
    """
    return [load_record_dir(record_dir) for record_dir in list_record_dirs(root)]


def load_record_by_slug(root: Path, slug: str) -> LoadedRecord:
    """Load one curated record by slug.

    Args:
        root: Repository root.
        slug: Record directory slug.

    Returns:
        Loaded record.

    Raises:
        FileNotFoundError: If the record directory does not exist.
        NotADirectoryError: If the path exists but is not a directory.
        ValueError: If the slug is empty.
    """
    clean_slug = slug.strip()
    if not clean_slug:
        raise ValueError("Record slug must be a non-empty string.")

    record_dir = records_root(root) / clean_slug
    require_directory(record_dir, label=f"record directory {clean_slug}")

    return load_record_dir(record_dir)


def load_record_dir(record_dir: Path) -> LoadedRecord:
    """Load one curated record directory.

    Args:
        record_dir: Record directory.

    Returns:
        Loaded record.

    Raises:
        FileNotFoundError: If required files are missing.
        ValueError: If any required JSON file is invalid.
    """
    require_directory(record_dir, label="record directory")

    missing = [
        filename
        for filename in REQUIRED_RECORD_FILES
        if not (record_dir / filename).is_file()
    ]
    if missing:
        raise FileNotFoundError(
            f"Record {record_dir.name} is missing required files: {missing}"
        )

    notes_path = record_dir / "notes.md"
    notes = load_text(notes_path) if notes_path.is_file() else None

    return LoadedRecord(
        slug=record_dir.name,
        path=record_dir,
        record=load_toml(record_dir / "record.toml"),
        sources=load_toml(record_dir / "sources.toml"),
        claims=load_toml(record_dir / "claims.toml"),
        holdings=load_toml(record_dir / "holdings.toml"),
        citations=load_toml(record_dir / "citations.toml"),
        dependencies=load_toml(record_dir / "dependencies.toml"),
        later_treatment=load_toml(record_dir / "later-treatment.toml"),
        provenance=load_toml(record_dir / "provenance.toml"),
        notes=notes,
    )


def loaded_record_parts(loaded: LoadedRecord) -> dict[str, dict[str, Any]]:
    """Return loaded record parts keyed by export part name.

    Args:
        loaded: Loaded record.

    Returns:
        Record parts dictionary.
    """
    return {
        "record": loaded.record,
        "sources": loaded.sources,
        "claims": loaded.claims,
        "holdings": loaded.holdings,
        "citations": loaded.citations,
        "dependencies": loaded.dependencies,
        "later_treatment": loaded.later_treatment,
        "provenance": loaded.provenance,
    }
