"""Scan NeetCode 150 submission files and render the progress table.

A problem counts as submitted when a source file lives in a directory named
with that problem's NeetCode slug (or its LeetCode slug). The README count is
how many catalog problems have such a file.
"""

from __future__ import annotations

import difflib
import os
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

START = "<!-- progress:start -->"
END = "<!-- progress:end -->"

# Directory names for the patterns in data/neetcode150.json, in roadmap order.
PATTERN_DIRS: dict[str, str] = {
    "Arrays & Hashing": "arrays-and-hashing",
    "Two Pointers": "two-pointers",
    "Sliding Window": "sliding-window",
    "Stack": "stack",
    "Binary Search": "binary-search",
    "Linked List": "linked-list",
    "Trees": "trees",
    "Heap / Priority Queue": "heap-priority-queue",
    "Backtracking": "backtracking",
    "Tries": "tries",
    "Graphs": "graphs",
    "Advanced Graphs": "advanced-graphs",
    "1-D Dynamic Programming": "1d-dynamic-programming",
    "2-D Dynamic Programming": "2d-dynamic-programming",
    "Greedy": "greedy",
    "Intervals": "intervals",
    "Math & Geometry": "math-and-geometry",
    "Bit Manipulation": "bit-manipulation",
}

# Extensions NeetCode's sync uses, plus the C family it also emits.
CODE_EXTS = frozenset(
    {
        ".py",
        ".js",
        ".ts",
        ".java",
        ".cpp",
        ".cc",
        ".cxx",
        ".c",
        ".h",
        ".hpp",
        ".cs",
        ".go",
        ".rs",
        ".kt",
        ".swift",
        ".sql",
        ".rb",
        ".scala",
        ".dart",
    }
)

SKIP_DIRS = frozenset(
    {
        ".git",
        ".github",
        ".pytest_cache",
        ".venv",
        "__pycache__",
        "data",
        "node_modules",
        "scripts",
        "tests",
        "venv",
    }
)


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def catalog_path(root: Path) -> Path:
    return root / "data" / "neetcode150.json"


def load_catalog(root: Path) -> list[dict]:
    import json

    path = catalog_path(root)
    doc = json.loads(path.read_text(encoding="utf-8"))
    problems = doc["problems"]
    missing = sorted({p["pattern"] for p in problems} - set(PATTERN_DIRS))
    if missing:
        raise ValueError(f"no folder name for patterns: {', '.join(missing)}")
    return problems


def index_by_slug(problems: list[dict]) -> dict[str, dict]:
    """Map both the NeetCode slug and the LeetCode slug to one problem."""
    by_slug: dict[str, dict] = {}
    for problem in problems:
        for key in (problem["slug"], problem["leetcode_slug"]):
            previous = by_slug.get(key)
            if previous is not None and previous["slug"] != problem["slug"]:
                raise ValueError(f"slug {key!r} is used by two problems")
            by_slug[key] = problem
    return by_slug


def iter_code_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")
        )
        for name in filenames:
            if name.startswith("."):
                continue
            path = Path(dirpath) / name
            if path.suffix.lower() in CODE_EXTS:
                found.append(path)
    return sorted(found)


def problem_for(path: Path, by_slug: dict[str, dict]) -> dict | None:
    """The file's parent directory when that directory is named with a slug.

    NeetCode's layout is ``<anywhere>/<slug>/submission-N.py``. Matching only
    the immediate parent keeps a pattern folder that shares a name with a
    problem (``binary-search/``) from claiming every file nested under it.
    """
    return by_slug.get(path.parent.name)


def canonical_dir(root: Path, problem: dict) -> Path:
    return root / PATTERN_DIRS[problem["pattern"]] / problem["slug"]


@dataclass
class Scan:
    problems: list[dict]
    files_by_slug: dict[str, list[Path]] = field(default_factory=dict)
    unlisted: list[Path] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.problems)

    @property
    def solved(self) -> int:
        return sum(1 for problem in self.problems if self.files_by_slug.get(problem["slug"]))


