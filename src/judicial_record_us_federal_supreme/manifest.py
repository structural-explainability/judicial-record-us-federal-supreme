"""manifest.py - Load and validate repository manifest metadata."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from judicial_record_us_federal_supreme.load_records import list_record_dirs
from judicial_record_us_federal_supreme.utils.load_utils import load_toml
from judicial_record_us_federal_supreme.utils.path_utils import require_file

MANIFEST_FILE_NAME = "MANIFEST.toml"
EXPECTED_REPO_NAME = "judicial-record-us-federal-supreme"
EXPECTED_REPO_KIND = "judicial-record-implementation"


@dataclass(frozen=True)
class RepositoryManifest:
    """Selected manifest metadata for this implementation repository.

    Attributes:
        path: Path to the loaded manifest.
        name: Repository name.
        kind: Repository kind.
        status: Repository status.
        summary: Repository summary.
        raw: Full parsed manifest data.
    """

    path: Path
    name: str
    kind: str
    status: str
    summary: str
    raw: dict[str, Any]


def manifest_path(root: Path) -> Path:
    """Return the manifest path for this repository.

    Args:
        root: Repository root.

    Returns:
        Manifest path.
    """
    return root / MANIFEST_FILE_NAME


def load_manifest(root: Path) -> RepositoryManifest:
    """Load repository manifest metadata.

    Args:
        root: Repository root.

    Returns:
        Repository manifest metadata.

    Raises:
        FileNotFoundError: If MANIFEST.toml is missing.
        ValueError: If required manifest fields are missing or invalid.
    """
    path = require_file(manifest_path(root), label="repository manifest")
    data = load_toml(path)

    repo = _require_table(data, "repo", source_name=MANIFEST_FILE_NAME)

    name = _require_string(repo, "name", source_name="repo")
    kind = _require_string(repo, "kind", source_name="repo")
    status = _require_string(repo, "status", source_name="repo")
    summary = _require_string(repo, "summary", source_name="repo")

    return RepositoryManifest(
        path=path,
        name=name,
        kind=kind,
        status=status,
        summary=summary,
        raw=data,
    )


def list_record_slugs(root: Path) -> list[str]:
    """List curated record slugs.

    Args:
        root: Repository root.

    Returns:
        Sorted record directory slugs.
    """
    return [path.name for path in list_record_dirs(root)]


def validate_manifest(root: Path) -> RepositoryManifest:
    """Validate repository manifest metadata.

    Args:
        root: Repository root.

    Returns:
        Repository manifest metadata.

    Raises:
        ValueError: If manifest identity does not match this repository.
    """
    manifest = load_manifest(root)

    if manifest.name != EXPECTED_REPO_NAME:
        raise ValueError(
            f"Manifest repo.name must be {EXPECTED_REPO_NAME!r}; "
            f"found {manifest.name!r}."
        )

    if manifest.kind != EXPECTED_REPO_KIND:
        raise ValueError(
            f"Manifest repo.kind must be {EXPECTED_REPO_KIND!r}; "
            f"found {manifest.kind!r}."
        )

    return manifest


def _require_table(
    data: dict[str, Any],
    key: str,
    *,
    source_name: str,
) -> dict[str, Any]:
    """Return a required TOML table.

    Args:
        data: Parsed TOML data.
        key: Required key.
        source_name: Human-readable source name.

    Returns:
        Parsed table.

    Raises:
        ValueError: If the key is missing or is not a table.
    """
    if key not in data:
        raise ValueError(f"{source_name} is missing required table: {key}")

    value = data[key]

    if not isinstance(value, dict):
        raise ValueError(f"{source_name}.{key} must be a table.")

    return value


def _require_string(
    data: dict[str, Any],
    key: str,
    *,
    source_name: str,
) -> str:
    """Return a required non-empty string value.

    Args:
        data: Parsed table data.
        key: Required key.
        source_name: Human-readable source name.

    Returns:
        Non-empty string.

    Raises:
        ValueError: If the key is missing or invalid.
    """
    if key not in data:
        raise ValueError(f"{source_name} is missing required key: {key}")

    value = data[key]

    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{source_name}.{key} must be a non-empty string.")

    return value.strip()
