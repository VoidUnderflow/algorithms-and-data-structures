from collections import defaultdict


class Solution:
    def smallestStringWithSwaps(self, s: str, pairs: list[list[int]]) -> str:
        N = len(s)

        parent = [idx for idx in range(N)]
        size = [1] * N

        def find(idx: int) -> int:
            if idx == parent[idx]:
                return idx
            parent[idx] = find(parent[idx])
            return parent[idx]

        def union(idx_A: int, idx_B: int):
            root_A = find(idx_A)
            root_B = find(idx_B)

            if root_A == root_B:
                return

            if size[root_A] > size[root_B]:
                root_A, root_B = root_B, root_A

            size[root_B] += size[root_A]
            parent[root_A] = root_B

        for idx_A, idx_B in pairs:
            union(idx_A, idx_B)

        ans = [""] * N
        root_to_indices = defaultdict(list)
        for idx in range(N):
            root = find(idx)
            root_to_indices[root].append(idx)

        for root in root_to_indices:
            sorted_chars = sorted([s[idx] for idx in root_to_indices[root]])
            for idx, char in zip(root_to_indices[root], sorted_chars):
                ans[idx] = char

        return "".join(ans)


sol = Solution()
print(sol.smallestStringWithSwaps("dcab", [[0, 3], [1, 2]]))
print(sol.smallestStringWithSwaps("dcab", [[0, 3], [1, 2], [0, 2]]))
print(sol.smallestStringWithSwaps("cba", [[0, 1], [1, 2]]))
