from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from droidpilot import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="droidpilot",
        description="Non-root Android control over ADB for AI agents.",
    )
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("version", help="print the droidpilot version")
    return parser


def print_version() -> None:
    print(__version__)


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    arguments = parser.parse_args(argv)
    if arguments.command == "version":
        print_version()
        return 0
    parser.print_help()
    return 0


def serve_command() -> int:
    print(
        f"droidpilot {__version__} does not ship the mcp server yet; run 'droidpilot version'",
        file=sys.stderr,
    )
    return 1