def scan(root: Path) -> Scan:
    problems = load_catalog(root)
    by_slug = index_by_slug(problems)
    result = Scan(problems=problems)
    for path in iter_code_files(root):
        problem = problem_for(path, by_slug)
        if problem is None:
            result.unlisted.append(path)
            continue
        result.files_by_slug.setdefault(problem["slug"], []).append(path)
    return result


def _submission_index(path: Path) -> int:
    stem = path.stem
    prefix = "submission-"
    if stem.startswith(prefix) and stem[len(prefix) :].isdigit():
        return int(stem[len(prefix) :])
    return -1


def preferred_file(files: list[Path]) -> Path:
    """Highest submission-N, then the path, so the choice is stable."""
    return max(files, key=lambda path: (_submission_index(path), path.as_posix()))


def _rel_link(root: Path, path: Path) -> str:
    rel = path.relative_to(root).as_posix()
    href = quote(rel, safe="/")
    return f"[{rel}]({href})"


def render_progress(root: Path, result: Scan | None = None) -> str:
    result = scan(root) if result is None else result
    lines = [
        f"**{result.solved} / {result.total}** problems have a submission file in this repo.",
        "",
        "| Pattern | On disk |",
        "| --- | --- |",
    ]
    seen: list[str] = []
    for problem in result.problems:
        if problem["pattern"] not in seen:
            seen.append(problem["pattern"])
    for pattern in seen:
        group = [p for p in result.problems if p["pattern"] == pattern]
        have = sum(1 for p in group if result.files_by_slug.get(p["slug"]))
        lines.append(f"| {pattern} | {have} / {len(group)} |")

    submitted = [p for p in result.problems if result.files_by_slug.get(p["slug"])]
    if submitted:
        lines.extend(
            [
                "",
                "### Files",
                "",
                "| Problem | Difficulty | Pattern | Submission |",
                "| --- | --- | --- | --- |",
            ]
        )
        for problem in submitted:
            files = result.files_by_slug[problem["slug"]]
            chosen = preferred_file(files)
            extra = f" ({len(files)} files)" if len(files) > 1 else ""
            title = problem["title"].replace("|", "\\|")
            link = f"[{title}](https://neetcode.io/problems/{problem['slug']})"
            lines.append(
                f"| {link} | {problem['difficulty']} | {problem['pattern']} | "
                f"{_rel_link(root, chosen)}{extra} |"
            )

    if result.unlisted:
        lines.extend(["", "### Not in the NeetCode 150 snapshot", ""])
        lines.append(
            "These files are outside `data/neetcode150.json`, so they are not part of the count above."
        )
        lines.append("")
        lines.extend(["| Path |", "| --- |"])
        for path in result.unlisted:
            lines.append(f"| {_rel_link(root, path)} |")

    lines.extend(
        [
            "",
            "Regenerate this table with `python scripts/progress.py` after adding a file.",
        ]
    )
    return "\n".join(lines)


def splice(readme: str, section: str) -> str:
    if START not in readme or END not in readme:
        raise ValueError("README is missing <!-- progress:start --> and <!-- progress:end --> markers")
    before, rest = readme.split(START, 1)
    _, after = rest.split(END, 1)
    body = section.strip("\n")
    return f"{before}{START}\n{body}\n{END}{after}"


def write_progress(root: Path) -> tuple[bool, str]:
    """Rewrite the progress section. Return (changed, rendered section)."""
    path = root / "README.md"
    current = path.read_text(encoding="utf-8")
    section = render_progress(root)
    updated = splice(current, section)
    if updated != current:
        path.write_text(updated, encoding="utf-8")
    return updated != current, section


def progress_diff(root: Path) -> str:
    path = root / "README.md"
    current = path.read_text(encoding="utf-8")
    updated = splice(current, render_progress(root))
    if current == updated:
        return ""
    return "".join(
        difflib.unified_diff(
            current.splitlines(True),
            updated.splitlines(True),
            fromfile="README.md",
            tofile="README.md (from files)",
        )
    )


