from pathlib import Path
import re
from typing import Self
from bisect import bisect_right
from pydantic import BaseModel, model_validator


class Input(BaseModel):
    seed: str
    pw_start: int
    pw_length: int

    @model_validator(mode="before")
    @classmethod
    def _parse(cls, input):
        if isinstance(input, str):
            match = re.fullmatch(
                r"Seed: (?P<seed>\w+)\n"
                r"Password start: (?P<pw_start>\d+)\n"
                r"Password length: (?P<pw_length>\d+)\n",
                input,
            )

            if not match:
                raise ValueError("incorrect input.")

            return match.groupdict()
        return input

    @classmethod
    def from_file(cls, path: Path) -> Self:
        return cls.model_validate(path.read_text())


def calculate_gauss_sums(limit: int) -> list[int]:
    sums = [0]
    p = 0

    while sums[-1] <= limit:
        p += 1
        sums.append(p * (p + 1) // 2)

    return sums


def get_char(seed: str, idx: int, gauss_sums: list[int]):
    if idx < len(seed):
        return seed[idx]

    m = idx - len(seed)

    # p is the max int such that p * (p+1) // 2 is still <= m
    p = bisect_right(gauss_sums, m) - 1

    # offset within the block, from the left
    offset = m - gauss_sums[p]

    # Current block has been copied from [p..2*p]
    # => current char corresponds to 2*p-offset due to the inversion.
    return get_char(seed, 2 * p - offset, gauss_sums)


def p1(input: Input) -> str:
    start_idx = input.pw_start - 1  # 1-based, apparently
    end_idx = start_idx + input.pw_length
    gauss_sums = calculate_gauss_sums(end_idx)

    ans = []
    for idx in range(start_idx, end_idx):
        ans.append(get_char(input.seed, idx, gauss_sums))

    return "".join(ans)


parent_folder = Path(__file__).parent
example = Input.from_file(parent_folder / "d8-example.txt")
input = Input.from_file(parent_folder / "d8-input.txt")

print(p1(example))
print(p1(input))

start_offset = 100000000000000

example.pw_start += start_offset
print(p1(example))

input.pw_start += start_offset
print(p1(input))
