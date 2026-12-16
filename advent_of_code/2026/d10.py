from pathlib import Path
from typing import Self
from collections import deque
from functools import reduce
from heapq import heappop, heappush

from pydantic import BaseModel, model_validator

Point = tuple[int, int]
Delta = tuple[int, int]
DistanceMap = dict[Point, int]


class Grid(BaseModel):
    grid: list[list[str]]
    starts: list[Point]
    ends: list[Point]

    @model_validator(mode="after")
    def check_dimensions(self) -> Self:
        widths = {len(row) for row in self.grid}
        if len(widths) != 1:
            raise ValueError(f"rows have inconsistent lengths: {sorted(widths)}")
        return self

    def __getitem__(self, idx: int) -> list[str]:
        return self.grid[idx]

    def within_bounds(self, point: Point) -> bool:
        return 0 <= point[0] < self.M and 0 <= point[1] < self.N

    def move(self, point: Point, delta: Delta) -> Point:
        nx, ny = point[0] + delta[0], point[1] + delta[1]
        if self.grid[nx][ny] != "#":
            return (nx, ny)
        return point

    @property
    def M(self) -> int:
        return len(self.grid)

    @property
    def N(self) -> int:
        return len(self.grid[0])

    @classmethod
    def from_block(cls, block: str) -> Self:
        grid = [list(row) for row in block.splitlines()]
        starts, ends = [], []
        for ii, row in enumerate(grid):
            for jj, char in enumerate(row):
                if char == "@":
                    starts.append((ii, jj))
                elif char == "S":
                    ends.append((ii, jj))

        return cls(grid=grid, starts=starts, ends=ends)

    @staticmethod
    def from_input(path: Path) -> list["Grid"]:
        blocks = path.read_text().strip().split("\n\n")
        return [Grid.from_block(block) for block in blocks]


DELTAS = [(0, 1), (0, -1), (1, 0), (-1, 0)]


def min_steps_p1(grid: Grid, start: Point) -> int:
    queue = deque([start])
    visited = {start}
    curr_count = -1

    while len(queue) > 0:
        curr_count += 1
        for _ in range(len(queue)):
            cx, cy = queue.pop()
            if (cx, cy) in grid.ends:
                return curr_count
            for dx, dy in DELTAS:
                nx, ny = cx + dx, cy + dy
                if (
                    grid.within_bounds((nx, ny))
                    and (nx, ny) not in visited
                    and grid[nx][ny] != "#"
                ):
                    visited.add((nx, ny))
                    queue.appendleft((nx, ny))

    raise ValueError(f"Couldn't reach a target for {grid} {start}")


def p1(grids: list[Grid]) -> int:
    counts = [
        sum([min_steps_p1(grid, start) for start in grid.starts]) for grid in grids
    ]
    return reduce(lambda x, y: x * y, counts, 1)


def calc_dist_to_nearest_shelter(grid: Grid) -> DistanceMap:
    dist = dict()
    for end in grid.ends:
        curr_dist = -1
        visited = {end}
        queue = deque([end])

        while len(queue) > 0:
            curr_dist += 1
            for _ in range(len(queue)):
                cx, cy = queue.pop()
                dist[(cx, cy)] = curr_dist

                for dx, dy in DELTAS:
                    nx, ny = cx + dx, cy + dy
                    if (
                        grid.within_bounds((nx, ny))
                        and (nx, ny) not in visited
                        and grid[nx][ny] != "#"
                    ):
                        visited.add((nx, ny))
                        queue.appendleft((nx, ny))
    return dist


def heuristic(state: tuple[Point, ...], dist: DistanceMap) -> int:
    return max(dist[point] for point in state)


def min_steps_p2(grid: Grid) -> int:
    dist_to_nearest_shelter = calc_dist_to_nearest_shelter(grid)
    start_state = tuple(grid.starts)
    min_steps_to_state = {start_state: 0}

    # (lower bound on instructions still needed, -steps taken so far, state)
    heap = [(heuristic(start_state, dist_to_nearest_shelter), 0, start_state)]

    while len(heap) > 0:
        _heap_entry = heappop(heap)
        steps_so_far, state = -_heap_entry[1], _heap_entry[2]

        # remove stale entry
        if steps_so_far > min_steps_to_state[state]:
            continue

        # end state reached
        if heuristic(state, dist_to_nearest_shelter) == 0:
            return steps_so_far

        for delta in DELTAS:
            next_state = tuple(grid.move(point, delta) for point in state)
            next_steps = steps_so_far + 1
            if (
                next_state not in min_steps_to_state
                or next_steps < min_steps_to_state[next_state]
            ):
                min_steps_to_state[next_state] = next_steps
                estimate = next_steps + heuristic(next_state, dist_to_nearest_shelter)
                heappush(heap, (estimate, -next_steps, next_state))

    raise ValueError(f"Couldn't bring all robots to shelters for {grid}")


def p2(grids: list[Grid]) -> int:
    return reduce(lambda x, y: x * y, [min_steps_p2(grid) for grid in grids], 1)


parent_folder = Path(__file__).parent
example = Grid.from_input(parent_folder / "d10-example.txt")
input = Grid.from_input(parent_folder / "d10-input.txt")

print(p1(example))
print(p1(input))

print(p2(example))
print(p2(input))
