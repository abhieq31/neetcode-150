#!/usr/bin/env python3
"""Rewrite the README progress table from the submission files on disk."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import nc150


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit 1 if the README table does not match the files",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=nc150.repo_root(),
        help="repository root (default: this repo)",
    )
    args = parser.parse_args(argv)
    root = args.root.resolve()

    if args.check:
        diff = nc150.progress_diff(root)
        if diff:
            sys.stderr.write(diff)
            if not diff.endswith("\n"):
                sys.stderr.write("\n")
            print("README progress table is stale. Run: python scripts/progress.py", file=sys.stderr)
            return 1
        print("README.md already matches the files.")
        return 0

    changed, section = nc150.write_progress(root)
    first = section.splitlines()[0]
    if changed:
        print(f"Wrote the progress table to README.md ({first}).")
    else:
        print(f"README.md already matches the files ({first}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
