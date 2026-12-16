"""Group Anagrams — frequency-signature hashing.

Time:  O(N * K), where N is len(strs) and K is max string length.
Space: O(N * K) for the hash map buckets.
"""

from collections import defaultdict
from typing import List


class Solution:
    def groupAnagrams(self, strs: List[str]) -> List[List[str]]:
        res = defaultdict(list)

        for s in strs:
            count = [0] * 26

            for c in s:
                count[ord(c) - ord("a")] += 1

            res[tuple(count)].append(s)

        return list(res.values())
