import re
from pathlib import Path
from typing import Annotated, ClassVar, Literal, Self
from operator import lt, gt
from pydantic import BaseModel, Field, RootModel, model_validator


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


class Add(Operation):
    PATTERN = r"acc = acc \+ (?P<number>-?\d+)"
    number: int

    def apply(self, acc: int) -> int:
        return acc + self.number


class Subtract(Operation):
    PATTERN = r"acc = (?P<number>-?\d+) - acc"
    number: int

    def apply(self, acc: int) -> int:
        return self.number - acc


COMPARE = {"<": lt, ">": gt}
CONDITION = r" if acc (?P<comparator>[<>]) (?P<threshold>-?\d+)"


class AddIf(Add):
    PATTERN = Add.PATTERN + CONDITION
    comparator: Literal["<", ">"]
    threshold: int

    def apply(self, acc: int) -> int:
        if COMPARE[self.comparator](acc, self.threshold):
            return super().apply(acc)
        return acc


class SubtractIf(Subtract):
    PATTERN = Subtract.PATTERN + CONDITION
    comparator: Literal["<", ">"]
    threshold: int

    def apply(self, acc: int) -> int:
        if COMPARE[self.comparator](acc, self.threshold):
            return super().apply(acc)
        return acc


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


parent_path = Path(__file__).parent
example = Operations.read_input(parent_path / "d11-example.txt")
input = Operations.read_input(parent_path / "d11-input.txt")

print(p1(2026, example.root))
print(p1(2026, input.root))
