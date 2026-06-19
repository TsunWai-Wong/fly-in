from pydantic import BaseModel, Field, ValidationError
from typing import List, Dict, Optional
from enum import Enum
import re


class ZoneType(Enum):
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Hub(BaseModel):
    name: str
    x_coordinate: int
    y_coordinate: int
    type: str  # start, end, regular
    zone_type: ZoneType  # default: normal
    color: Optional[str]   # default: none
    max_drones: int = Field(ge=1)  # default: 1


class Connection(BaseModel):
    hub_1: Hub
    hub_2: Hub
    max_link_capacity: int = Field(ge=1)  # default: 1


class Graph(BaseModel):
    nb_drones: int = Field(gt=0)
    start_hub: Hub
    end_hub: Hub
    hubs: List[Hub]
    connections: List[Connection]

    # different from hub 1, ab and ba cannot exist at the same time
    # A validation function will be implemented here


class MapLoader:
    def __init__(self, file_path: str) -> None:
        self.file_path = file_path
        self.graph_spec = self._load_graph()

    def _extract_hub(line: str) -> Dict:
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

    def _extract_connection(line: str, hubs: Dict[str, Hub]) -> Dict:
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

        parts = line.split()
        if len(parts) < 2:
            raise ValueError(f"Invalid connection line: {line}")

        hub_1 = hubs.get((parts[0].split("-", 1)[1]))
        hub_2 = hubs.get((parts[1].split("-", 1)[1]))

        if not hub_1 or not hub_2:
            raise ValueError(f"The hub name specified in connection is not found: {line}")
        if hub_1.name == hub_2.name:
            raise ValueError(f"Connection must link two different hubs: {line}")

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
        hubs: Dict[str, Hub] = {}
        connections: List[Connection] = []

        try:
            with open(self.file_path, 'r') as file:
                for line_number, line in enumerate(file):
                    line = line.strip()
                    if line.startswith("nb_drones:"):
                        if line_number == 0:
                            nb_drones = int(line.split(":", 1)[1].strip())
                        else:
                            raise ValueError("number of drones must be defined on the first line")
                    elif line.startswith("start_hub: "):
                        if start_hub is not None:
                            raise ValueError("Multiple start_hub entries found")
                        hub = Hub(**self._extract_hub(line))
                        start_hub = hub
                        # ???
                        if hub.name in hubs:
                            raise ValueError(f"Hub names cannot be duplicated: {hub.name}")
                        hubs[hub.name] = hub

                    elif line.startswith("end_hub: "):
                        if end_hub is not None:
                            raise ValueError("Multiple end_hub entries found")
                        hub = Hub(**self._extract_hub(line))
                        end_hub = hub
                        # ???
                        if hub.name in hubs:
                            raise ValueError(f"Hub names cannot be duplicated: {hub.name}")
                        hubs[hub.name] = hub
                    elif line.startswith("hub: "):
                        hub = Hub(**self._extract_hub(line))
                        if hub.name in hubs:
                            raise ValueError(f"Duplicate hub name: {hub.name}")
                        hubs[hub.name] = hub
                    elif line.startswith("connection: "):
                        connection_dict = self._extract_connection(line, hubs)
                        connections.append(Connection(**connection_dict))
                    elif line.startswith("#") or not line:
                        continue
                    else:
                        raise ValueError(
                            f"Unknown directive at line "
                            f"{line_number}: {line}"
                        )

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
