from abc import ABC
from src.graph.node import Node
from src.graph.edge import Edge


class TimeGraphObject(ABC):
    object: Node | Edge
    step: int
    capacity: int
    load: int

    def __init__(self, object: Node | Edge, step: int) -> None:
        self.object = object
        self.step = step
        self.capacity = (object.max_drones if isinstance(object, Node)
                         else object.max_link_capacity)
        self.load = 0

    def get_capacity(self):
        return self.capacity

    def is_full(self):
        return self.load == self.capacity
