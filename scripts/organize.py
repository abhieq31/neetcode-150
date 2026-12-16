#!/usr/bin/env python3
"""File NeetCode sync drops into pattern folders.

NeetCode writes ``Data Structures & Algorithms/<slug>/``. This moves that
folder to ``<pattern>/<slug>/`` using ``data/neetcode150.json``. Solution
files are moved, not edited.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import nc150


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=nc150.repo_root())
    args = parser.parse_args(argv)
    root = args.root.resolve()
    result = nc150.organize(root)

    def show(path: str) -> str:
        candidate = Path(path)
        try:
            return candidate.resolve().relative_to(root).as_posix()
        except ValueError:
            return path

    if not result.moved and not result.removed_duplicates and not result.conflicts:
        print("Nothing to move.")
        return 0

    for src, dest in result.moved:
        print(f"moved {show(src)} -> {show(dest)}")
    for src in result.removed_duplicates:
        print(f"removed duplicate {show(src)}")
    for src, dest in result.conflicts:
        print(
            f"left in place; destination differs: {show(src)} -> {show(dest)}",
            file=sys.stderr,
        )

    if result.conflicts:
        print(
            "Organize stopped short of overwriting a file that differs from the destination.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
