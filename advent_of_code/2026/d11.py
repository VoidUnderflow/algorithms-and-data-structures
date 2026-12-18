import re
from pathlib import Path
from typing import Annotated, ClassVar, Literal, Self
from operator import gt, lt
from pydantic import BaseModel, Field, RootModel, model_validator

Range = tuple[int, int]


class Operation(BaseModel):
    PATTERN: ClassVar[str]

    @model_validator(mode="before")
    @classmethod
    def _parse_line(cls, line):
        if isinstance(line, str):
            match = re.fullmatch(cls.PATTERN, line)
            if not match:
                raise ValueError(f"not a {cls.__name__}")
            return match.groupdict()
        return line

    def apply(self, acc: int) -> int:
        raise NotImplementedError

    def reverse_apply_range(self, out_ranges: list[Range]) -> list[Range]:
        raise NotImplementedError


class Add(Operation):
    PATTERN = r"acc = acc \+ (?P<number>-?\d+)"
    number: int

    def apply(self, acc: int) -> int:
        return acc + self.number

    def reverse_apply_range(self, out_ranges: list[Range]) -> list[Range]:
        return [
            (out_range[0] - self.number, out_range[1] - self.number) for out_range in out_ranges
        ]


class Subtract(Operation):
    PATTERN = r"acc = (?P<number>-?\d+) - acc"
    number: int

    def apply(self, acc: int) -> int:
        return self.number - acc

    def reverse_apply_range(self, out_ranges: list[Range]) -> list[Range]:
        return [
            (self.number - out_range[1], self.number - out_range[0]) for out_range in out_ranges
        ]


COMPARE = {"<": lt, ">": gt}
CONDITION = r" if acc (?P<comparator>[<>]) (?P<threshold>-?\d+)"


class Conditional(Operation):
    comparator: Literal["<", ">"]
    threshold: int

    @staticmethod
    def merge_ranges(ranges: list[Range]) -> list[Range]:
        merged: list[Range] = []
        for current in sorted(ranges):
            if current[0] > current[1]:
                continue
            if merged and current[0] <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], current[1]))
            else:
                merged.append(current)
        return merged

    def apply(self, acc: int) -> int:
        if COMPARE[self.comparator](acc, self.threshold):
            return super().apply(acc)
        return acc

    def reverse_apply_range(self, out_ranges: list[Range]) -> list[Range]:
        in_ranges: list[Range] = []
        for out_range in out_ranges:
            reversed_range = super().reverse_apply_range([out_range])[0]
            if self.comparator == "<":
                in_ranges.append((reversed_range[0], min(reversed_range[1], self.threshold - 1)))
                in_ranges.append((max(out_range[0], self.threshold), out_range[1]))
            else:
                in_ranges.append((max(reversed_range[0], self.threshold + 1), reversed_range[1]))
                in_ranges.append((out_range[0], min(out_range[1], self.threshold)))
        return self.merge_ranges(in_ranges)


class AddIf(Conditional, Add):
    PATTERN = Add.PATTERN + CONDITION


class SubtractIf(Conditional, Subtract):
    PATTERN = Subtract.PATTERN + CONDITION


AnyOperation = Annotated[
    Add | Subtract | AddIf | SubtractIf, Field(union_mode="left_to_right")
]


class Operations(RootModel[list[AnyOperation]]):
    @classmethod
    def read_input(cls, path: Path) -> Self:
        return cls.model_validate(path.read_text().splitlines())


def p1(acc: int, ops: list[AnyOperation]):
    for op in ops:
        acc = op.apply(acc)
    return acc


def p2(ops: list[AnyOperation]) -> int:
    ranges: list[Range] = [(2026, 2026)]
    for op in reversed(ops):
        ranges = op.reverse_apply_range(ranges)
    return sum(current[1] - current[0] + 1 for current in ranges)


parent_path = Path(__file__).parent
example = Operations.read_input(parent_path / "d11-example.txt")
input = Operations.read_input(parent_path / "d11-input.txt")

print(p1(2026, example.root))
print(p1(2026, input.root))

print(p2(example.root))
print(p2(input.root))
