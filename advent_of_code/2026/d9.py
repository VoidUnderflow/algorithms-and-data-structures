from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Annotated, ClassVar, Final, Literal, Self
from functools import cached_property

from pydantic import (
    BeforeValidator,
    Field,
    RootModel,
    model_validator,
)


Cell = Literal[".", "|", "-", "F", "L", "J", "7", "#"]
GridRow = Annotated[list[Cell], Field(min_length=1), BeforeValidator(list)]
GridRows = Annotated[list[GridRow], Field(min_length=1), BeforeValidator(str.split)]


Direction = tuple[int, int]

UP, DOWN, LEFT, RIGHT = (-1, 0), (1, 0), (0, -1), (0, 1)
DIRECTIONS: list[Direction] = [UP, DOWN, LEFT, RIGHT]
CONNECTIONS: dict[Cell, set[Direction]] = {
    "|": {UP, DOWN},
    "-": {LEFT, RIGHT},
    "F": {DOWN, RIGHT},
    "7": {DOWN, LEFT},
    "L": {UP, RIGHT},
    "J": {UP, LEFT},
}


class Grid(RootModel[GridRows]):
    # Enforce BASE_COST not being changeable.
    BASE_COST: ClassVar[Final[Mapping[Cell, int]]] = MappingProxyType(
        {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    )

    @model_validator(mode="after")
    def check_dimensions(self) -> Self:
        widths = {len(row) for row in self.root}
        if len(widths) != 1:
            raise ValueError(f"rows have inconsistent lengths: {sorted(widths)}")
        return self

    def __getitem__(self, idx: int) -> list[Cell]:
        return self.root[idx]

    def cell_cost(self, ii: int, jj: int) -> int:
        char = self.root[ii][jj]
        if char not in self.BASE_COST:
            return 0
        return self.BASE_COST[char] * (1 + ii + jj * 1000)

    def within_bounds(self, ii: int, jj: int) -> bool:
        return 0 <= ii < self.M and 0 <= jj < self.N

    def __str__(self) -> str:
        return "\n".join([str(x) for x in self.root])

    def follow_wire(
        self, ii: int, jj: int, direction: Direction
    ) -> tuple[tuple[int, int], int]:
        """
        Walk the wire that starts from (ii, jj) and follows direction.
        Return the point where we end up and the length of the loop.
        """
        dx, dy = direction
        nx, ny = ii + dx, jj + dy
        loop_length = 0

        while self.within_bounds(nx, ny) and self.root[nx][ny] in CONNECTIONS:
            loop_length += 1
            ((dx, dy),) = CONNECTIONS[self.root[nx][ny]] - {(-dx, -dy)}
            nx, ny = nx + dx, ny + dy

        return (nx, ny), loop_length

    @property
    def cost(self) -> int:
        curr_cost = 0
        for ii in range(self.M):
            for jj in range(self.N):
                curr_cost += self.cell_cost(ii, jj)
        return curr_cost

    @property
    def M(self) -> int:
        return len(self.root)

    @property
    def N(self) -> int:
        return len(self.root[0])

    @cached_property
    def total_loop_length(self) -> int:
        total_sum = 0
        for row in self.root:
            total_sum += sum([1 if cell != "#" else 0 for cell in row])
        return total_sum

    @classmethod
    def from_file(cls, path: Path) -> Self:
        return cls.model_validate(path.read_text())


def d9(grid: Grid, p2: bool = False) -> int:
    changed = True
    while changed:
        changed = False

        for ii in range(grid.M):
            for jj in range(grid.N):
                if grid[ii][jj] != ".":
                    continue

                # Classify each side as must connect, can't connect or unknown.
                must_connect: set[Direction] = set()
                cannot_connect: set[Direction] = set()
                unknown: set[Direction] = set()
                for dx, dy in DIRECTIONS:
                    nx, ny = ii + dx, jj + dy
                    if not grid.within_bounds(nx, ny):
                        cannot_connect.add((dx, dy))
                    elif grid[nx][ny] == ".":
                        unknown.add((dx, dy))
                    elif grid[nx][ny] == "#":
                        cannot_connect.add((dx, dy))
                    elif (-dx, -dy) in CONNECTIONS[grid[nx][ny]]:
                        must_connect.add((dx, dy))
                    else:
                        cannot_connect.add((dx, dy))

                if p2:
                    for direction in must_connect:
                        (end_x, end_y), loop_length = grid.follow_wire(
                            ii, jj, direction
                        )
                        (dx, dy) = (end_x - ii, end_y - jj)
                        if (
                            dx,
                            dy,
                        ) in unknown and loop_length + 2 < grid.total_loop_length:
                            unknown.remove((dx, dy))
                            cannot_connect.add((dx, dy))

                # Three unknown sides always leave at least three shapes.
                if len(unknown) >= 3:
                    continue

                candidates: list[Cell] = [
                    shape
                    for shape, connects in CONNECTIONS.items()
                    if must_connect <= connects and not (cannot_connect & connects)
                ]

                if len(candidates) == 1:
                    grid[ii][jj] = candidates[0]
                    changed = True

    return grid.cost


parent_folder = Path(__file__).parent
example = Grid.from_file(parent_folder / "d9-example.txt")
input = Grid.from_file(parent_folder / "d9-input.txt")
print(d9(example))
print(d9(input))
print(d9(example, True))
print(d9(input, True))
