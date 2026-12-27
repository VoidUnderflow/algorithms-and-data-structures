class Solution:
    def trafficSignal(self, timer: int) -> str:
        match timer:
            case 0:
                return "Green"
            case 30:
                return "Orange"
            case _ if 30 < timer <= 90:
                return "Red"
            case _:
                return "Invalid"

sol = Solution()
print(sol.trafficSignal(60))
print(sol.trafficSignal(5))
