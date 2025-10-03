"""Unified CLI entry point for mini programs.

Commands:
- ns: number system conversions (from number_systems)
- file: file handling automation (from file_automation)
"""

from __future__ import annotations

import argparse

import number_systems as ns
import file_automation as fa


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="toolkit", description="Python mini programs toolkit")
    sub = parser.add_subparsers(dest="command")
    ns.add_subparser(sub)
    fa.add_subparser(sub)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        parser.print_help()
        return 2
    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


