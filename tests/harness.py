"""Load a NeetCode submission without editing the file.

NeetCode's editor injects common imports. A synced file can use ``List`` or
``defaultdict`` without importing them. The loader provides those names so a
test can import the submission as it was synced.
"""

from __future__ import annotations

from pathlib import Path

import pytest

import nc150

# Names the NeetCode Python starter commonly provides. This is the test
# loader only; it is not written back into the submission.
_PREAMBLE = "\n".join(
    [
        "from typing import Any, Dict, List, Optional, Set, Tuple",
        "from collections import Counter, defaultdict, deque",
        "import heapq",
        "",
    ]
)


def latest_submission(root: Path, slug: str) -> Path | None:
    result = nc150.scan(root)
    files = [path for path in result.files_by_slug.get(slug, []) if path.suffix.lower() == ".py"]
    if not files:
        return None
    return nc150.preferred_file(files)


def require_submission(root: Path, slug: str) -> Path:
    path = latest_submission(root, slug)
    if path is None:
        pytest.skip(f"no submission file for {slug}")
    return path


def load_solution(path: Path):
    source = path.read_text(encoding="utf-8")
    module: dict = {"__file__": str(path), "__name__": f"submission_{path.stem.replace('-', '_')}"}
    exec(compile(_PREAMBLE + source, str(path), "exec"), module)
    solution = module.get("Solution")
    if solution is None:
        raise AssertionError(f"{path} does not define Solution")
    return solution()
