class Solution:
    def minimumAverageDifference(self, nums: list[int]) -> int:
        N = len(nums)

        if N == 1:
            return 0

        left_sum, right_sum = 0, sum(nums)

        min_diff = right_sum // N
        min_idx = N - 1

        for idx in range(N - 1):
            left_sum += nums[idx]
            right_sum -= nums[idx]

            left_avg = left_sum // (idx + 1)
            right_avg = right_sum // (N - idx - 1)
            avg_diff = abs(left_avg - right_avg)

            if avg_diff < min_diff:
                min_diff, min_idx = avg_diff, idx
            elif avg_diff == min_diff:
                min_idx = min(min_idx, idx)

        return min_idx


sol = Solution()
print(sol.minimumAverageDifference([2, 5, 3, 9, 5, 3]))
print(sol.minimumAverageDifference([0]))
print(sol.minimumAverageDifference([0, 0, 0, 0, 0]))
print(sol.minimumAverageDifference([4, 2, 0]))
