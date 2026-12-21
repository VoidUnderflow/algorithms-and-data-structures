from functools import cache


# max 3 digits in a row
# guaranteed s[idx] is a digit
def get_numbers(s: str, idx: int) -> list[int]:
    numbers = []
    for di in range(3):
        if idx + di == len(s) or not s[idx + di].isdigit():
            break
        numbers.append(int(s[idx : (idx + di + 1)]))
    return numbers


class Solution:
    def possiblyEquals(self, s1: str, s2: str) -> bool:
        N1, N2 = len(s1), len(s2)

        @cache
        def dp(idx1: int, idx2: int, delta: int) -> bool:
            """delta > 0 => s1 is ahead by delta wildcards & vice versa"""
            if idx1 == N1 and idx2 == N2:
                return delta == 0
            elif idx1 < N1 and s1[idx1].isdigit():
                return any(
                    dp(idx1 + len(str(num)), idx2, delta + num)
                    for num in get_numbers(s1, idx1)
                )
            elif idx2 < N2 and s2[idx2].isdigit():
                return any(
                    dp(idx1, idx2 + len(str(num)), delta - num)
                    for num in get_numbers(s2, idx2)
                )

            if delta > 0:
                return idx2 < N2 and dp(idx1, idx2 + 1, delta - 1)
            elif delta < 0:
                return idx1 < N1 and dp(idx1 + 1, idx2, delta + 1)
            return (
                idx1 < N1
                and idx2 < N2
                and s1[idx1] == s2[idx2]
                and dp(idx1 + 1, idx2 + 1, 0)
            )

        return dp(0, 0, 0)


sol = Solution()
print(sol.possiblyEquals("internationalization", "i18n"))
print(sol.possiblyEquals("l123e", "44"))
print(sol.possiblyEquals("a5b", "c5b"))
