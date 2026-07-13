class Graph:

attributes:
- nb_drones: int = Field(gt=0)
- start_hub: Node
- end_hub: Node
- hubs: List[Node]
- connections: List[Edge]

methods:
- get_edge(node_1: Node, node_2: Node)

---------------
class Node

attributes:
- node_type: str  # type: start, end, regular
- zone_type: str  # default: normal, other types: blocked, restricted, priority
- connected_nodes: List[Node]
- colour: Optional[str]
- name: str
- x_coordinate: int
- y_coordinate: int
- max_drones: int # default: 1

methods:
- add_connected_node(node: Node) -> None
- get_connected_nodes() -> List[Node]

---------------
class Edge

attributes:
- node_1: Node
- node_2: Node
- max_link_capacity: int

---------------
class TimeGraph

attributes:
- graph: Graph
- step: int
- nodes: Dict[step: intm, set[TimeGraphNode]]

methods
- __init__(): set step = 0, add start node to nodes list
- next_step(): expand the graph by one step
- (lru_cache, return same object if parameters are the same) _create_wait_node(node_object: Node, step: int)
- (lru_cache, return same object if parameters are the same) _create_move_node(node_object: Node, step: int)
- (lru_cache, return same object if parameters are the same) _create_transit_node(node_object: Node, step: int)

The logic of expanding the graph:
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

---------------
class TimeGraphObject(ABC)

attributes:
- object: Node | Edge
- step: int
- capacity: int
- load: int

methods:
- get_capacity()
- is_full(): check whether load == capacity

---------------
class TimeGraphNode(TimeGraphObject)

attributes:
- edges: List[TimeGraphEdge]

methods:
__init__(object: Node, step: int) -> None: set capacity equal to object's capacity and load = 0. For wait node, capacity = destination node capacity
- get_edges() -> List[TimeGraphEdge]
- add_edge(edge: TimeGraphEdge) -> None: append an edge to edges list 

---------------
class TimeGraphTransitNode(TimeGraphNode)

methods:
(not really implement differently, this is actually inherited from TimeGraphNode class)
-__init__(object: Node, step: int) -> None: store object of destination which will be used to initialize destination node later, set capacity equal to object's capacity and load = 0. 

---------------
class TimeGraphEdge(TimeGraphObject)
attributes
- node_1: TimeGraphNode
- node_2: TimeGraphNode

methods:
-__init__(object: Edge, step: int, node_1: TimeGraphNode, node_2: TimeGraphNode): set capacity equal to object's capacity and load = 0. 
- get_connected_node(TimeGraphNode) -> TimeGraphNode: return the inherited class TimeGraphObject

---------------
class DFS

attributes:
- graph: TimeGraph
- number_drones: int
- number_drones_delivered: int
- paths: List[List[TimeGraphObject]]

methods:
- __init__(graph: TimeGraph, number_drones: int)
- solve_all() -> List[List[TimeGraphObject]]: get paths for all drones
- _solve():
- _generate_path(path: List[TimeGraphObject], visited_nodes: set[TimeGraphNode], dead_end_nodes: set(TimeGraphNode)) -> List[TimeGraphObject] | None: get a path
- _fill_flow(path: List[TimeGraphObject], value: int) -> None: for every object along the path, add one to the load
- _sort_edges(node: TimeGraphNode) -> List[TimeGraphEdge]: sort the edges according to 1. edges to priority zone are preferred than edges the other zones 2. edges to a move edge > transit edge > wait edge


The Logic of _solve method
number_of_max_tries = ?
number_of_tries = 0

while number_of_tries <= number_of_max_tries:
	path = _generate_path()
	if path:
		return path
	graph.next_step()
	number_of_tries += 1


The logic of generating a path:
current_node = path[-1]
if current_node is an end node:
    return path
visited_nodes.add(current_node)
for edge in _sort_edges(current node):
    next_node = edge.get_connected_node(current_node)
    if edge.is_full() or next_node.is_full() or next_node in visited_nodes or next_node in dead_end_nodes:
		continue
	else:
        path.append(edge)
        path.append(next_node)
        result = self._generate_path(path, visited_nodes, dead_end_nodes)
        if result:
            return result
		remove last 2 elements in path
dead_end_nodes.add(current_node) # node without outgoing edge
visited_nodes.discard(current_node)
return None