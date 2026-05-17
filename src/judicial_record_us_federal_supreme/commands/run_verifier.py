"""run_verifier.py - Run verifier reports for export bundles."""

import argparse
from pathlib import Path

from judicial_record_us_federal_supreme.report import run_verifier_reports
from judicial_record_us_federal_supreme.utils.load_utils import load_fallback_version
from judicial_record_us_federal_supreme.utils.path_utils import find_repo_root


def run_verifier_main(argv: list[str] | None = None) -> int:
    """Run verifier reports for built export bundles.

    Args:
        argv: Optional command-line arguments.

    Returns:
        Process exit code.
    """
    parser = argparse.ArgumentParser(
        prog="judicial-record-us-federal-supreme run-verifier",
        description="Run judicial-record verifier reports for export bundles.",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=None,
        help="Repository root. Defaults to auto-detection from the current path.",
    )
    parser.add_argument(
        "--version",
        default=None,
        help="Version to use for verifier report metadata. Defaults to pyproject fallback version.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat verifier warnings as failures when supported.",
    )

    args = parser.parse_args(argv)

    root = find_repo_root(args.repo_root)
    version = args.version or load_fallback_version(root)

    paths = run_verifier_reports(
        root=root,
        version=version,
        strict=args.strict,
    )

    print(f"Generated {len(paths)} verifier report file(s).")

    for path in paths:
        print(path.relative_to(root))

    return 0
