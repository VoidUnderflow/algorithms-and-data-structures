class Solution:
    def isPrefixString(self, s: str, words: list[str]) -> bool:
        curr_word = ""
        for word in words:
            curr_word += word
            if s == curr_word:
                return True
        return False


sol = Solution()
print(sol.isPrefixString("iloveleetcode", ["i", "love", "leetcode"]))
print(sol.isPrefixString("iloveleetcode", ["apples", "i", "love", "leetcode"]))
