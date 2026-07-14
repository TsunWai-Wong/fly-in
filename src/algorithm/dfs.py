from typing import List

from src.graph.edge import Edge
from src.time_graph.time_graph import TimeGraph
from src.time_graph.time_graph_edge import TimeGraphEdge
from src.time_graph.time_graph_node import TimeGraphNode
from src.time_graph.time_graph_object import TimeGraphObject


class DFS():
    graph: TimeGraph
    number_drones: int
    number_drones_delivered: int
    paths: List[List[TimeGraphObject]]

    def __init__(self, graph: TimeGraph):
        self.graph = graph
        self.number_drones = graph.graph.nb_drones
        self.number_drones_delivered = 0
        self.paths = []

    def _fill_flow(self, path: List[TimeGraphObject], value: int) -> None:
        for obj in path:
            obj.load += value

    def _sort_edges(self, node: TimeGraphNode) -> List[TimeGraphEdge]:
        """
        Priority to priority zones over other zones
        Priority to other edges over wait edges
        """
        edges = node.get_edges()

        def sort_logic(edge: TimeGraphEdge):
            is_priority_node = False
            if isinstance(edge.object, Edge):
                connected_node = edge.get_connected_node(node)
                is_priority_node = connected_node.object.is_priority()
            is_wait_edge = edge.is_wait_edge()
            return (not is_priority_node, is_wait_edge)

        return sorted(edges, key=sort_logic)

    def _generate_path(self, path: List[TimeGraphObject],
                       visited_nodes: set[TimeGraphNode],
                       dead_end_nodes: set[TimeGraphNode]) -> List[TimeGraphObject] | None:
        current_node = path[-1]

        if current_node.object == self.graph.graph.end_hub:
            return path

        visited_nodes.add(current_node)

        for edge in self._sort_edges(current_node):
            next_node = edge.get_connected_node(current_node)
            if next_node in visited_nodes or next_node in dead_end_nodes:
                continue
            elif next_node.is_full() or edge.is_full():
                continue
            else:
                path.append(edge)
                path.append(next_node)
                result = self._generate_path(path, visited_nodes, dead_end_nodes)
                if result:
                    return result
                path.pop()
                path.pop()
        dead_end_nodes.add(current_node)  # node without outgoing edge
        visited_nodes.discard(current_node)
        return None

    def _solve(self) -> List[TimeGraphObject] | None:
        number_of_max_tries = 20
        number_of_tries = 0

        while number_of_tries <= number_of_max_tries:
            path = self._generate_path(
                [next(iter(self.graph.nodes[0]))], set(), set()
            )
            if path:
                self._fill_flow(path, 1)
                return path
            self.graph.expand_graph()
            number_of_tries += 1

    def solve_all(self) -> List[List[TimeGraphObject] | None]:
        while self.number_drones_delivered < self.number_drones:
            path = self._solve()
            if path:
                self.paths.append(path)
                self.number_drones_delivered += 1
            else:
                break
        return self.paths
