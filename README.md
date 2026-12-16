# NeetCode 150

Python submissions for the [NeetCode 150](https://neetcode.io), filed by pattern. The table is generated from the files in the repo, so the count stays tied to what is actually here.

<!-- progress:start -->
**2 / 150** problems have a submission file in this repo.

| Pattern | On disk |
| --- | --- |
| Arrays & Hashing | 2 / 9 |
| Two Pointers | 0 / 5 |
| Sliding Window | 0 / 6 |
| Stack | 0 / 6 |
| Binary Search | 0 / 7 |
| Linked List | 0 / 11 |
| Trees | 0 / 15 |
| Heap / Priority Queue | 0 / 7 |
| Backtracking | 0 / 10 |
| Tries | 0 / 3 |
| Graphs | 0 / 13 |
| Advanced Graphs | 0 / 6 |
| 1-D Dynamic Programming | 0 / 12 |
| 2-D Dynamic Programming | 0 / 11 |
| Greedy | 0 / 8 |
| Intervals | 0 / 6 |
| Math & Geometry | 0 / 8 |
| Bit Manipulation | 0 / 7 |

### Files

| Problem | Difficulty | Pattern | Submission |
| --- | --- | --- | --- |
| [Group Anagrams](https://neetcode.io/problems/anagram-groups) | Medium | Arrays & Hashing | [arrays-and-hashing/anagram-groups/submission-5.py](arrays-and-hashing/anagram-groups/submission-5.py) |
| [Valid Sudoku](https://neetcode.io/problems/valid-sudoku) | Medium | Arrays & Hashing | [arrays-and-hashing/valid-sudoku/submission-0.py](arrays-and-hashing/valid-sudoku/submission-0.py) |

Regenerate this table with `python scripts/progress.py` after adding a file.
<!-- progress:end -->

## Quickstart

The scripts use the Python standard library. Pytest is only needed to run the cases.

```bash
python scripts/organize.py
python scripts/progress.py
python -m pip install -r requirements-dev.txt
python -m pytest
```

Python 3.9 or newer. `python scripts/progress.py --check` exits 1 when the table and the files disagree.

## How it works

NeetCode's GitHub sync writes each submission to `Data Structures & Algorithms/<slug>/submission-N.py`. `scripts/organize.py` moves that folder to `<pattern>/<slug>/` (Arrays & Hashing becomes `arrays-and-hashing/`) using `data/neetcode150.json`. It changes paths only; the file bytes stay as they were synced. A filed problem looks like `arrays-and-hashing/anagram-groups/submission-5.py`.

`scripts/progress.py` counts a problem when a source file sits in a directory named with its NeetCode slug (the LeetCode slug counts too), then rewrites the table between the HTML comments.

Pytest loads a submission for each case that names its slug. A missing file skips that case. CI also passes when pytest collects no tests.

## Limitations

- A problem is counted when a source file for its slug is in the repo. These scripts do not send code to NeetCode.
- `data/neetcode150.json` is NeetCode's public practice list as of 2026-12-16 (site bundle `main.1ec51a279578a254.js`, 150 problems). A later change to the roadmap shows up after that file is updated.
- The sync keeps writing `Data Structures & Algorithms/`. Run `python scripts/organize.py` and then `python scripts/progress.py` after new files land.
- Cases in `tests/` cover submissions that already have them. A new file is skipped until a case names its slug.
