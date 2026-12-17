# 3738 with a few changes.
class Solution:
    def longestArithmetic(self, nums: list[int]) -> int:
        N = len(nums)

        # Any two numbers form an arithmetic sequence.
        prefix, suffix = [2] * N, [2] * N
        prefix[0], suffix[N - 1] = 1, 1

        for idx in range(2, N):
            if nums[idx] - nums[idx - 1] == nums[idx - 1] - nums[idx - 2]:
                prefix[idx] = 1 + prefix[idx - 1]

        for idx in range(N - 3, -1, -1):
            if nums[idx + 1] - nums[idx] == nums[idx + 2] - nums[idx + 1]:
                suffix[idx] = 1 + suffix[idx + 1]

        ans = 1 + max(suffix[1], prefix[N - 2])
        for idx in range(1, N - 1):
            gap = nums[idx + 1] - nums[idx - 1]
            left_seq = idx > 1 and gap == 2 * (nums[idx - 1] - nums[idx - 2])
            right_seq = idx < N - 2 and gap == 2 * (nums[idx + 2] - nums[idx + 1])

            ans = max(ans, 1 + prefix[idx - 1], 1 + suffix[idx + 1])
            if left_seq and right_seq:
                ans = max(ans, 1 + prefix[idx - 1] + suffix[idx + 1])
            elif left_seq:
                ans = max(ans, 2 + prefix[idx - 1])
            elif right_seq:
                ans = max(ans, 2 + suffix[idx + 1])

        return ans


sol = Solution()
print(sol.longestArithmetic([9, 7, 5, 10, 1]))
print(sol.longestArithmetic([1, 2, 6, 7]))
