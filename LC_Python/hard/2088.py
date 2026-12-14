class Solution:
    def countPyramids(self, grid: list[list[int]]) -> int:
        M, N = len(grid), len(grid[0])
        ans = 0

        dp = [[0 for _ in range(N)] for _ in range(M)]
        for ii in range(M - 1, -1, -1):
            for jj in range(N):
                if grid[ii][jj] == 0:
                    dp[ii][jj] = -1
                elif ii == M - 1 or jj == 0 or jj == N - 1:
                    dp[ii][jj] = 0
                else:
                    dp[ii][jj] = (
                        min(dp[ii + 1][jj - 1], dp[ii + 1][jj], dp[ii + 1][jj + 1]) + 1
                    )
                    ans += dp[ii][jj]

        for ii in range(M):
            for jj in range(N):
                if grid[ii][jj] == 0:
                    dp[ii][jj] = -1
                elif ii == 0 or jj == 0 or jj == N - 1:
                    dp[ii][jj] = 0
                else:
                    dp[ii][jj] = (
                        min(dp[ii - 1][jj - 1], dp[ii - 1][jj], dp[ii - 1][jj + 1]) + 1
                    )
                    ans += dp[ii][jj]

        return ans


sol = Solution()
print(sol.countPyramids([[0, 1, 1, 0], [1, 1, 1, 1]]))
print(sol.countPyramids([[1, 1, 1], [1, 1, 1]]))
print(
    sol.countPyramids(
        [[1, 1, 1, 1, 0], [1, 1, 1, 1, 1], [1, 1, 1, 1, 1], [0, 1, 0, 0, 1]]
    )
)
