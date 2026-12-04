from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, StringConstraints


InputLetters = Annotated[str, StringConstraints(pattern=r"^[roygbv]+$")]


class Input(BaseModel):
    input: InputLetters

    @classmethod
    def from_file(cls, path: Path) -> str:
        return cls.model_validate({"input": path.read_text().strip()}).input


def build_distance_map(pattern: str) -> dict[str, dict[str, int]]:
    letters = set(pattern)
    pattern += pattern
    distance_map = {}

    for first_letter in letters:
        curr_map = {}
        first_idx = pattern.find(first_letter)
        for second_letter in letters:
            second_idx = pattern.find(second_letter, first_idx + 1)
            curr_map[second_letter] = second_idx - first_idx

        distance_map[first_letter] = curr_map

    return distance_map


def p1(input: str, pattern: str = "roygbv") -> int:
    distance_map = build_distance_map(pattern)

    curr_letter = "r"
    curr_idx = 0

    for letter in input:
        curr_idx += distance_map[curr_letter][letter]
        curr_letter = letter

    return curr_idx


input = Input.from_file(Path(__file__).parent / "d2-input.txt")
print(p1(input))
