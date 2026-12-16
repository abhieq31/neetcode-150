"""The progress table and the organizer follow the files, not a hand-written count."""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import nc150

ROOT = Path(__file__).resolve().parents[1]


def _mini_catalog(root: Path) -> None:
    """A two-problem catalog so tests do not depend on the full snapshot."""
    doc = {
        "source": "test",
        "extracted": "2026-12-16",
        "problems": [
            {
                "title": "Group Anagrams",
                "pattern": "Arrays & Hashing",
                "difficulty": "Medium",
                "slug": "anagram-groups",
                "leetcode_slug": "group-anagrams",
            },
            {
                "title": "Valid Sudoku",
                "pattern": "Arrays & Hashing",
                "difficulty": "Medium",
                "slug": "valid-sudoku",
                "leetcode_slug": "valid-sudoku",
            },
            {
                "title": "Binary Search",
                "pattern": "Binary Search",
                "difficulty": "Easy",
                "slug": "binary-search",
                "leetcode_slug": "binary-search",
            },
        ],
    }
    data = root / "data"
    data.mkdir(parents=True, exist_ok=True)
    (data / "neetcode150.json").write_text(json.dumps(doc), encoding="utf-8")
    (root / "README.md").write_text(
        "# Test\n\n<!-- progress:start -->\n<!-- progress:end -->\n\n## After\n",
        encoding="utf-8",
    )


def _write_submission(root: Path, *parts: str, body: str = "x = 1\n") -> Path:
    path = root.joinpath(*parts)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    return path


def test_catalog_snapshot_is_the_neetcode_150():
    problems = nc150.load_catalog(ROOT)
    slugs = [p["slug"] for p in problems]
    assert len(problems) == 150
    assert len(set(slugs)) == 150
    assert len({p["leetcode_slug"] for p in problems}) == 150
    assert {p["pattern"] for p in problems} == set(nc150.PATTERN_DIRS)
    by_slug = {p["slug"]: p for p in problems}
    assert by_slug["anagram-groups"]["pattern"] == "Arrays & Hashing"
    assert by_slug["valid-sudoku"]["title"] == "Valid Sudoku"
    # Folder names have to be unique or two patterns would share a directory.
    assert len(set(nc150.PATTERN_DIRS.values())) == len(nc150.PATTERN_DIRS)


def test_real_repo_counts_the_files_on_disk():
    result = nc150.scan(ROOT)
    by_slug = {problem["slug"]: problem for problem in result.problems}
    assert result.total == len(result.problems) == 150
    assert result.solved == sum(1 for slug in result.files_by_slug if result.files_by_slug[slug])
    for slug, files in result.files_by_slug.items():
        problem = by_slug[slug]
        names = {problem["slug"], problem["leetcode_slug"]}
        assert files
        assert all(path.parent.name in names for path in files)


def test_pattern_rows_sum_to_the_header():
    section = nc150.render_progress(ROOT)
    header = re.search(r"\*\*(\d+) / (\d+)\*\*", section)
    assert header is not None
    solved, total = int(header.group(1)), int(header.group(2))
    rows = re.findall(r"^\| .+ \| (\d+) / (\d+) \|$", section, re.M)
    assert rows
    assert sum(int(have) for have, _ in rows) == solved
    assert sum(int(out_of) for _, out_of in rows) == total
    assert total == len(nc150.load_catalog(ROOT))


def test_readme_table_matches_the_files():
    diff = nc150.progress_diff(ROOT)
    assert diff == "", diff


def test_drop_folder_counts_before_it_is_organized(tmp_path: Path):
    _mini_catalog(tmp_path)
    _write_submission(
        tmp_path,
        "Data Structures & Algorithms",
        "anagram-groups",
        "submission-5.py",
    )
    result = nc150.scan(tmp_path)
    assert result.solved == 1
    section = nc150.render_progress(tmp_path, result)
    assert "**1 / 3**" in section
    assert "Arrays & Hashing | 1 / 2" in section
    assert "Binary Search | 0 / 1" in section
    assert "anagram-groups/submission-5.py" in section


def test_unlisted_file_is_shown_and_not_counted(tmp_path: Path):
    _mini_catalog(tmp_path)
    _write_submission(tmp_path, "notes", "scratch.py")
    result = nc150.scan(tmp_path)
    assert result.solved == 0
    section = nc150.render_progress(tmp_path, result)
    assert "scratch.py" in section
    assert "Not in the NeetCode 150 snapshot" in section
    assert "Arrays & Hashing | 0 / 2" in section


