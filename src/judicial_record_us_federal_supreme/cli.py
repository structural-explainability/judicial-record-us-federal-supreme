"""cli.py - Public command-line entry point."""

import argparse
from collections.abc import Callable

from judicial_record_us_federal_supreme.commands.build_exports import (
    build_exports_main,
)
from judicial_record_us_federal_supreme.commands.list_records import (
    list_records_main,
)
from judicial_record_us_federal_supreme.commands.run_verifier import (
    run_verifier_main,
)
from judicial_record_us_federal_supreme.commands.validate_local import (
    validate_local_main,
)

CommandMain = Callable[[list[str] | None], int]


COMMANDS: dict[str, CommandMain] = {
    "list-records": list_records_main,
    "validate-local": validate_local_main,
    "build-exports": build_exports_main,
    "run-verifier": run_verifier_main,
}


__all__ = [
    "main",
    "build_exports_main",
    "list_records_main",
    "run_verifier_main",
    "validate_local_main",
]


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface.

    Args:
        argv: Optional command-line arguments. If omitted, argparse reads
            from the process command line.

    Returns:
        Process exit code.
    """
    parser = argparse.ArgumentParser(
        prog="judicial-record-us-federal-supreme",
        description="Manage Supreme Court judicial-record implementation files.",
    )
    parser.add_argument(
        "command",
        choices=sorted(COMMANDS),
        help="Command to run.",
    )
    parser.add_argument(
        "command_args",
        nargs=argparse.REMAINDER,
        help="Arguments passed to the selected command.",
    )

    args = parser.parse_args(argv)

    command_main = COMMANDS[args.command]
    return command_main(args.command_args)


if __name__ == "__main__":
    raise SystemExit(main())
