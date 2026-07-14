from pydantic import BaseModel, Field
from .node import Node


class Edge(BaseModel):
    hub_1: Node
    hub_2: Node
    max_link_capacity: int = Field(ge=1)  # default: 1

    def get_capacity(self) -> int:
        return self.max_link_capacity

    def get_connected_node(self, node: Node) -> Node | None:
        if self.hub_1 == node:
            return self.hub_2
        elif self.hub_2 == node:
            return self.hub_1
        else:
            return None
