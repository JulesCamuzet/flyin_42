from enum import Enum
from typing import Optional


class MapConfigError(Exception):
    """Error relative to the MapConfig module"""

    def __init__(self, msg: str) -> None:
        """MapConfigError constructor"""

        super().__init__(msg)


class StartNodeNotFound(MapConfigError):
    """StartNodeFound error"""

    def __init__(self) -> None:
        """StartNodeFound error constructor"""

        super().__init__(
            "The start node could not be found."
        )


class NodeType(str, Enum):
    """Enum that describe the type of a node"""

    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class NodeSituation(str, Enum):
    """Enum that describe if the node is the start, the end or normal"""

    START = "start"
    END = "end"
    REGULAR = "regular"


class NodeConnection:
    """Describe a connection to one Node"""

    def __init__(
        self,
        node_id: str,
        max_link_capacity: int
    ):
        """NodeConnectionConstructor"""

        self.node_id = node_id
        self.max_link_capacity = max_link_capacity

    def __str__(self) -> str:
        """NodeConnection str function"""

        return (
            f"\t\tnode_id: {self.node_id}\n"
            f"\t\tmax_link_capacity: {self.max_link_capacity}"
        )


class Node:
    """Describe a map node"""

    def __init__(
        self,
        id: str,
        position: tuple[int, int],
        situation: NodeSituation,
        connections: list[NodeConnection],
        color: Optional[str | None] = None,
        max_drones: int = 1,
        n_type: Optional[NodeType] = NodeType.NORMAL
    ) -> None:
        """Node constructor"""

        self.id = id
        self.position = position
        self.type = n_type
        self.situation = situation
        self.connections = connections
        self.curr_drones_ids: list[str] = []
        self.color = color
        self.max_drones = max_drones

    def __str__(self) -> str:
        """Node str function"""

        return (
            f"\tid: {self.id}\n"
            f"\tposition: {self.position}\n"
            f"\ttype: {self.type}\n"
            f"\tsituation: {self.situation}\n"
            f"\tconnections:\n"
            f"{"\n\n".join(
                map(lambda con: str(con), self.connections)
            )}\n"
            f"\tcurr_drones_ids: {self.curr_drones_ids}\n"
            f"\tcolor: {self.color}\n"
            f"\tmax_drones: {self.max_drones}\n"
        )


class Drone:
    """Describe a drone"""

    def __init__(
        self,
        drone_id: str,
        position: tuple[int, int],
        curr_node_id: str
    ) -> None:
        """Drone constructor"""

        self.id = drone_id
        self.position = position
        self.curr_node_id = curr_node_id


class MapConfig:
    """Contains the map configuration"""

    def __init__(
        self,
        drones_count: int,
        nodes: list[Node]
    ) -> None:
        """MapConfig constructor"""

        self.drones_count = drones_count
        self.nodes = nodes
        self.drones_dict: dict[str, Drone] = {}
        self.nodes_dict: dict[str, Node] = {}

    def __str__(self) -> str:
        """The str MapConfig fonction"""

        nodes_str = "\n".join(
            map(lambda node: str(node), self.nodes)
        )

        return (
            f"drones_count: {self.drones_count}\n"
            f"nodes:\n{nodes_str}\n"
            f"nodes_dict: {self.nodes_dict}\n"
            f"drones_dict: {self.drones_dict}\n"
        )

    def __init_nodes_dict(self) -> None:
        """Init the nodes dictionnary"""

        for node in self.nodes:
            self.nodes_dict[node.id] = node

    def __init_drones_dict(self) -> None:
        """Init the drones dict"""

        start_node: Node | None = None
        for node in self.nodes:
            if node.situation == NodeSituation.START:
                start_node = node

        if start_node is None:
            raise StartNodeNotFound()

        for i in range(self.drones_count):
            self.drones_dict[str(i)] = Drone(
                str(i),
                start_node.position,
                start_node.id
            )

    def init(self) -> None:
        """Init the dicts"""

        self.__init_drones_dict()
        self.__init_nodes_dict()
