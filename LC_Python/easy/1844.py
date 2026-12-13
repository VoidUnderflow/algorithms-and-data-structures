class Solution:
    def replaceDigits(self, s: str) -> str:
        ans = []
        for idx in range(0, len(s), 2):
            ans.append(s[idx])
            if idx + 1 < len(s):
                ans.append(chr(int(s[idx + 1]) + ord(s[idx])))
        return "".join(ans)


sol = Solution()
print(sol.replaceDigits("a1c1e1"))
print(sol.replaceDigits("a1b2c3d4e"))
