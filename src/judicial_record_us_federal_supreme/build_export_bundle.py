"""build_export_bundle.py - Build verifier-facing judicial record export bundles."""

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any

from judicial_record_us_federal_supreme.load_records import (
    JURISDICTION_SLUG,
    LoadedRecord,
    load_all_records,
    load_record_by_slug,
    loaded_record_parts,
)
from judicial_record_us_federal_supreme.utils.path_utils import require_directory

EXPORT_SCHEMA = "judicial-record-export-bundle-1"


@dataclass(frozen=True)
class ExportBundle:
    """Verifier-facing export bundle for one judicial record.

    Attributes:
        schema: Export bundle schema identifier.
        repository: Repository metadata.
        jurisdiction: Jurisdiction metadata.
        record: Loaded record payload.
    """

    schema: str
    repository: dict[str, str]
    jurisdiction: dict[str, str]
    record: dict[str, Any]


def exports_root(root: Path) -> Path:
    """Return the exports root for this jurisdiction.

    Args:
        root: Repository root.

    Returns:
        Exports root path.
    """
    return root / "data" / "exports" / JURISDICTION_SLUG


def export_bundle_path(root: Path, slug: str) -> Path:
    """Return the export bundle path for one record.

    Args:
        root: Repository root.
        slug: Record slug.

    Returns:
        Export bundle path.
    """
    return exports_root(root) / slug / "export-bundle.json"


def build_all_export_bundles(
    *,
    root: Path,
    version: str,
    check: bool = False,
) -> list[Path]:
    """Build export bundles for all curated records.

    Args:
        root: Repository root.
        version: Repository version to include in export metadata.
        check: If true, verify generated content is current without rewriting files.

    Returns:
        Export bundle paths.

    Raises:
        FileNotFoundError: If records cannot be loaded.
        ValueError: If check is true and an export bundle is missing or stale.
    """
    records = load_all_records(root)
    written_paths: list[Path] = []

    for loaded in records:
        path = write_export_bundle(
            loaded=loaded,
            root=root,
            version=version,
            check=check,
        )
        written_paths.append(path)

    return written_paths


def build_export_bundle_by_slug(
    *,
    root: Path,
    slug: str,
    version: str,
    check: bool = False,
) -> Path:
    """Build one export bundle by record slug.

    Args:
        root: Repository root.
        slug: Record slug.
        version: Repository version to include in export metadata.
        check: If true, verify generated content is current without rewriting files.

    Returns:
        Export bundle path.

    Raises:
        FileNotFoundError: If the record cannot be loaded.
        ValueError: If check is true and the export bundle is missing or stale.
    """
    loaded = load_record_by_slug(root, slug)

    return write_export_bundle(
        loaded=loaded,
        root=root,
        version=version,
        check=check,
    )


def write_export_bundle(
    *,
    loaded: LoadedRecord,
    root: Path,
    version: str,
    check: bool = False,
) -> Path:
    """Write or check one export bundle.

    Args:
        loaded: Loaded judicial record.
        root: Repository root.
        version: Repository version to include in export metadata.
        check: If true, verify generated content is current without rewriting files.

    Returns:
        Export bundle path.

    Raises:
        FileNotFoundError: If check is true and the export bundle is missing.
        ValueError: If check is true and the export bundle is stale.
    """
    bundle = build_export_bundle(
        loaded=loaded,
        version=version,
    )
    path = export_bundle_path(root, loaded.slug)
    rendered = render_export_bundle(bundle)

    if check:
        _check_export_bundle(path, rendered)
        return path

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(rendered, encoding="utf-8")

    return path


def build_export_bundle(
    *,
    loaded: LoadedRecord,
    version: str,
) -> ExportBundle:
    """Build one export bundle object.

    Args:
        loaded: Loaded judicial record.
        version: Repository version to include in export metadata.

    Returns:
        Export bundle object.
    """
    return ExportBundle(
        schema=EXPORT_SCHEMA,
        repository={
            "name": "judicial-record-us-federal-supreme",
            "version": version,
            "record_family": "judicial-record",
            "implementation": "us-federal-supreme",
        },
        jurisdiction={
            "country": "us",
            "level": "federal",
            "institution": "supreme-court",
            "slug": JURISDICTION_SLUG,
        },
        record={
            "slug": loaded.slug,
            "parts": loaded_record_parts(loaded),
        },
    )


def render_export_bundle(bundle: ExportBundle) -> str:
    """Render an export bundle as stable JSON.

    Args:
        bundle: Export bundle.

    Returns:
        JSON text ending with a newline.
    """
    return (
        json.dumps(asdict(bundle), indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    )


def validate_export_root(root: Path) -> Path:
    """Validate and return the export root.

    Args:
        root: Repository root.

    Returns:
        Export root path.

    Raises:
        FileNotFoundError: If the export root is missing.
        NotADirectoryError: If the export root is not a directory.
    """
    return require_directory(
        exports_root(root),
        label=f"{JURISDICTION_SLUG} exports root",
    )


def _check_export_bundle(path: Path, rendered: str) -> None:
    """Check that an existing export bundle is current.

    Args:
        path: Export bundle path.
        rendered: Expected rendered content.

    Raises:
        FileNotFoundError: If the export bundle is missing.
        ValueError: If the export bundle content is stale.
    """
    if not path.exists():
        raise FileNotFoundError(f"Missing export bundle: {path}")

    current = path.read_text(encoding="utf-8")

    if current != rendered:
        raise ValueError(f"Export bundle is stale: {path}")
