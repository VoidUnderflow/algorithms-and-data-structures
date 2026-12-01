from math import lcm


class Solution:
    def nthUglyNumber(self, n: int, a: int, b: int, c: int) -> int:
        lcm_ab = lcm(a, b)
        lcm_bc = lcm(b, c)
        lcm_ac = lcm(a, c)
        lcm_abc = lcm(a, b, c)

        def calc_position(num: int) -> int:
            return (
                (num // a + num // b + num // c)
                - (num // lcm_ab + num // lcm_ac + num // lcm_bc)
                + num // lcm_abc
            )

        left, right = 1, 2 * (10**9)
        while left < right:
            mid = (left + right) // 2
            position = calc_position(mid)

            if position >= n:
                right = mid
            else:
                left = mid + 1

        return left


sol = Solution()
print(sol.nthUglyNumber(3, 2, 3, 5))
print(sol.nthUglyNumber(4, 2, 3, 4))
print(sol.nthUglyNumber(5, 2, 11, 13))
