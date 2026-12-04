class Solution:
    def firstMatchingIndex(self, s: str) -> int:
        N = len(s)

        for idx in range(N // 2 + 1):
            if s[idx] == s[N - idx - 1]:
                return idx
        return -1


sol = Solution()
print(sol.firstMatchingIndex("abcacbd"))
print(sol.firstMatchingIndex("abc"))
print(sol.firstMatchingIndex("zbac"))
