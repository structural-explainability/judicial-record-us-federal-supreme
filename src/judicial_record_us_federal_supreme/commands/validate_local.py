"""validate_local.py - Validate local repository files and record structure."""

import argparse
from pathlib import Path

from judicial_record_us_federal_supreme.utils.load_utils import load_fallback_version
from judicial_record_us_federal_supreme.utils.path_utils import find_repo_root
from judicial_record_us_federal_supreme.validate_local import validate_local


def validate_local_main(argv: list[str] | None = None) -> int:
    """Run local validation.

    Args:
        argv: Optional command-line arguments.

    Returns:
        Process exit code.
    """
    parser = argparse.ArgumentParser(
        prog="judicial-record-us-federal-supreme validate-local",
        description="Validate local repository files and record structure.",
    )
    parser.add_argument("--repo-root", type=Path, default=None)
    parser.add_argument("--version", default=None)
    parser.add_argument("--strict", action="store_true")

    args = parser.parse_args(argv)

    root = find_repo_root(args.repo_root)
    version = args.version or load_fallback_version(root)

    validate_local(
        root=root,
        version=version,
        strict=args.strict,
    )

    print("Validation passed.")
    return 0
