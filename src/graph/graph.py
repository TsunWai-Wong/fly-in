from pydantic import BaseModel, Field, model_validator
from typing import List, Self
from .node import Node
from .edge import Edge


class Graph(BaseModel):
    nb_drones: int = Field(gt=0)
    start_hub: Node
    end_hub: Node
    hubs: List[Node]
    connections: List[Edge]

    # different from hub 1, ab and ba cannot exist at the same time
    @model_validator(mode='after')
    def check_duplicated_connections(self) -> Self:
        for i in range(len(self.connections)):
            for j in range(i + 1, len(self.connections)):
                conncetion_1 = self.connections[i]
                conncetion_2 = self.connections[j]
                if (conncetion_1.hub_1.name == conncetion_2.hub_2.name
                   and conncetion_1.hub_2.name == conncetion_2.hub_1.name):
                    raise ValueError("Duplicated connections found")
        return self

    def get_edge(self, node_1: Node, node_2: Node) -> Edge | None:
        for edge in self.connections:
            if (edge.hub_1.name == node_1.name
                and edge.hub_2.name == node_2.name) or \
               (edge.hub_1.name == node_2.name
               and edge.hub_2.name == node_1.name):
                return edge
        return None
