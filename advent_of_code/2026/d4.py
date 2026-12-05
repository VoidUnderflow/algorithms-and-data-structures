from pathlib import Path
from typing import Annotated, Self

from pydantic import BeforeValidator, RootModel, StringConstraints


Barcode = Annotated[
    str, StringConstraints(pattern=r"^[roygbv?]+$", min_length=1, strip_whitespace=True)
]
Barcodes = Annotated[list[Barcode], BeforeValidator(str.split)]


class Input(RootModel[Barcodes]):
    @classmethod
    def from_input(cls, path: Path) -> Self:
        return cls.model_validate(path.read_text())


def check_cost(barcode: Barcode, cost: int) -> bool:
    pattern = [""] * cost
    N = len(barcode)
    for idx in range(0, N, cost):
        chunk = barcode[idx : min(N, idx + cost)]
        for pattern_idx, letter in enumerate(chunk):
            if letter == "?" or pattern[pattern_idx] == letter:
                continue

            if pattern[pattern_idx] == "":
                pattern[pattern_idx] = letter
            else:
                return False
    return True


def calculate_min_cost(barcode: Barcode) -> int:
    N = len(barcode)
    min_theoretical_cost = max(1, len(set([x for x in barcode if x != "?"])))
    for cost in range(min_theoretical_cost, N):
        if check_cost(barcode, cost):
            return cost
    return N


def p1(barcodes: Barcodes) -> int:
    return sum(calculate_min_cost(barcode) for barcode in barcodes)


def p2(barcodes: Barcodes) -> int:
    huge_barcode = "".join(barcodes)
    return calculate_min_cost(huge_barcode)


folder_path = Path(__file__).parent
input = Input.from_input(folder_path / "d4-input.txt").root

example_input_2 = Input.from_input(folder_path / "d4-input-2.txt").root

print(f"Part 1: {p1(input)}")
print(f"Part 2 example: {p2(example_input_2)}")
print(f"Part 2: {p2(input)}")
