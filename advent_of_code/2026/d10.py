from pathlib import Path
from typing import Self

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


parent_folder = Path(__file__).parent
example = Grid.from_input(parent_folder / "d10-example.txt")
input = Grid.from_input(parent_folder / "d10-input.txt")

print(example)
