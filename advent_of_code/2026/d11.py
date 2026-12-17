import re
from pathlib import Path
from typing import Annotated, ClassVar, Literal, Self
from operator import lt, gt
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

    def reverse_apply(self, results: set[int]) -> set[int]:
        raise NotImplementedError

    def apply_range(self, in_range: Range) -> Range:
        raise NotImplementedError


class Add(Operation):
    PATTERN = r"acc = acc \+ (?P<number>-?\d+)"
    number: int

    def apply(self, acc: int) -> int:
        return acc + self.number

    def reverse_apply(self, results: set[int]) -> set[int]:
        return {res - self.number for res in results}

    def apply_range(self, in_range: Range) -> Range:
        return in_range[0] + self.number, in_range[1] + self.number


class Subtract(Operation):
    PATTERN = r"acc = (?P<number>-?\d+) - acc"
    number: int

    def apply(self, acc: int) -> int:
        return self.number - acc

    def reverse_apply(self, results: set[int]) -> set[int]:
        return {self.number - res for res in results}

    def apply_range(self, in_range: Range) -> Range:
        return self.number - in_range[1], self.number - in_range[0]


COMPARE = {"<": lt, ">": gt}
CONDITION = r" if acc (?P<comparator>[<>]) (?P<threshold>-?\d+)"


class Conditional(Operation):
    comparator: Literal["<", ">"]
    threshold: int

    def apply(self, acc: int) -> int:
        if COMPARE[self.comparator](acc, self.threshold):
            return super().apply(acc)
        return acc

    def reverse_apply(self, results: set[int]) -> set[int]:
        out = set()

        candidates = super().reverse_apply(results)
        for res in candidates:
            if COMPARE[self.comparator](res, self.threshold):
                out.add(res)

        for res in results:
            if not COMPARE[self.comparator](res, self.threshold):
                out.add(res)

        return out

    def apply_range(self, in_range: Range) -> Range:
        if self.comparator == "<":
            meets_condition = (in_range[0], min(in_range[1], self.threshold - 1))
            fails_condition = (max(in_range[0], self.threshold), in_range[1])
        else:
            meets_condition = (max(in_range[0], self.threshold + 1), in_range[1])
            fails_condition = (in_range[0], min(in_range[1], self.threshold))

        if meets_condition[0] > meets_condition[1]:
            return fails_condition

        transformed = super().apply_range(meets_condition)
        if fails_condition[0] > fails_condition[1]:
            return transformed

        return (
            min(transformed[0], fails_condition[0]),
            max(transformed[1], fails_condition[1]),
        )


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


def _p2(ops: list[AnyOperation], cheat_lower: int, cheat_higher: int) -> int:
    reach: list[Range] = [(-cheat_lower, cheat_higher)]  # pyright: ignore
    for op in ops:
        reach.append(op.apply_range(reach[-1]))

    results = {2026}
    for idx in range(len(ops) - 1, -1, -1):
        results = ops[idx].reverse_apply(results)
        lower, higher = reach[idx]
        results = {res for res in results if lower <= res <= higher}
    return len(results)


def p2(ops: list[AnyOperation], pos_cheat_lower: int, pos_cheat_higher: int) -> int:
    return _p2(ops, pos_cheat_lower, pos_cheat_higher) + _p2(
        ops, -pos_cheat_higher, -pos_cheat_lower
    )


parent_path = Path(__file__).parent
example = Operations.read_input(parent_path / "d11-example.txt")
input = Operations.read_input(parent_path / "d11-input.txt")

# print(p1(2026, example.root))
# print(p1(2026, input.root))

# print(p2(example.root, 1000))
print(p2(input.root, 100000, 1000000))
