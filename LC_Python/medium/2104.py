class Solution:
    def subArrayRanges(self, nums: list[int]) -> int:
        N = len(nums)
        ans = 0

        for left in range(N):
            min_so_far, max_so_far = nums[left], nums[left]
            for right in range(left + 1, N):
                min_so_far = min(min_so_far, nums[right])
                max_so_far = max(max_so_far, nums[right])
                ans += max_so_far - min_so_far

        return ans


sol = Solution()
print(sol.subArrayRanges([1, 2, 3]))
print(sol.subArrayRanges([1, 3, 3]))
