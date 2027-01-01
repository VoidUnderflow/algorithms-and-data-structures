from random import randint

_FIRST_BAD_VERSION = randint(1, 2**31 - 1)
print(f"First bad version: {_FIRST_BAD_VERSION}")


def isBadVersion(x: int) -> bool:
    return x == _FIRST_BAD_VERSION


class Solution:
    def firstBadVersion(self, n: int) -> int:
        if n == 1:
            return 1

        lo, hi = 1, n
        while lo < hi:
            mid = (lo + hi) // 2
            if isBadVersion(mid):
                hi = mid
            else:
                lo = mid + 1
        return hi


sol = Solution()
print(f"The bad version is: {sol.firstBadVersion(_FIRST_BAD_VERSION + 3000)}")
