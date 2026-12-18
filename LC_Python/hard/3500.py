class Solution:
    def minimumCost(self, nums: list[int], cost: list[int], k: int) -> int:
        N = len(nums)

        nums_prefix, cost_prefix = [0], [0]
        for idx in range(N):
            nums_prefix.append(nums_prefix[-1] + nums[idx])
            cost_prefix.append(cost_prefix[-1] + cost[idx])

        min_cost = [0] * (N + 1)
        for ii in range(1, N + 1):
            min_cost[ii] = min(
                [
                    min_cost[jj]
                    + nums_prefix[ii] * (cost_prefix[ii] - cost_prefix[jj])
                    + k * (cost_prefix[N] - cost_prefix[jj])
                    for jj in range(ii)
                ]
            )
        return min_cost[N]


sol = Solution()
print(sol.minimumCost([3, 1, 4], [4, 6, 6], 1))
print(sol.minimumCost([4, 8, 5, 1, 14, 2, 2, 12, 1], [7, 2, 8, 4, 2, 2, 1, 1, 2], 7))