@dataclass
class OrganizeResult:
    moved: list[tuple[str, str]] = field(default_factory=list)
    removed_duplicates: list[str] = field(default_factory=list)
    conflicts: list[tuple[str, str]] = field(default_factory=list)


def _same(a: Path, b: Path) -> bool:
    return a.resolve() == b.resolve()


def _problem_dirs(root: Path) -> list[tuple[Path, dict]]:
    problems = load_catalog(root)
    by_slug = index_by_slug(problems)
    found: dict[Path, tuple[Path, dict]] = {}
    for path in iter_code_files(root):
        parent = path.parent
        problem = by_slug.get(parent.name)
        if problem is None:
            continue
        found[parent.resolve()] = (parent, problem)
    return list(found.values())


def _add_conflict(result: OrganizeResult, src: str, dest: str) -> None:
    pair = (src, dest)
    if pair not in result.conflicts:
        result.conflicts.append(pair)


def _merge_into(src: Path, dest: Path, result: OrganizeResult, stop: Path) -> None:
    """Move files from src into an existing dest. Leave differing files put."""
    files = [p for p in src.rglob("*") if p.is_file()]
    for path in files:
        rel = path.relative_to(src)
        target = dest / rel
        display_src = path.as_posix()
        display_dst = target.as_posix()
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(path), str(target))
            result.moved.append((display_src, display_dst))
            continue
        if path.read_bytes() == target.read_bytes():
            path.unlink()
            result.removed_duplicates.append(display_src)
            continue
        _add_conflict(result, display_src, display_dst)
    _prune_empty(src, stop)


def _prune_empty(start: Path, stop: Path) -> None:
    """Remove empty directories up to, but not including, ``stop``."""
    cur = start
    while cur.exists() and cur.is_dir() and cur.resolve() != stop.resolve():
        if any(cur.iterdir()):
            return
        parent = cur.parent
        cur.rmdir()
        cur = parent


def _nest_loose_files(src: Path, dest: Path, result: OrganizeResult) -> bool:
    """Move files sitting directly in ``src`` down into the slug folder.

    Returns True when a file was moved or a duplicate was removed. This is
    the Binary Search case: the pattern folder is also a problem slug, so
    moving the directory into itself is not a legal rename.
    """
    dest.mkdir(parents=True, exist_ok=True)
    changed = False
    for path in list(src.iterdir()):
        if not path.is_file() or path.name.startswith("."):
            continue
        target = dest / path.name
        if target.exists():
            if path.read_bytes() == target.read_bytes():
                path.unlink()
                result.removed_duplicates.append(path.as_posix())
                changed = True
            else:
                _add_conflict(result, path.as_posix(), target.as_posix())
            continue
        shutil.move(str(path), str(target))
        result.moved.append((path.as_posix(), target.as_posix()))
        changed = True
    return changed


def organize(root: Path) -> OrganizeResult:
    """Move slug folders into ``<pattern>/<neetcode-slug>/``.

    Identical copies already at the destination are removed. A file that
    differs from the destination is left where it is and reported.
    """
    result = OrganizeResult()
    stalled: set[Path] = set()
    while True:
        progressed = False
        for src, problem in _problem_dirs(root):
            if not src.exists() or src.resolve() in stalled:
                continue
            dest = canonical_dir(root, problem)
            if _same(src, dest):
                continue
            try:
                dest.resolve().relative_to(src.resolve())
                inside = True
            except ValueError:
                inside = False
            if inside or _same(src, dest.parent):
                if _nest_loose_files(src, dest, result):
                    progressed = True
                    break
                stalled.add(src.resolve())
                continue
            if not dest.exists():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dest))
                result.moved.append((src.as_posix(), dest.as_posix()))
                _prune_empty(src.parent, root)
                progressed = True
                break
            before = (len(result.moved), len(result.removed_duplicates))
            _merge_into(src, dest, result, root)
            if (len(result.moved), len(result.removed_duplicates)) != before:
                progressed = True
                break
            stalled.add(src.resolve())
        if not progressed:
            break
    return result
