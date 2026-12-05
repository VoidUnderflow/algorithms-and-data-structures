from pathlib import Path
import re
from typing import Annotated, ClassVar, Self

from pydantic import (
    BaseModel,
    BeforeValidator,
    Field,
    RootModel,
    model_validator,
)


class Button(BaseModel):
    PATTERN: ClassVar[str]

    @model_validator(mode="before")
    @classmethod
    def _parse(cls, input):
        if isinstance(input, str):
            match = re.fullmatch(cls.PATTERN, input)
            if not match:
                raise ValueError(f"not a {cls.__name__}")
            return match.groupdict()
        return input

    def push(self, curr_value: int) -> int:
        raise NotImplementedError


class Append(Button):
    PATTERN = r"(?P<number>\d+)"
    number: int

    def push(self, curr_value: int) -> int:
        if curr_value == 0:
            return self.number
        return int(str(curr_value) + str(self.number))


class Multiply(Button):
    PATTERN = r"\*(?P<number>\d+)"
    number: int

    def push(self, curr_value: int) -> int:
        return self.number * curr_value


class Divide(Button):
    PATTERN = r"/(?P<number>[1-9]+)"
    number: int

    def push(self, curr_value: int) -> int:
        return curr_value // self.number


class Replace(Button):
    PATTERN = r"(?P<original>\d+)->(?P<replacement>\d+)"
    original: int
    replacement: int

    def push(self, curr_value: int) -> int:
        return int(str(curr_value).replace(str(self.original), str(self.replacement)))


class Oct(Button):
    PATTERN = r"oct"

    def push(self, curr_value: int) -> int:
        return int(oct(curr_value)[2:])


class Bksp(Button):
    PATTERN = r"bksp"

    def push(self, curr_value: int) -> int:
        return curr_value // 10


AnyButton = Annotated[
    Append | Multiply | Divide | Replace | Oct | Bksp, Field(union_mode="left_to_right")
]
Buttons = Annotated[
    list[AnyButton], BeforeValidator(lambda text: re.findall(r"\[([^\]]+)\]", text))
]


class Input(RootModel[Buttons]):
    @classmethod
    def from_input(cls, path: Path) -> Self:
        return cls.model_validate(path.read_text())


def p1(buttons: Buttons) -> int:
    overall_set = set()
    curr_set = {0}

    for _ in range(3):
        next_set = set()
        for num in curr_set:
            for button in buttons:
                next_set.add(button.push(num))
        overall_set = overall_set.union(next_set)
        curr_set = next_set

    return sum(overall_set)


folder_path = Path(__file__).parent

p1_example_buttons = Input.from_input(folder_path / "d5-example.txt").root
print(p1(p1_example_buttons))

p1_input_buttons = Input.from_input(folder_path / "d5-input.txt").root
print(p1(p1_input_buttons))
