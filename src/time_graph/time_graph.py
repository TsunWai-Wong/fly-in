from typing import Dict, Set
from functools import lru_cache

from src.graph.graph import Graph
from src.graph.node import Node
from .time_graph_node import TimeGraphNode
from .time_graph_edge import TimeGraphEdge, EdgeCondition
from .time_graph_transit_node import TimeGraphTransitNode


class TimeGraph():
    graph: Graph
    step: int
    nodes: Dict[int, Set[TimeGraphNode]]

    def __init__(self, graph: Graph):
        self.graph = graph
        self.step = 0

        start_node = self._create_node(graph.start_hub, self.step)
        self.nodes = {self.step: {start_node}}

    @lru_cache(maxsize=None)
    def _create_node(self, object: Node, step: int) -> TimeGraphNode:
        """Create move node or transit node"""
        return TimeGraphNode(object, step)

    @lru_cache(maxsize=None)
    def _create_transit_node(self, object: Node, step: int) -> TimeGraphNode:
        return TimeGraphTransitNode(object, step)

    def expand_graph(self):
        """
        for each node in current time step:
            if node is a transit node:
                arrival_node = create_move_node(node.object, new_step)
                edge = create edge (node -> arrival_node), capacity = node.destination's capacity
                add edge to node
                continue

            create wait node
            create an edge connceting to new wait node (e.g. (node A, step 0) -> (node A, step 1)) ( use the destination node's capacity)
            add edge to current node

            for every connected nodes of current node (object.get_connected_nodes):
                if connected_node is blocked or graph.get_edge(current node, connected_node).get_capacity() <= 0 or connected_node.get_capacity() <= 0:
                    continue
                if connected_node is restricted:
                    new_node = create transit node (put the destination node in the object attribute)
                else:
                    new node = create move node
                    create edge from current node to new node
                    add edge from current node to new node
        """
        for current_node in self.nodes[self.step]:
            if isinstance(current_node, TimeGraphTransitNode):
                next_node = self._create_node(current_node.object, self.step+1)
                self.nodes.setdefault(self.step+1, set()).add(next_node)
                edge = TimeGraphEdge(current_node.object, self.step,
                                     current_node, next_node,
                                     EdgeCondition.ARRIVAL)
                current_node.add_edge(edge)
                continue

            wait_node = self._create_node(current_node.object, self.step+1)
            self.nodes.setdefault(self.step+1, set()).add(wait_node)
            edge = TimeGraphEdge(current_node.object, self.step,
                                 current_node, wait_node,
                                 EdgeCondition.WAIT)
            current_node.add_edge(edge)

            for connected_node in current_node.object.get_connected_nodes():
                if connected_node.is_blocked():
                    continue
                if self.graph.get_edge(current_node.object, connected_node).get_capacity() <= 0:
                    continue
                if connected_node.get_capacity() <= 0:
                    continue
                if connected_node.is_restricted():
                    transit_node = self._create_transit_node(connected_node, self.step+1)
                    self.nodes.setdefault(self.step+1, set()).add(transit_node)
                    edge = TimeGraphEdge(connected_node, self.step,
                                         current_node, transit_node,
                                         EdgeCondition.DEPARTURE)
                    current_node.add_edge(edge)
                else:
                    move_node = self._create_node(connected_node, self.step+1)
                    self.nodes.setdefault(self.step+1, set()).add(move_node)
                    connection = self.graph.get_edge(current_node.object, connected_node)
                    edge = TimeGraphEdge(connection, self.step,
                                         current_node, move_node,
                                         EdgeCondition.MOVE)
                    current_node.add_edge(edge)

        self.step += 1
