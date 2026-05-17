"""list_records.py - List records."""

import argparse
from pathlib import Path

from judicial_record_us_federal_supreme.load_records import list_record_slugs
from judicial_record_us_federal_supreme.utils.path_utils import find_repo_root


def list_records_main(argv: list[str] | None = None) -> int:
    """List curated record slugs.

    Args:
        argv: Optional command-line arguments.

    Returns:
        Process exit code.
    """
    parser = argparse.ArgumentParser(
        prog="judicial-record-us-federal-supreme list-records",
        description="List curated record slugs.",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=None,
        help="Repository root. Defaults to auto-detection from the current path.",
    )

    args = parser.parse_args(argv)

    root = find_repo_root(args.repo_root)
    slugs = list_record_slugs(root)

    if not slugs:
        print("No records found.")
        return 0

    for slug in slugs:
        print(slug)

    return 0
