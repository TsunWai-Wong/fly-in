from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING

from src.graph.node import Node
from src.graph.edge import Edge
from .time_graph_object import TimeGraphObject

# avoid circular import error
if TYPE_CHECKING:
    from .time_graph_node import TimeGraphNode


class EdgeCondition(Enum):
    WAIT = "wait"
    MOVE = "move"
    DEPARTURE = "from_origin_to_transit"
    ARRIVAL = "from_transit_to_destination"  # destination is a resticted zone


class TimeGraphEdge(TimeGraphObject):
    node_1: TimeGraphNode
    node_2: TimeGraphNode

    def __init__(self, object: Edge | Node,
                 step: int, node_1: TimeGraphNode,
                 node_2: TimeGraphNode, condition: EdgeCondition) -> None:
        super().__init__(object, step)
        self.node_1 = node_1
        self.node_2 = node_2
        self.condition = condition

    def get_connected_node(self, node: TimeGraphNode) -> TimeGraphNode | None:
        if self.node_1 == node:
            return self.node_2
        elif self.node_2 == node:
            return self.node_1
        else:
            return None

    def is_wait_edge(self) -> bool:
        return self.condition == EdgeCondition.WAIT
