"""Number system conversions and CLI subcommands.

Provides utilities to detect numeric base from common prefixes, validate
representations, and convert between binary, octal, decimal, and hexadecimal.

CLI integration: expose an `add_subparser` function that registers the
`ns` subcommand with `convert` and `detect` actions.
"""

from __future__ import annotations

import argparse
from typing import Tuple


PREFIX_TO_BASE = {
    "0b": 2,
    "0o": 8,
    "0x": 16,
}

NAME_TO_BASE = {
    "bin": 2,
    "binary": 2,
    "oct": 8,
    "octal": 8,
    "dec": 10,
    "decimal": 10,
    "hex": 16,
    "hexadecimal": 16,
}


def detect_base(value: str) -> Tuple[int, str]:
    """Detect base from string prefix or assume decimal.

    Returns a tuple of (base, normalized_value_without_prefix).
    Supports prefixes: 0b, 0o, 0x (case-insensitive).
    """
    if not value:
        raise ValueError("Empty value")

    lower = value.lower().strip()
    if lower.startswith(("-0b", "+0b")):
        return 2, value[3:]
    if lower.startswith(("-0o", "+0o")):
        return 8, value[3:]
    if lower.startswith(("-0x", "+0x")):
        return 16, value[3:]
    if lower.startswith("0b") or lower.startswith("0o") or lower.startswith("0x"):
        return PREFIX_TO_BASE[lower[:2]], value[2:]

    # No prefix: treat as decimal unless it contains letters A-F which is invalid for dec
    return 10, value


def normalize_sign_and_value(value: str) -> Tuple[int, str]:
    sign = 1
    stripped = value.strip()
    if stripped.startswith("-"):
        sign = -1
        stripped = stripped[1:]
    elif stripped.startswith("+"):
        stripped = stripped[1:]
    return sign, stripped


def validate_value_for_base(value: str, base: int) -> None:
    allowed = {
        2: set("01"),
        8: set("01234567"),
        10: set("0123456789"),
        16: set("0123456789abcdefABCDEF"),
    }[base]
    tail = value
    if tail.startswith("0b") or tail.startswith("0o") or tail.startswith("0x"):
        tail = tail[2:]
    if not tail:
        raise ValueError("Value has no digits")
    if not set(tail).issubset(allowed):
        raise ValueError(f"Value '{value}' contains digits invalid for base {base}")


def parse_base(maybe_base: str | int | None) -> int:
    if maybe_base is None:
        return 10
    if isinstance(maybe_base, int):
        if maybe_base in (2, 8, 10, 16):
            return maybe_base
        raise ValueError("Base must be one of 2, 8, 10, 16")
    lowered = str(maybe_base).lower()
    if lowered in ("2", "8", "10", "16"):
        return int(lowered)
    if lowered in NAME_TO_BASE:
        return NAME_TO_BASE[lowered]
    raise ValueError(f"Unknown base specifier: {maybe_base}")


def convert(value: str, to_base: int, from_base: int | None = None) -> str:
    """Convert `value` to `to_base` from `from_base` (or auto-detect).

    Keeps a leading sign, and uses standard prefixes for non-decimal outputs.
    """
    sign, unsigned = normalize_sign_and_value(value)
    if from_base is None:
        detected, unsigned = detect_base(unsigned)
        from_base = detected
    from_base = parse_base(from_base)
    to_base = parse_base(to_base)

    validate_value_for_base(unsigned, from_base)

    number = int(unsigned, base=from_base)
    number *= sign

    if to_base == 10:
        return str(number)
    if to_base == 2:
        return ("-" if number < 0 else "") + bin(abs(number))
    if to_base == 8:
        return ("-" if number < 0 else "") + oct(abs(number))
    if to_base == 16:
        return ("-" if number < 0 else "") + hex(abs(number))
    raise ValueError("Unsupported target base")


def _cli_convert(args: argparse.Namespace) -> None:
    result = convert(args.value, to_base=args.to, from_base=args.from_base)
    print(result)


def _cli_detect(args: argparse.Namespace) -> None:
    base, normalized = detect_base(args.value)
    print(f"base={base} value={normalized}")


def add_subparser(subparsers: argparse._SubParsersAction) -> None:
    """Register the `ns` subcommands onto an argparse subparsers collection."""
    ns_parser = subparsers.add_parser("ns", help="Number system utilities")
    ns_sub = ns_parser.add_subparsers(dest="ns_command")

    convert_p = ns_sub.add_parser("convert", help="Convert value between bases")
    convert_p.add_argument("value", help="Value to convert, prefixes allowed (0b/0o/0x)")
    convert_p.add_argument("--to", required=True, dest="to", help="Target base: 2/8/10/16 or bin/oct/dec/hex")
    convert_p.add_argument("--from", dest="from_base", help="Source base (optional if value has prefix)")
    convert_p.set_defaults(func=_cli_convert)

    detect_p = ns_sub.add_parser("detect", help="Detect base from value")
    detect_p.add_argument("value", help="Value to inspect")
    detect_p.set_defaults(func=_cli_detect)


__all__ = [
    "detect_base",
    "convert",
    "add_subparser",
]


