class Solution:
    def maxProduct(self, nums: list[int]) -> int:
        if len(nums) == 3:
            if sum([1 if x == 0 else 0 for x in nums]) >= 2:
                return 0

        top_2 = [0, 0]
        for num in nums:
            if abs(num) > top_2[1]:
                top_2 = [top_2[1], abs(num)]
            elif abs(num) > top_2[0]:
                top_2[0] = abs(num)
        return top_2[0] * top_2[1] * 10**5


sol = Solution()
print(sol.maxProduct([-5, 7, 0]))
print(sol.maxProduct([-4, -2, -1, -3]))
print(sol.maxProduct([0, 10, 0]))
