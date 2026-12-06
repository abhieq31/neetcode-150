import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent.parent / "Data Structures & Algorithms"


def load_solution(rel_path: str):
    path = ROOT / rel_path
    spec = importlib.util.spec_from_file_location("sol_mod", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod.Solution()


class TestNeetCodeSolutions(unittest.TestCase):
    def test_group_anagrams(self):
        sol = load_solution("anagram-groups/submission-5.py")
        grouped = sol.groupAnagrams(["eat", "tea", "tan", "ate", "nat", "bat"])
        normalized = sorted(sorted(group) for group in grouped)
        self.assertEqual(normalized, [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]])
        self.assertEqual(sol.groupAnagrams([""]), [[""]])
        self.assertEqual(sol.groupAnagrams(["a"]), [["a"]])

    def test_valid_sudoku(self):
        sol = load_solution("valid-sudoku/submission-0.py")
        valid_board = [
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
        self.assertTrue(sol.isValidSudoku(valid_board))

        invalid_box = [row[:] for row in valid_board]
        invalid_box[0][0] = "8"
        self.assertFalse(sol.isValidSudoku(invalid_box))


if __name__ == "__main__":
    unittest.main()
