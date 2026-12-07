class Solution:
    def minimumBuckets(self, hamsters: str) -> int:
        N = len(hamsters)
        ans = 0

        idx = 0
        while idx < N:
            if hamsters[idx] == "H":
                if idx + 1 < N and hamsters[idx + 1] == ".":
                    ans += 1
                    idx += 3
                elif idx - 1 >= 0 and hamsters[idx - 1] == ".":
                    ans += 1
                    idx += 1
                else:
                    return -1
            else:
                idx += 1

        return ans


sol = Solution()
print(sol.minimumBuckets("H..H"))
print(sol.minimumBuckets(".H.H."))
print(sol.minimumBuckets(".HHH."))
print(sol.minimumBuckets(".....HH"))
