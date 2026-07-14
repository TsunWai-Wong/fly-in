from pydantic import BaseModel, Field, ValidationError, model_validator
from typing import List, Dict, Optional, Self
from enum import Enum
import re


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


class Edge(BaseModel):
    hub_1: Node
    hub_2: Node
    max_link_capacity: int = Field(ge=1)  # default: 1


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


class MapLoader:
    def __init__(self, file_path: str) -> None:
        self.file_path = file_path
        self.graph_spec = self._load_graph()

    def _extract_hub(self, line: str) -> Dict:
        meta = {}
        bracket_match = re.search(r"\[(.*?)\]", line)
        if bracket_match:
            meta_str = bracket_match.group(1)
            for part in meta_str.split():
                if "=" in part:
                    k, v = part.split("=", 1)
                    meta[k.strip()] = v.strip()

            line = line[:bracket_match.start()].strip()

        parts = line.split()
        if len(parts) < 4:
            raise ValueError(f"Invalid hub line: {line}")

        prefix_map = {
            "start_hub:": "start",
            "end_hub:": "end",
            "hub:": "regular",
        }
        hub_type = prefix_map.get(parts[0])
        if hub_type is None:
            raise ValueError(f"Invalid hub type: {line}")

        name = parts[1]
        if "-" in name:
            raise ValueError(f"Hub name cannot contain '-': {line}")
        x_coordinate = int(parts[2])
        y_coordinate = int(parts[3])

        if "zone" in meta:
            try:
                zone_type = ZoneType[meta["zone"].upper()]
            except Exception:
                raise ValueError(f"Invalid zone type: {line}")
        else:
            zone_type = ZoneType.NORMAL

        color = meta["color"] if "color" in meta else None
        max_drones = int(meta["max_drones"]) if "max_drones" in meta else 1

        return {
            "name": name,
            "x_coordinate": x_coordinate,
            "y_coordinate": y_coordinate,
            "type": hub_type,
            "zone_type": zone_type,
            "color": color,
            "max_drones": max_drones,
        }

    def _extract_connection(self, line: str, hubs: Dict[str, Node]) -> Dict:
        line = line.split(":", 1)[1].strip()
        meta = {}

        # extract optional metadata block [...]
        bracket_match = re.search(r"\[(.*?)\]", line)
        if bracket_match:
            meta_str = bracket_match.group(1)

            for part in meta_str.split():
                if "=" in part:
                    k, v = part.split("=", 1)
                    meta[k.strip()] = v.strip()

            line = line[:bracket_match.start()].strip()

        parts = line.split("-", 1)
        if len(parts) != 2:
            raise ValueError(f"Invalid connection line: {line}")
        hub_1 = hubs.get(parts[0])
        hub_2 = hubs.get(parts[1])

        if not hub_1 or not hub_2:
            raise ValueError("The hub name specified in connection "
                             f"is not found: {line}")
        if hub_1.name == hub_2.name:
            raise ValueError("Connection must link two different hubs: "
                             f"{line}")

        if "max_link_capacity" in meta:
            max_link_capacity = int(meta.get("max_link_capacity", 1))
        else:
            max_link_capacity = 1

        return {
            "hub_1": hub_1,
            "hub_2": hub_2,
            "max_link_capacity": max_link_capacity,
        }

    def _load_graph(self) -> Graph:
        nb_drones = 0
        start_hub = None
        end_hub = None
        hubs: Dict[str, Node] = {}
        connections: List[Edge] = []
        number_lines_read = 0

        try:
            with open(self.file_path, 'r') as file:
                for line_number, line in enumerate(file):
                    line = line.strip()
                    if line.startswith("#") or not line:
                        continue
                    number_lines_read += 1
                    if line.startswith("nb_drones:"):
                        if number_lines_read != 1:
                            raise ValueError("number of drones must be "
                                             "defined on ""the first line")
                        nb_drones = int(line.split(":", 1)[1].strip())
                    elif line.startswith("start_hub: "):
                        if start_hub is not None:
                            raise ValueError("Multiple start_hub entries "
                                             f"found: {line}")
                        hub = Node(**self._extract_hub(line))
                        start_hub = hub
                        if hub.name in hubs:
                            raise ValueError("Hub names cannot be duplicated: "
                                             f"{hub.name}")
                        hubs[hub.name] = hub

                    elif line.startswith("end_hub: "):
                        if end_hub is not None:
                            raise ValueError("Multiple end_hub entries found: "
                                             f"{line}")
                        hub = Node(**self._extract_hub(line))
                        end_hub = hub
                        if hub.name in hubs:
                            raise ValueError("Hub names cannot be duplicated: "
                                             f"{hub.name}")
                        hubs[hub.name] = hub
                    elif line.startswith("hub: "):
                        hub = Node(**self._extract_hub(line))
                        if hub.name in hubs:
                            raise ValueError("Duplicate hub name: "
                                             f"{hub.name}")
                        hubs[hub.name] = hub
                    elif line.startswith("connection: "):
                        connection_dict = self._extract_connection(line, hubs)
                        connections.append(Edge(**connection_dict))
                    else:
                        raise ValueError(
                            f"Unknown directive at line "
                            f"{line_number}: {line}"
                        )
            if start_hub is None or not isinstance(start_hub, Node):
                raise ValueError(f"Invalid start_hub: {start_hub}")
            if end_hub is None or not isinstance(end_hub, Node):
                raise ValueError(f"Invalid end_hub: {end_hub}")
            return Graph(
                nb_drones=nb_drones,
                start_hub=start_hub,
                end_hub=end_hub,
                hubs=list(hubs.values()),
                connections=connections
            )

        except FileNotFoundError:
            raise FileNotFoundError(f"File not found: {self.file_path}")
        except ValidationError as e:
            raise ValueError(f"Invalid graph specification: {e}")
