"""build_exports.py - Build verifier-facing export bundles."""

import argparse
from pathlib import Path

from judicial_record_us_federal_supreme.build_export_bundle import (
    build_all_export_bundles,
)
from judicial_record_us_federal_supreme.utils.load_utils import load_fallback_version
from judicial_record_us_federal_supreme.utils.path_utils import find_repo_root


def build_exports_main(argv: list[str] | None = None) -> int:
    """Build export bundles for curated Supreme Court judicial records.

    Args:
        argv: Optional command-line arguments.

    Returns:
        Process exit code.
    """
    parser = argparse.ArgumentParser(
        prog="judicial-record-us-federal-supreme build-exports",
        description="Build verifier-facing export bundles.",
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
        help="Version to include in export bundles. Defaults to pyproject fallback version.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check that generated export bundles are current without rewriting them.",
    )

    args = parser.parse_args(argv)

    root = find_repo_root(args.repo_root)
    version = args.version or load_fallback_version(root)

    paths = build_all_export_bundles(
        root=root,
        version=version,
        check=args.check,
    )

    if args.check:
        print(f"Export bundle check passed for {len(paths)} record(s).")
    else:
        print(f"Built {len(paths)} export bundle(s).")

    for path in paths:
        print(path.relative_to(root))

    return 0
