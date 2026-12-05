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

    def push_p2(self, curr_value: int) -> int:
        post_push = self.push(curr_value)
        if len(str(post_push)) > 4:
            return curr_value
        return post_push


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


def p2(buttons: Buttons) -> int:
    overall_set = set()
    curr_set = {0}

    while True:
        next_set = set()
        for num in curr_set:
            for button in buttons:
                next_num = button.push_p2(num)
                if next_num != num and next_num not in overall_set:
                    next_set.add(next_num)

        if len(next_set) == 0:
            break

        overall_set = overall_set.union(next_set)
        curr_set = next_set

    return sum(overall_set)


folder_path = Path(__file__).parent

example_buttons = Input.from_input(folder_path / "d5-example.txt").root
print(p1(example_buttons))
print(p2(example_buttons))

input_buttons = Input.from_input(folder_path / "d5-input.txt").root
print(p1(input_buttons))
print(p2(input_buttons))
