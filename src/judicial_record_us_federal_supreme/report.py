"""report.py - Run or build verifier report artifacts."""

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any

from judicial_record_us_federal_supreme.build_export_bundle import (
    export_bundle_path,
)
from judicial_record_us_federal_supreme.load_records import (
    JURISDICTION_SLUG,
    list_record_slugs,
)
from judicial_record_us_federal_supreme.utils.load_utils import load_json
from judicial_record_us_federal_supreme.utils.path_utils import require_file

REPORT_SCHEMA = "judicial-record-verifier-report-placeholder-1"


@dataclass(frozen=True)
class VerifierReport:
    """Local verifier report artifact.

    This is a local placeholder report until this repository is wired to
    se-verification-judicial-record.

    Attributes:
        schema: Report schema identifier.
        repository: Repository metadata.
        jurisdiction: Jurisdiction metadata.
        record_slug: Record slug.
        export_bundle: Export bundle metadata.
        status: Report status.
        checks: Check results.
    """

    schema: str
    repository: dict[str, str]
    jurisdiction: dict[str, str]
    record_slug: str
    export_bundle: dict[str, Any]
    status: str
    checks: list[dict[str, str]]


def reports_root(root: Path) -> Path:
    """Return the verifier reports root for this jurisdiction.

    Args:
        root: Repository root.

    Returns:
        Reports root path.
    """
    return root / "data" / "reports" / "verifier" / JURISDICTION_SLUG


def report_json_path(root: Path, slug: str) -> Path:
    """Return the JSON report path for one record.

    Args:
        root: Repository root.
        slug: Record slug.

    Returns:
        JSON report path.
    """
    return reports_root(root) / f"{slug}.report.json"


def report_markdown_path(root: Path, slug: str) -> Path:
    """Return the Markdown report path for one record.

    Args:
        root: Repository root.
        slug: Record slug.

    Returns:
        Markdown report path.
    """
    return reports_root(root) / f"{slug}.report.md"


def run_verifier_reports(
    *,
    root: Path,
    version: str,
    strict: bool = False,
) -> list[Path]:
    """Generate verifier report artifacts for all export bundles.

    Args:
        root: Repository root.
        version: Repository version to include in report metadata.
        strict: Whether to treat placeholder status as an error.

    Returns:
        Generated report paths.

    Raises:
        FileNotFoundError: If an expected export bundle is missing.
        RuntimeError: If strict mode is enabled before real verifier wiring exists.
    """
    if strict:
        raise RuntimeError(
            "Strict verifier mode is not available until "
            "se-verification-judicial-record is wired."
        )

    written_paths: list[Path] = []

    for slug in list_record_slugs(root):
        report = build_placeholder_report(
            root=root,
            slug=slug,
            version=version,
        )

        json_path = write_report_json(root=root, report=report)
        markdown_path = write_report_markdown(root=root, report=report)

        written_paths.extend([json_path, markdown_path])

    return written_paths


def build_placeholder_report(
    *,
    root: Path,
    slug: str,
    version: str,
) -> VerifierReport:
    """Build a placeholder verifier report for one export bundle.

    Args:
        root: Repository root.
        slug: Record slug.
        version: Repository version.

    Returns:
        Verifier report.

    Raises:
        FileNotFoundError: If the export bundle is missing.
        ValueError: If the export bundle is invalid JSON.
    """
    bundle_path = require_file(
        export_bundle_path(root, slug),
        label=f"export bundle for {slug}",
    )
    bundle = load_json(bundle_path)

    return VerifierReport(
        schema=REPORT_SCHEMA,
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
        record_slug=slug,
        export_bundle={
            "path": str(bundle_path.relative_to(root)),
            "schema": str(bundle.get("schema", "")),
        },
        status="placeholder",
        checks=[
            {
                "id": "LOCAL.EXPORT_BUNDLE.PRESENT",
                "status": "passed",
                "message": "Export bundle exists and is valid JSON.",
            },
            {
                "id": "LOCAL.VERIFIER.WIRING",
                "status": "pending",
                "message": (
                    "External judicial-record verifier has not yet been wired "
                    "into this implementation repository."
                ),
            },
        ],
    )


def write_report_json(*, root: Path, report: VerifierReport) -> Path:
    """Write a verifier report JSON artifact.

    Args:
        root: Repository root.
        report: Report to write.

    Returns:
        Written report path.
    """
    path = report_json_path(root, report.record_slug)
    path.parent.mkdir(parents=True, exist_ok=True)

    rendered = json.dumps(
        asdict(report),
        indent=2,
        sort_keys=True,
        ensure_ascii=False,
    )
    path.write_text(f"{rendered}\n", encoding="utf-8")

    return path


def write_report_markdown(*, root: Path, report: VerifierReport) -> Path:
    """Write a verifier report Markdown artifact.

    Args:
        root: Repository root.
        report: Report to write.

    Returns:
        Written report path.
    """
    path = report_markdown_path(root, report.record_slug)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_report_markdown(report), encoding="utf-8")

    return path


def render_report_markdown(report: VerifierReport) -> str:
    """Render a verifier report as Markdown.

    Args:
        report: Report to render.

    Returns:
        Markdown text ending with a newline.
    """
    lines = [
        f"# Verifier Report: {report.record_slug}",
        "",
        f"- Schema: `{report.schema}`",
        f"- Status: `{report.status}`",
        f"- Repository: `{report.repository['name']}`",
        f"- Version: `{report.repository['version']}`",
        f"- Jurisdiction: `{report.jurisdiction['slug']}`",
        f"- Export bundle: `{report.export_bundle['path']}`",
        "",
        "## Checks",
        "",
        "| Check | Status | Message |",
        "| ----- | ------ | ------- |",
    ]

    for check in report.checks:
        lines.append(f"| `{check['id']}` | `{check['status']}` | {check['message']} |")

    lines.append("")
    lines.append(
        "This report is a placeholder until "
        "`se-verification-judicial-record` is wired into this repository."
    )
    lines.append("")

    return "\n".join(lines)
