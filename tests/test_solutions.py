"""Cases for submissions that are already in the repo.

A case whose file is not on disk is skipped. Adding a solution does not
require a new test, and deleting one does not fail the run.
"""

from pathlib import Path

import pytest

import harness

ROOT = Path(__file__).resolve().parents[1]


def _anagram_groups(groups):
    return sorted(sorted(group) for group in groups)


def test_group_anagrams():
    solution = harness.load_solution(harness.require_submission(ROOT, "anagram-groups"))
    grouped = solution.groupAnagrams(["eat", "tea", "tan", "ate", "nat", "bat"])
    assert _anagram_groups(grouped) == [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]]
    assert solution.groupAnagrams([""]) == [[""]]
    assert solution.groupAnagrams(["a"]) == [["a"]]


def test_valid_sudoku():
    solution = harness.load_solution(harness.require_submission(ROOT, "valid-sudoku"))
    board = [
        ["5", "3", ".", ".", "7", ".", ".", ".", "."],
        ["6", ".", ".", "1", "9", "5", ".", ".", "."],
        [".", "9", "8", ".", ".", ".", ".", "6", "."],
        ["8", ".", ".", ".", "6", ".", ".", ".", "3"],
        ["4", ".", ".", "8", ".", "3", ".", ".", "1"],
        ["7", ".", ".", ".", "2", ".", ".", ".", "6"],
        [".", "6", ".", ".", ".", ".", "2", "8", "."],
        [".", ".", ".", "4", "1", "9", ".", ".", "5"],
        [".", ".", ".", ".", "8", ".", ".", "7", "9"],
    ]
    assert solution.isValidSudoku(board) is True

    invalid = [row[:] for row in board]
    invalid[0][0] = "8"
    assert solution.isValidSudoku(invalid) is False


def test_require_submission_skips_when_the_file_is_missing(tmp_path: Path):
    data = tmp_path / "data"
    data.mkdir()
    (data / "neetcode150.json").write_text(
        '{"problems":[{"title":"Group Anagrams","pattern":"Arrays & Hashing",'
        '"difficulty":"Medium","slug":"anagram-groups","leetcode_slug":"group-anagrams"}]}',
        encoding="utf-8",
    )
    with pytest.raises(pytest.skip.Exception):
        harness.require_submission(tmp_path, "anagram-groups")


def test_loader_runs_a_file_that_omits_typing_imports(tmp_path: Path):
    """A synced file may use List without importing it. The loader still runs it."""
    slug = tmp_path / "arrays-and-hashing" / "anagram-groups"
    slug.mkdir(parents=True)
    (slug / "submission-0.py").write_text(
        "class Solution:\n"
        "    def groupAnagrams(self, strs: List[str]) -> List[List[str]]:\n"
        "        return [strs]\n",
        encoding="utf-8",
    )
    solution = harness.load_solution(slug / "submission-0.py")
    assert solution.groupAnagrams(["a"]) == [["a"]]
