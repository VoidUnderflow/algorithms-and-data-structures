class Solution:
    def longestSubarray(self, nums: list[int]) -> int:
        if len(nums) == 1:
            return 1

        N = len(nums)
        prefix, suffix = [1] * N, [1] * N

        for idx in range(1, N):
            if nums[idx] >= nums[idx - 1]:
                prefix[idx] = 1 + prefix[idx - 1]

        for idx in range(N - 2, -1, -1):
            if nums[idx] <= nums[idx + 1]:
                suffix[idx] = 1 + suffix[idx + 1]

        ans = 1 + max(suffix[1], prefix[N - 2])
        for idx in range(1, N - 1):
            ans = max(ans, 1 + prefix[idx - 1], 1 + suffix[idx + 1])
            if nums[idx - 1] <= nums[idx + 1]:
                ans = max(ans, 1 + prefix[idx - 1] + suffix[idx + 1])

        return ans


sol = Solution()
print(sol.longestSubarray([1, 2, 3, 1, 2]))
print(sol.longestSubarray([2, 2, 2, 2, 2]))
print(sol.longestSubarray([1]))
print(sol.longestSubarray([200, 1, 2, 3, 4, 5]))
