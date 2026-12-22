from collections import Counter


class Solution:
    def minDeletion(self, s: str, k: int) -> int:
        return sum([count for (_, count) in (Counter(s).most_common())[k:]])


sol = Solution()
print(sol.minDeletion("abc", 2))
print(sol.minDeletion("aabb", 2))
print(sol.minDeletion("yyyzz", 1))
