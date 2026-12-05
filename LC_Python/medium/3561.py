def are_adjacent(letter1: str, letter2: str) -> bool:
    return abs(ord(letter1) - ord(letter2)) in [1, 25]


class Solution:
    def resultingString(self, s: str) -> str:
        ans = []

        for letter in s:
            if len(ans) > 0 and are_adjacent(ans[-1], letter):
                ans.pop()
            else:
                ans.append(letter)

        return "".join(ans)


print(are_adjacent("a", "z"))
print(are_adjacent("b", "c"))
print(are_adjacent("a", "c"))

sol = Solution()
print(sol.resultingString("abc"))
print(sol.resultingString("acdb"))
print(sol.resultingString("zadb"))
