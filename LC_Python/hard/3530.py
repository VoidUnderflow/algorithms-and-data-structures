class Solution:
    def maxProfit(self, N: int, edges: list[list[int]], score: list[int]) -> int:
        prev = [0] * N
        for u, v in edges:
            prev[v] |= 1 << u

        nodes = [(1 << x, prev[x], score[x]) for x in range(N)]

        dp = [-1] * (1 << N)
        dp[0] = 0

        for state, profit in enumerate(dp):
            if profit == -1:
                continue

            order_idx = state.bit_count() + 1
            for curr_node, curr_prev, curr_score in nodes:
                if curr_node & state or curr_prev & state != curr_prev:
                    continue

                next_node = state | curr_node

                aux_profit = profit + order_idx * curr_score
                if aux_profit > dp[next_node]:
                    dp[next_node] = aux_profit

        return dp[-1]


sol = Solution()
print(sol.maxProfit(2, [[0, 1]], [2, 3]))
print(sol.maxProfit(3, [[0, 1], [0, 2]], [1, 6, 3]))
