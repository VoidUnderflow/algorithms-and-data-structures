class Solution:
    def toggleLightBulbs(self, bulbs: list[int]) -> list[int]:
        on = set()
        for bulb in bulbs:
            if bulb in on:
                on.remove(bulb)
            else:
                on.add(bulb)
        return sorted(list(on))


sol = Solution()
print(sol.toggleLightBulbs([10, 30, 20, 10]))
print(sol.toggleLightBulbs([100, 100]))
