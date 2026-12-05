from pathlib import Path
from typing import Annotated, Self
from pydantic import BeforeValidator, Field, RootModel


GridRow = Annotated[str, Field(pattern=r"^[.#]+$")]


def is_square(rows: list[str]) -> list[str]:
    if any([len(row) != len(rows) for row in rows]):
        raise ValueError("Input grid is not square.")
    return rows


Grid = Annotated[list[GridRow], BeforeValidator(is_square), BeforeValidator(str.split)]


class Input(RootModel[Grid]):
    @classmethod
    def from_file(cls, path: Path) -> Self:
        return cls.model_validate(path.read_text())


def p1(grid: Grid):
    N = len(grid)
    num_squares = 0

    for dx in range(1, N):
        for ii in range(N - dx):
            for jj in range(N - dx):
                if (
                    grid[ii][jj]
                    == grid[ii][jj + dx]
                    == grid[ii + dx][jj]
                    == grid[ii + dx][jj + dx]
                    == "#"
                ):
                    num_squares += 1

    return num_squares


def generate_all_checks(delta: int) -> list[list[tuple[int, int]]]:
    checks = []
    for dx in range(delta):
        dy = delta - dx
        checks.append([(0, 0), (dx, dy), (dx + dy, dy - dx), (dy, -dx)])
    return checks


def p2(grid: Grid):
    N = len(grid)
    num_squares = 0

    def within_bounds(x: int, y: int) -> bool:
        return 0 <= x < N and 0 <= y < N

    for delta in range(1, N):
        curr_checks = generate_all_checks(delta)
        for ii in range(N):
            for jj in range(N):
                if grid[ii][jj] != "#":
                    continue

                for check in curr_checks:
                    if all(
                        within_bounds(ii + dx, jj + dy)
                        and grid[ii + dx][jj + dy] == "#"
                        for (dx, dy) in check
                    ):
                        num_squares += 1

    return num_squares


folder_path = Path(__file__).parent
input = Input.from_file(folder_path / "d3-input.txt").root
print(p1(input))
print(p2(input))
