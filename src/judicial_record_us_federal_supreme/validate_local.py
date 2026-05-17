"""validate_local.py - Validate local repository files and record structure."""

from pathlib import Path

from judicial_record_us_federal_supreme.utils.load_utils import load_json, load_toml

REQUIRED_TOP_LEVEL_FILES = [
    "README.md",
    "DECISIONS.md",
    "METHODOLOGY.md",
    "MANIFEST.toml",
    "CITATION.cff",
    "LICENSE",
    "pyproject.toml",
]

REQUIRED_DATA_DIRS = [
    "data/sources",
    "data/sources/raw/us-federal-supreme",
    "data/sources/normalized/us-federal-supreme",
    "data/records/us-federal-supreme",
    "data/exports/us-federal-supreme",
    "data/reports/verifier/us-federal-supreme",
]

REQUIRED_RECORD_FILES = [
    "record.toml",
    "sources.toml",
    "claims.toml",
    "holdings.toml",
    "citations.toml",
    "dependencies.toml",
    "later-treatment.toml",
    "provenance.toml",
]

OPTIONAL_RECORD_FILES = [
    "notes.md",
]


def validate_local(root: Path, version: str, strict: bool = False) -> None:
    """Validate local repository structure and record files.

    Args:
        root: Repository root.
        version: Version string used for this validation run.
        strict: Whether to treat warnings as validation failures.

    Raises:
        FileNotFoundError: If required files or directories are missing.
        ValueError: If required TOML or JSON files are invalid.
    """
    root = root.resolve()

    _validate_required_top_level_files(root)
    _validate_required_data_dirs(root)
    _validate_source_index(root)
    _validate_record_directories(root)
    _validate_export_directories(root)

    _ = version
    _ = strict


def _validate_required_top_level_files(root: Path) -> None:
    """Validate that required top-level files exist.

    Args:
        root: Repository root.

    Raises:
        FileNotFoundError: If a required file is missing.
    """
    for relative_path in REQUIRED_TOP_LEVEL_FILES:
        path = root / relative_path
        if not path.is_file():
            raise FileNotFoundError(f"Missing required file: {relative_path}")


def _validate_required_data_dirs(root: Path) -> None:
    """Validate that required data directories exist.

    Args:
        root: Repository root.

    Raises:
        FileNotFoundError: If a required directory is missing.
    """
    for relative_path in REQUIRED_DATA_DIRS:
        path = root / relative_path
        if not path.is_dir():
            raise FileNotFoundError(f"Missing required directory: {relative_path}")


def _validate_source_index(root: Path) -> None:
    """Validate the required source index file.

    Args:
        root: Repository root.

    Raises:
        FileNotFoundError: If source-index.toml is missing.
        ValueError: If source-index.toml is invalid TOML.
    """
    source_index_path = root / "data" / "sources" / "source-index.toml"

    if not source_index_path.is_file():
        raise FileNotFoundError(f"Missing required source index: {source_index_path}")

    load_toml(source_index_path)


def _validate_record_directories(root: Path) -> None:
    """Validate all case record directories.

    Args:
        root: Repository root.

    Raises:
        FileNotFoundError: If no record directories exist.
        FileNotFoundError: If a required record file is missing.
        ValueError: If a record TOML file is invalid.
    """
    records_root = root / "data" / "records" / "us-federal-supreme"
    record_dirs = sorted(path for path in records_root.iterdir() if path.is_dir())

    if not record_dirs:
        raise FileNotFoundError(
            "No record directories found under data/records/us-federal-supreme."
        )

    for record_dir in record_dirs:
        _validate_record_dir(record_dir)


def _validate_record_dir(record_dir: Path) -> None:
    """Validate one case record directory.

    Args:
        record_dir: Case record directory.

    Raises:
        FileNotFoundError: If a required record file is missing.
        ValueError: If a record TOML file is invalid.
    """
    for filename in REQUIRED_RECORD_FILES:
        path = record_dir / filename

        if not path.is_file():
            relative_path = path.relative_to(record_dir.parent)
            raise FileNotFoundError(f"Missing required record file: {relative_path}")

        load_toml(path)

    for filename in OPTIONAL_RECORD_FILES:
        path = record_dir / filename

        if path.exists() and not path.is_file():
            relative_path = path.relative_to(record_dir.parent)
            raise ValueError(f"Optional record path is not a file: {relative_path}")


def _validate_export_directories(root: Path) -> None:
    """Validate export directories when export bundles exist.

    Export bundles are generated artifacts. During early repo construction,
    record directories may exist before export bundles are built. This check
    validates export JSON only when the export bundle already exists.

    Args:
        root: Repository root.

    Raises:
        ValueError: If an existing export bundle is invalid JSON.
    """
    exports_root = root / "data" / "exports" / "us-federal-supreme"

    if not exports_root.is_dir():
        return

    for export_path in sorted(exports_root.glob("*/export-bundle.json")):
        load_json(export_path)
