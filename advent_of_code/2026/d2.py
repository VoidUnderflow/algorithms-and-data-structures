from pathlib import Path
from typing import Annotated
from collections import Counter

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


PATTERN = "roygbv"
DISTANCE_MAP: dict[str, dict[str, int]] = build_distance_map(PATTERN)


def p1(input: str) -> int:
    curr_letter = "r"
    curr_idx = 0

    for letter in input:
        curr_idx += DISTANCE_MAP[curr_letter][letter]
        curr_letter = letter

    return curr_idx


def get_maximally_distant_letter(
    letter: str, spent_letters: set[str]
) -> tuple[str, int]:
    max_letter, max_dist = "", 0
    for cand_letter, cand_dist in DISTANCE_MAP[letter].items():
        if cand_letter not in spent_letters and cand_dist > max_dist:
            max_letter, max_dist = cand_letter, cand_dist
    return max_letter, max_dist


def p2(input: str) -> int:
    curr_letter = "r"

    counts = Counter(input)
    total_distance = counts["r"] * 6
    counts["r"] = 0

    spent_letters = set([letter for letter in PATTERN if counts[letter] == 0])

    while len(spent_letters) < len(PATTERN):
        next_letter, next_distance = get_maximally_distant_letter(
            curr_letter, spent_letters
        )

        print(f"{curr_letter} {next_letter}")

        if curr_letter == next_letter:
            spent_letters.add(curr_letter)
            total_distance += next_distance * (counts[curr_letter] - 1)
        else:
            total_distance += next_distance
            curr_letter = next_letter

    return total_distance


input = Input.from_file(Path(__file__).parent / "d2-input.txt")
print(p1(input))
print(p2(input))
