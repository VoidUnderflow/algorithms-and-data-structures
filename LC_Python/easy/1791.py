from collections import defaultdict


class Solution:
    def findCenter(self, edges: list[list[int]]) -> int:
        counter = defaultdict(int)
        for val in edges[0] + edges[1]:
            counter[val] += 1

        for val, count in counter.items():
            if count == 2:
                return val
        return -1


sol = Solution()
print(sol.findCenter([[1, 2], [2, 3], [4, 2]]))
print(sol.findCenter([[1, 2], [5, 1], [1, 3], [1, 4]]))
