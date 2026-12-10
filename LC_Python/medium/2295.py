from collections import defaultdict


class Solution:
    def arrayChange(self, nums: list[int], operations: list[list[int]]) -> list[int]:
        num_to_indices = defaultdict(set)
        for idx, num in enumerate(nums):
            num_to_indices[num].add(idx)

        for from_num, to_num in operations:
            num_to_indices[to_num] = num_to_indices[to_num].union(
                num_to_indices[from_num]
            )
            del num_to_indices[from_num]

        ans = [0] * len(nums)
        for num in num_to_indices:
            for idx in num_to_indices[num]:
                ans[idx] = num

        return ans


sol = Solution()
print(sol.arrayChange([1, 2, 4, 6], [[1, 3], [4, 7], [6, 1]]))
print(sol.arrayChange([1, 2], [[1, 3], [2, 1], [3, 2]]))
