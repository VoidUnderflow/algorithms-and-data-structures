class Solution:
    def flipLights(self, N: int, presses: int) -> int:
        N = min(N, 3)
        idx = N - 1

        if presses == 0:
            return 1
        elif presses == 1:
            return [2, 3, 4][idx]
        elif presses == 2:
            return [2, 4, 7][idx]
        return [2, 4, 8][idx]


sol = Solution()
print(sol.flipLights(3, 1))
print(sol.flipLights(2, 1))
print(sol.flipLights(1, 1))
