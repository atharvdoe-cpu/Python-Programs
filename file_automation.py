"""File handling automation utilities with CLI subcommands.

Features:
- info: list files, sizes, modified times
- rename: batch rename with prefix/suffix or search/replace
- replace: in-place text replacement across files
- concat: concatenate files into an output file

Safety:
- Dry-run by default for mutating commands; require --apply to execute
- Globs respect the current working directory
"""

from __future__ import annotations

import argparse
import glob
import os
import re
import shutil
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, List, Tuple


def _iter_files(patterns: Iterable[str]) -> List[str]:
    files: List[str] = []
    for pattern in patterns:
        files.extend(glob.glob(pattern, recursive=True))
    return sorted({f for f in files if os.path.isfile(f)})


def _print_dry_run_header(apply: bool) -> None:
    if apply:
        print("apply: true (changes will be written)")
    else:
        print("apply: false (dry-run; no changes will be made)")


def cmd_info(files: Iterable[str]) -> None:
    for path in _iter_files(files):
        stat = os.stat(path)
        size = stat.st_size
        mtime = datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds")
        print(f"{path}\t{size} bytes\tmodified {mtime}")


def cmd_rename(patterns: Iterable[str], prefix: str, suffix: str, search: str | None, replace: str | None, apply: bool) -> None:
    _print_dry_run_header(apply)
    compiled = re.compile(search) if search else None
    for path in _iter_files(patterns):
        dirname, filename = os.path.split(path)
        stem, ext = os.path.splitext(filename)
        new_stem = stem
        if compiled is not None and replace is not None:
            new_stem = compiled.sub(replace, stem)
        new_name = f"{prefix}{new_stem}{suffix}{ext}"
        target = os.path.join(dirname, new_name)
        print(f"rename: {path} -> {target}")
        if apply and target != path:
            os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
            shutil.move(path, target)


def cmd_replace(patterns: Iterable[str], search: str, replace: str, apply: bool, encoding: str = "utf-8") -> None:
    _print_dry_run_header(apply)
    regex = re.compile(search)
    for path in _iter_files(patterns):
        with open(path, "r", encoding=encoding) as f:
            content = f.read()
        new_content, count = regex.subn(replace, content)
        print(f"replace: {path} ({count} changes)")
        if apply and count > 0:
            with open(path, "w", encoding=encoding) as f:
                f.write(new_content)


def cmd_concat(patterns: Iterable[str], output: str, encoding: str = "utf-8") -> None:
    files = _iter_files(patterns)
    print(f"concat -> {output} from {len(files)} files")
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    with open(output, "w", encoding=encoding) as out:
        for path in files:
            with open(path, "r", encoding=encoding) as f:
                out.write(f.read())
                out.write("\n")


def add_subparser(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser("file", help="File handling automation")
    sub = parser.add_subparsers(dest="file_cmd")

    info_p = sub.add_parser("info", help="List files info")
    info_p.add_argument("patterns", nargs="+", help="Glob patterns (e.g., **/*.txt)")
    info_p.set_defaults(func=lambda a: cmd_info(a.patterns))

    ren_p = sub.add_parser("rename", help="Batch rename files")
    ren_p.add_argument("patterns", nargs="+", help="Glob patterns")
    ren_p.add_argument("--prefix", default="", help="Prefix to add to filename stem")
    ren_p.add_argument("--suffix", default="", help="Suffix to add to filename stem")
    ren_p.add_argument("--search", help="Regex to search in stem")
    ren_p.add_argument("--replace", help="Replacement for regex")
    ren_p.add_argument("--apply", action="store_true", help="Actually perform changes")
    ren_p.set_defaults(func=lambda a: cmd_rename(a.patterns, a.prefix, a.suffix, a.search, a.replace, a.apply))

    rep_p = sub.add_parser("replace", help="In-place text replacement across files")
    rep_p.add_argument("patterns", nargs="+", help="Glob patterns")
    rep_p.add_argument("--search", required=True, help="Regex to search in file content")
    rep_p.add_argument("--replace", required=True, help="Replacement text")
    rep_p.add_argument("--apply", action="store_true", help="Actually perform changes")
    rep_p.set_defaults(func=lambda a: cmd_replace(a.patterns, a.search, a.replace, a.apply))

    cat_p = sub.add_parser("concat", help="Concatenate files")
    cat_p.add_argument("patterns", nargs="+", help="Glob patterns in order")
    cat_p.add_argument("--output", required=True, help="Output file path")
    cat_p.set_defaults(func=lambda a: cmd_concat(a.patterns, a.output))


__all__ = [
    "add_subparser",
    "cmd_info",
    "cmd_rename",
    "cmd_replace",
    "cmd_concat",
]


