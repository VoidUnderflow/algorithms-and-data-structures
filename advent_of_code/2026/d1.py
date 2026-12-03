from collections import Counter
from functools import reduce
from pathlib import Path
from typing import Annotated

from pydantic import BeforeValidator, RootModel


InputNumbers = Annotated[list[int], BeforeValidator(str.split)]


class Input(RootModel[InputNumbers]):
    @classmethod
    def from_file(cls, path: str | Path) -> list[int]:
        return cls.model_validate(Path(path).read_text()).root


def p1(input: list[int]) -> int:
    top_3 = Counter(input).most_common(3)
    return reduce(lambda acc, x: acc * x[0], top_3, 1)


def p2(input: list[int]) -> int:
    all_sorted = Counter(input).most_common()
    return reduce(lambda acc, x: acc * x[0], all_sorted[-3:], 1)


input_path = Path(__file__).parent / "d1-input.txt"
p1_input = Input.from_file(input_path)
print(p1(p1_input))
print(p2(p1_input))
