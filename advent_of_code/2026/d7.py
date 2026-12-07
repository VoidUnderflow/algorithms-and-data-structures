from pathlib import Path
import re
from typing import Annotated, ClassVar, Self
from pydantic import (
    BeforeValidator,
    Field,
    PrivateAttr,
    BaseModel,
    RootModel,
    TypeAdapter,
    model_validator,
)


Point = tuple[int, int]


class Node(BaseModel):
    PATTERN: ClassVar[str]
    name: str
    _position: Point | None = PrivateAttr(default=None)

    @model_validator(mode="before")
    @classmethod
    def _parse(cls, input):
        if isinstance(input, str):
            match = re.fullmatch(rf"(?P<name>\w+) is {cls.PATTERN}", input)
            if not match:
                raise ValueError(f"not a {cls.__name__}")
            return match.groupdict()
        return input


class Absolute(Node):
    PATTERN = r"at (?P<x>-?\d+),(?P<y>-?\d+)"
    x: int
    y: int


class Relative(Node):
    PATTERN = r"(?P<dx>[+-]\d+),(?P<dy>[+-]\d+) from (?P<ref>\w+)"
    dx: int
    dy: int
    ref: str


class Between(Node):
    PATTERN = r"between (?P<name_1>\w+) and (?P<name_2>\w+)"
    name_1: str
    name_2: str


AnyNode = Annotated[Absolute | Relative | Between, Field(union_mode="left_to_right")]
AnyNodeList = TypeAdapter(list[AnyNode])

Nodes = Annotated[
    dict[str, AnyNode],
    BeforeValidator(
        lambda text: {
            node.name: node
            for node in AnyNodeList.validate_python(
                [line for line in text.splitlines()]
            )
        }
    ),
]


class Graph(RootModel[Nodes]):
    @classmethod
    def from_input(cls, path: Path) -> Self:
        return cls.model_validate(path.read_text())

    def get_position(self, node_name: str) -> Point:
        if node_name not in self.root:
            raise ValueError(f"{node_name} is not in the input graph")

        node = self.root[node_name]
        if node._position is None:
            node._position = self._resolve(node)
        return node._position

    def _resolve(self, node: Node) -> Point:
        match node:
            case Absolute(x=x, y=y):
                return x, y
            case Relative(dx=dx, dy=dy, ref=ref):
                x, y = self.get_position(ref)
                return x + dx, y + dy
            case Between(name_1=name_1, name_2=name_2):
                x1, y1 = self.get_position(name_1)
                x2, y2 = self.get_position(name_2)
                return (x1 + x2) // 2, (y1 + y2) // 2
        raise ValueError(f"node has an unrecognized type: {node}")


parent_folder = Path(__file__).parent
example_graph = Graph.from_input(parent_folder / "d7-example.txt")
input_graph = Graph.from_input(parent_folder / "d7-input.txt")

print(example_graph.get_position("SHOVEL"))
print(input_graph.get_position("SHOVEL"))
