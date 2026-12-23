class Solution:
    def appealSum(self, s: str) -> int:
        last_occ = dict()
        dp = [0] * (len(s) + 1)

        for idx, char in enumerate(s):
            last_idx = last_occ.get(char, -1)

            diff = idx - last_idx
            dp[idx] = dp[idx - 1] + diff

            last_occ[char] = idx

        return sum(dp)


sol = Solution()
print(sol.appealSum("abbca"))
print(sol.appealSum("code"))
