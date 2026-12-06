from pathlib import Path
import re
from typing import Self
from collections import defaultdict
from math import sqrt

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


folder_path = Path(__file__).parent

example = Input.from_input(folder_path / "d6-example.txt").root
input = Input.from_input(folder_path / "d6-input.txt").root

print(p1(example))
print(p1(input))
