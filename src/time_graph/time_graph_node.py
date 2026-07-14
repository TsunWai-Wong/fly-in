from __future__ import annotations

from typing import List, TYPE_CHECKING

from src.graph.node import Node
from .time_graph_object import TimeGraphObject

# avoid circular import error
if TYPE_CHECKING:
    from .time_graph_edge import TimeGraphEdge


class TimeGraphNode(TimeGraphObject):
    edges: List[TimeGraphEdge]

    def __init__(self, object: Node, step: int) -> None:
        super().__init__(object, step)
        self.edges = []

    def add_edge(self, edge: TimeGraphEdge) -> None:
        self.edges.append(edge)

    def get_edges(self) -> List[TimeGraphEdge]:
        return self.edges
