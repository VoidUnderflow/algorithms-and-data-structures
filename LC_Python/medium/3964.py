class Solution:
    def minLights(self, lights: list[int]) -> int:
        N = len(lights)

        deltas = [0] * (N + 1)
        for idx, val in enumerate(lights):
            if val == 0:
                continue

            deltas[max(idx - val, 0)] += 1
            deltas[min(idx + val + 1, N)] += -1

        ans, chunk_len, curr_delta = 0, 0, 0

        def flush_chunk():
            nonlocal ans, chunk_len
            if chunk_len > 0:
                ans += 1
                chunk_len = 0

        deltas.pop()
        for delta in deltas:
            curr_delta += delta
            if curr_delta > 0:
                flush_chunk()
                continue

            if chunk_len == 3:
                flush_chunk()

            chunk_len += 1

        flush_chunk()
        return ans


sol = Solution()
print(sol.minLights([0, 0, 0, 0]))
print(sol.minLights([0, 0, 0, 2, 0]))
