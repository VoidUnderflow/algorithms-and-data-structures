class Solution:
    def canMakeSubsequence(self, s: str, t: str) -> bool:
        if len(s) > len(t):
            return False

        N = len(s)

        def match(char: str, matched_so_far: int) -> int:
            if matched_so_far < N and s[matched_so_far] == char:
                return matched_so_far + 1
            return matched_so_far

        # matched[x] = max match with <= x swaps
        matched = [0, 0]

        for char in t:
            matched[1] = min(N, max(matched[0] + 1, match(char, matched[1])))
            matched[0] = match(char, matched[0])

        return matched[1] == N


sol = Solution()
print(sol.canMakeSubsequence("cat", "chat"))
print(sol.canMakeSubsequence("plane", "apple"))
print(sol.canMakeSubsequence("bla", "blbx"))
