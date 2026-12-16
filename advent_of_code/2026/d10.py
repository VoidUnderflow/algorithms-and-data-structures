from pathlib import Path
from typing import Self
from collections import deque
from functools import reduce

from pydantic import BaseModel, model_validator


class Grid(BaseModel):
    grid: list[list[str]]
    starts: list[tuple[int, int]]
    ends: list[tuple[int, int]]

    @model_validator(mode="after")
    def check_dimensions(self) -> Self:
        widths = {len(row) for row in self.grid}
        if len(widths) != 1:
            raise ValueError(f"rows have inconsistent lengths: {sorted(widths)}")
        return self

    def __getitem__(self, idx: int) -> list[str]:
        return self.grid[idx]

    @property
    def M(self) -> int:
        return len(self.grid)

    @property
    def N(self) -> int:
        return len(self.grid[0])

    def within_bounds(self, point: tuple[int, int]) -> bool:
        return 0 <= point[0] < self.M and 0 <= point[1] < self.N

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


def min_steps_p1(grid: Grid, start: tuple[int, int]) -> int:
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


parent_folder = Path(__file__).parent
example = Grid.from_input(parent_folder / "d10-example.txt")
input = Grid.from_input(parent_folder / "d10-input.txt")

print(p1(example))
print(p1(input))
