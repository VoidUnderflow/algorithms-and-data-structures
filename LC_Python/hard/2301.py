from collections import defaultdict


class Solution:
    def matchReplacement(self, s: str, sub: str, mappings: list[list[str]]) -> bool:
        swaps = defaultdict(set)
        for x, y in mappings:
            swaps[x].add(y)

        for ii in range(len(s) - len(sub) + 1):
            replacement_possible = True
            for jj in range(len(sub)):
                if s[ii + jj] != sub[jj] and s[ii + jj] not in swaps[sub[jj]]:
                    replacement_possible = False
                    break

            if replacement_possible:
                return True

        return False


sol = Solution()
print(sol.matchReplacement("fool3e7bar", "leet", [["e", "3"], ["t", "7"], ["t", "8"]]))
print(sol.matchReplacement("fooleetbar", "f00l", [["o", "0"]]))
print(
    sol.matchReplacement(
        "Fool33tbaR",
        "leetd",
        [["e", "3"], ["t", "7"], ["t", "8"], ["d", "b"], ["p", "b"]],
    )
)
print(sol.matchReplacement("blablx", "glt", [["t", "x"], ["g", "b"]]))
