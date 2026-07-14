from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class ZoneType(Enum):
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Node(BaseModel):
    name: str
    x_coordinate: int
    y_coordinate: int
    type: str  # start, end, regular
    zone_type: ZoneType  # default: normal
    color: Optional[str]   # default: none
    max_drones: int = Field(ge=1)  # default: 1
    connected_nodes: List[Node] = Field(default_factory=list)

    def add_connected_nodes(self, node: Node) -> None:
        if node not in self.connected_nodes:
            self.connected_nodes.append(node)

    def get_connected_nodes(self) -> List[Node]:
        return self.connected_nodes
