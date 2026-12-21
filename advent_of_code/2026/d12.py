from math import inf
from pathlib import Path
from typing import Self
from collections import deque
from heapq import heappop, heappush
from itertools import combinations

from pydantic import BaseModel, Field, model_validator

DELTAS = [(0, 1), (0, -1), (1, 0), (-1, 0)]
SIDES = "NSEW"
SIDE_DELTAS = {"N": (-1, 0), "S": (1, 0), "E": (0, 1), "W": (0, -1)}
OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}

Adjacency = dict[str, dict[str, float]]
Point = tuple[int, int]


def empty_adj() -> Adjacency:
    return {entry: {exit: inf for exit in SIDES} for entry in SIDES}


class Room(BaseModel):
    recursive: list[str]
    mundane: list[str]
    current_adj: Adjacency = Field(default_factory=empty_adj)

    @property
    def N(self) -> int:
        return len(self.recursive)

    def within_bounds(self, p: Point) -> bool:
        return 0 <= p[0] < self.N and 0 <= p[1] < self.N

    @property
    def nsew_coords(self) -> dict[str, Point]:
        N = self.N
        return {
            "N": (0, N // 2),
            "S": (N - 1, N // 2),
            "E": (N // 2, N - 1),
            "W": (N // 2, 0),
        }

    def min_dist_mundane(self, entry_d: str, exit_d: str) -> float:
        p1, p2 = self.nsew_coords[entry_d], self.nsew_coords[exit_d]
        queue = deque([p1])
        visited = {p1}

        curr_dist = 0
        while len(queue) > 0:
            for _ in range(len(queue)):
                x, y = queue.pop()

                if (x, y) == p2:
                    return curr_dist

                for dx, dy in DELTAS:
                    nx, ny = x + dx, y + dy
                    if (
                        self.within_bounds((nx, ny))
                        and self.mundane[nx][ny] != "#"
                        and (nx, ny) not in visited
                    ):
                        visited.add((nx, ny))
                        queue.appendleft((nx, ny))
            curr_dist += 1

        return inf

    def movement_cost_recursive(self, entry_d: str, exit_d: str) -> float:
        return self.current_adj[entry_d][exit_d] + 1

    def min_dist_recursive(
        self, in_entry_d: str, out_exit_d: str, workshop: "Workshop"
    ) -> float:
        p1, p2 = self.nsew_coords[in_entry_d], self.nsew_coords[out_exit_d]
        min_dist = inf
        heap: list[tuple[float, Point, str]] = [(0, p1, in_entry_d)]
        min_dists: dict[tuple[Point, str], float] = {(p1, in_entry_d): 0}

        while len(heap) > 0:
            curr_dist, (cx, cy), curr_entry_d = heappop(heap)

            if curr_dist > min_dists[((cx, cy), curr_entry_d)]:
                continue

            curr_room = workshop[self.recursive[cx][cy]]
            if (cx, cy) == p2:
                exit_cost = curr_room.current_adj[curr_entry_d][out_exit_d]
                min_dist = min(min_dist, curr_dist + exit_cost)

            for curr_exit_d, (dx, dy) in SIDE_DELTAS.items():
                nx, ny = cx + dx, cy + dy
                if not self.within_bounds((nx, ny)):
                    continue

                cost = curr_room.movement_cost_recursive(curr_entry_d, curr_exit_d)
                next_dist = curr_dist + cost

                next_state = ((nx, ny), OPPOSITE[curr_exit_d])
                if next_dist < min_dists.get(next_state, inf):
                    min_dists[next_state] = next_dist
                    heappush(heap, (next_dist, *next_state))

        return min_dist


class Workshop(BaseModel):
    rooms: dict[str, Room]

    @model_validator(mode="after")
    def check_dimensions(self) -> Self:
        for room_id, room in self.rooms.items():
            for grid in (room.recursive, room.mundane):
                if len(grid) != self.N or any(len(row) != self.N for row in grid):
                    raise ValueError(
                        f"room {room_id} has a grid that isn't {self.N}x{self.N}"
                    )
        return self

    def __getitem__(self, room_id: str) -> Room:
        return self.rooms[room_id]

    @property
    def N(self) -> int:
        return len(next(iter(self.rooms.values())).recursive)

    @property
    def room_ids(self) -> set[str]:
        return set(self.rooms)

    @classmethod
    def from_input(cls, path: Path) -> Self:
        rooms = {}
        for block in path.read_text().strip().split("\n\n\n"):
            header, recursive, mundane = block.split("\n\n")
            room_id = header.split('"')[1]
            rooms[room_id] = Room(recursive=recursive.split(), mundane=mundane.split())
        return cls(rooms=rooms)


def p1(workshop: Workshop, n_expansions: int) -> float:
    # Populate initial adj matrices.
    for room_id in workshop.room_ids:
        room_adj = empty_adj()
        for d1, d2 in combinations(SIDES, 2):
            dist = workshop[room_id].min_dist_mundane(d1, d2)
            room_adj[d1][d2] = room_adj[d2][d1] = dist
        workshop[room_id].current_adj = room_adj

    for _ in range(n_expansions):
        next_adjs = {room_id: empty_adj() for room_id in workshop.room_ids}
        for room_id, next_adj in next_adjs.items():
            for d1, d2 in combinations(SIDES, 2):
                dist = workshop[room_id].min_dist_recursive(d1, d2, workshop)
                next_adj[d1][d2] = next_adj[d2][d1] = dist

        for room_id, next_adj in next_adjs.items():
            workshop[room_id].current_adj = next_adj

    return workshop["T"].min_dist_recursive("W", "E", workshop)


parent_folder = Path(__file__).parent
example = Workshop.from_input(parent_folder / "d12-example.txt")
input = Workshop.from_input(parent_folder / "d12-input.txt")

print(p1(example, 8))
print(p1(input, 8))