def test_progress_check_preserves_text_outside_the_markers(tmp_path: Path):
    _mini_catalog(tmp_path)
    changed, _ = nc150.write_progress(tmp_path)
    assert changed is True
    text = (tmp_path / "README.md").read_text(encoding="utf-8")
    assert text.startswith("# Test\n")
    assert text.endswith("## After\n")
    assert nc150.progress_diff(tmp_path) == ""
    changed_again, _ = nc150.write_progress(tmp_path)
    assert changed_again is False


def test_higher_submission_number_is_the_one_linked(tmp_path: Path):
    _mini_catalog(tmp_path)
    folder = ("arrays-and-hashing", "anagram-groups")
    _write_submission(tmp_path, *folder, "submission-0.py")
    _write_submission(tmp_path, *folder, "submission-5.py")
    section = nc150.render_progress(tmp_path)
    assert "submission-5.py" in section
    assert "(2 files)" in section


def test_organize_moves_a_sync_drop_and_is_idempotent(tmp_path: Path):
    _mini_catalog(tmp_path)
    src = _write_submission(
        tmp_path,
        "Data Structures & Algorithms",
        "valid-sudoku",
        "submission-0.py",
        body="class Solution:\n    pass\n",
    )
    original = src.read_bytes()
    first = nc150.organize(tmp_path)
    dest = tmp_path / "arrays-and-hashing" / "valid-sudoku" / "submission-0.py"
    assert dest.read_bytes() == original
    assert not src.exists()
    assert len(first.moved) == 1
    second = nc150.organize(tmp_path)
    assert second.moved == []
    assert second.conflicts == []


def test_organize_removes_an_identical_duplicate_and_moves_a_new_attempt(tmp_path: Path):
    _mini_catalog(tmp_path)
    body = "same = True\n"
    _write_submission(tmp_path, "arrays-and-hashing", "anagram-groups", "submission-1.py", body=body)
    _write_submission(
        tmp_path,
        "Data Structures & Algorithms",
        "anagram-groups",
        "submission-1.py",
        body=body,
    )
    _write_submission(
        tmp_path,
        "Data Structures & Algorithms",
        "anagram-groups",
        "submission-2.py",
        body="newer = True\n",
    )
    result = nc150.organize(tmp_path)
    filed = tmp_path / "arrays-and-hashing" / "anagram-groups"
    assert (filed / "submission-1.py").read_text(encoding="utf-8") == body
    assert (filed / "submission-2.py").read_text(encoding="utf-8") == "newer = True\n"
    assert any(src.endswith("submission-1.py") for src in result.removed_duplicates)
    assert not (tmp_path / "Data Structures & Algorithms").exists()
    assert result.conflicts == []


def test_organize_does_not_overwrite_a_different_file(tmp_path: Path):
    _mini_catalog(tmp_path)
    _write_submission(
        tmp_path,
        "arrays-and-hashing",
        "anagram-groups",
        "submission-1.py",
        body="filed = True\n",
    )
    _write_submission(
        tmp_path,
        "Data Structures & Algorithms",
        "anagram-groups",
        "submission-1.py",
        body="synced = True\n",
    )
    result = nc150.organize(tmp_path)
    filed = tmp_path / "arrays-and-hashing" / "anagram-groups" / "submission-1.py"
    drop = tmp_path / "Data Structures & Algorithms" / "anagram-groups" / "submission-1.py"
    assert filed.read_text(encoding="utf-8") == "filed = True\n"
    assert drop.read_text(encoding="utf-8") == "synced = True\n"
    assert result.conflicts
    # A second run reports the same conflict and still does not clobber the file.
    again = nc150.organize(tmp_path)
    assert again.moved == []
    assert filed.read_text(encoding="utf-8") == "filed = True\n"


def test_organize_nests_a_file_sitting_in_the_binary_search_pattern_dir(tmp_path: Path):
    _mini_catalog(tmp_path)
    _write_submission(tmp_path, "binary-search", "submission-0.py", body="answer = 1\n")
    # Another problem already filed in the same pattern directory.
    _write_submission(
        tmp_path,
        "binary-search",
        "eating-bananas",
        "submission-0.py",
        body="bananas = 1\n",
    )
    # eating-bananas is not in the mini catalog, so it stays a plain folder.
    result = nc150.organize(tmp_path)
    nested = tmp_path / "binary-search" / "binary-search" / "submission-0.py"
    assert nested.read_text(encoding="utf-8") == "answer = 1\n"
    assert not (tmp_path / "binary-search" / "submission-0.py").exists()
    assert (tmp_path / "binary-search" / "eating-bananas" / "submission-0.py").is_file()
    assert result.conflicts == []


def test_scripts_and_tests_are_not_counted_as_submissions(tmp_path: Path):
    shutil.copytree(ROOT / "data", tmp_path / "data")
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "progress.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_solutions.py").write_text("x = 1\n", encoding="utf-8")
    result = nc150.scan(tmp_path)
    assert result.solved == 0
    assert result.unlisted == []
