import re
import numpy as np
from pathlib import Path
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


def _names(node: Node) -> list[str]:
    match node:
        case Relative(ref=ref):
            return [node.name, ref]
        case Between(name_1=name_1, name_2=name_2):
            return [node.name, name_1, name_2]
    return [node.name]


def p2(nodes: list[AnyNode], target: str) -> Point:
    # Collect all possible node names and assign an id to each.
    names = sorted({name for node in nodes for name in _names(node)})
    index = {name: i for i, name in enumerate(names)}

    # Build an equation and solve it.
    A = np.zeros((len(nodes), len(names)))
    b = np.zeros((len(nodes), 2))

    for nrow, node in enumerate(nodes):
        node_idx = index[node.name]
        match node:
            case Absolute(x=x, y=y):
                A[nrow, node_idx] += 1
                b[nrow] = x, y
            case Relative(dx=dx, dy=dy, ref=ref):
                A[nrow, node_idx] += 1
                A[nrow, index[ref]] -= 1
                b[nrow] = dx, dy
            case Between(name_1=name_1, name_2=name_2):
                A[nrow, node_idx] += 2
                A[nrow, index[name_1]] -= 1
                A[nrow, index[name_2]] -= 1

    solution, *_ = np.linalg.lstsq(A, b, rcond=None)
    x, y = solution[index[target]]
    return round(x), round(y)


parent_folder = Path(__file__).parent
example_graph = Graph.from_input(parent_folder / "d7-example.txt")
input_graph = Graph.from_input(parent_folder / "d7-input.txt")

print(example_graph.get_position("SHOVEL"))
print(input_graph.get_position("SHOVEL"))

nodes = AnyNodeList.validate_python(
    (parent_folder / "d7-input.txt").read_text().splitlines()
)
print(p2(nodes, "X"))
