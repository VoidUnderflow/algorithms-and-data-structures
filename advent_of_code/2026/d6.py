from pathlib import Path
import re
from typing import Self
from collections import defaultdict
from math import sqrt
from itertools import permutations

from pydantic import RootModel, model_validator

type Graph = dict[int, set[int]]
INPUT_ROW_REGEXP = re.compile(r"(?P<node>\d+)-(?P<neighbours>\d+(?:,\d+)*)")


class Input(RootModel[Graph]):
    @model_validator(mode="before")
    @classmethod
    def parse_input(cls, text):
        if not isinstance(text, str):
            return text

        neighbours = {}
        for row in text.splitlines():
            match = INPUT_ROW_REGEXP.fullmatch(row)
            if not match:
                raise ValueError(f"invalid row: {row}")
            neighbours[match["node"]] = match["neighbours"].split(",")
        return neighbours

    @model_validator(mode="after")
    def complete_graph(self) -> Self:
        neighbours = defaultdict(set)
        for node in self.root:
            for neighbour in self.root[node]:
                neighbours[node].add(neighbour)
                neighbours[neighbour].add(node)
        self.root = neighbours
        return self

    @model_validator(mode="after")
    def check_size(self) -> Self:
        if len(self.root) < 9:
            raise ValueError(
                f"expected at least 9 nodes, but instead got {len(self.root)}"
            )
        return self

    @classmethod
    def from_input(cls, path: Path) -> Self:
        return cls.model_validate(path.read_text())


def find_corners(neighbours: Graph) -> list[int]:
    corners = []
    for node in neighbours:
        if len(neighbours[node]) == 2:
            corners.append(node)
    return corners


def dijkstra(start_node: int, neighbours: Graph) -> list[list[int]]:
    visited = {start_node}
    parse_order = []
    curr_slice = [start_node]

    while curr_slice:
        parse_order.append(curr_slice)
        next_slice = []

        for curr_node in curr_slice:
            for next_node in neighbours[curr_node]:
                if next_node not in visited:
                    next_slice.append(next_node)
                    visited.add(next_node)

        curr_slice = next_slice

    return parse_order


def p1(neighbours: Graph) -> set[int]:
    corners = find_corners(neighbours)
    assert len(corners) == 4, "The grid doesn't have four corners (oof)."

    N = round(sqrt(len(neighbours)))
    parse_orders = [dijkstra(corner, neighbours) for corner in corners[0:3]]
    return set.intersection(*[set(parse_order[N - 1]) for parse_order in parse_orders])


def infer_top_row(tl_node: int, tr_node: int, neighbours: Graph) -> list[int] | None:
    for second_node in neighbours[tl_node]:
        top_row = [tl_node, second_node]
        while len(neighbours[top_row[-1]]) == 3:
            last_node = top_row[-1]
            next_node = [
                node
                for node in neighbours[last_node]
                if node != top_row[-2] and len(neighbours[node]) <= 3
            ][0]
            top_row.append(next_node)

        if top_row[-1] == tr_node:
            return top_row
    return None


def build_grid(tl_node: int, tr_node: int, neighbours: Graph) -> list[list[int]] | None:
    top_row = infer_top_row(tl_node, tr_node, neighbours)
    if top_row is None:
        return None

    grid = [top_row]
    visited = set(top_row)

    while len(grid) < len(top_row):
        next_row = []
        for node in grid[-1]:
            for next_node in neighbours[node]:
                if next_node not in visited:
                    next_row.append(next_node)
        grid.append(next_row)
        visited.update(next_row)

    return grid


def find_deltas(
    grid_positions: dict[int, tuple[int, int]],
    fixed_positions: dict[int, tuple[int, int]],
) -> tuple[int, int] | None:
    delta_x, delta_y = None, None
    for fixed_node in fixed_positions:
        fixed_x, fixed_y = fixed_positions[fixed_node]
        curr_x, curr_y = grid_positions[fixed_node]

        if delta_x is None:
            delta_x = fixed_x - curr_x
            delta_y = fixed_y - curr_y
        elif delta_x != fixed_x - curr_x or delta_y != fixed_y - curr_y:
            return None

    return (delta_x, delta_y) if (delta_x is not None and delta_y is not None) else None


def p2(
    neighbours: Graph, fixed_positions: dict[int, tuple[int, int]], query_node: int
) -> tuple[int, int]:
    for tl_node, tr_node in permutations(find_corners(neighbours), 2):
        grid = build_grid(tl_node, tr_node, neighbours)
        if grid is None:
            continue

        grid_positions = {}
        for n_row, row in enumerate(grid):
            for n_col, col in enumerate(row):
                grid_positions[col] = (n_row, n_col)

        delta = find_deltas(grid_positions, fixed_positions)
        if delta is None:
            continue

        x, y = grid_positions[query_node]
        return (x + delta[0], y + delta[1])

    raise ValueError("no grid matches, so you probably messed something up")


folder_path = Path(__file__).parent

example = Input.from_input(folder_path / "d6-example.txt").root
input = Input.from_input(folder_path / "d6-input.txt").root

print(p1(example))
print(p1(input))

EXAMPLE_FIXED_POSITIONS = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
INPUT_FIXED_POSITIONS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}

print(p2(example, EXAMPLE_FIXED_POSITIONS, 7))
print(p2(input, INPUT_FIXED_POSITIONS, 2026))
