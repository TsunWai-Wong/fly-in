from pydantic import BaseModel, Field
from .node import Node


class Edge(BaseModel):
    hub_1: Node
    hub_2: Node
    max_link_capacity: int = Field(ge=1)  # default: 1

    def get_capacity(self) -> int:
        return self.max_link_capacity
