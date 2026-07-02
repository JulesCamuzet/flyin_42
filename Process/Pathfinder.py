from Process.MapConfig import (
    MapConfig,
    NodeSituation,
    NodeType
)


class PathfinderError(Exception):
    """Error relative to the Pathfinder module"""

    def __init__(self, msg: str) -> None:
        """PathfinderError constructor"""

        super().__init__(msg)


class StartNodeNotFound(PathfinderError):
    """StartNodeFound error"""

    def __init__(self) -> None:
        """StartNodeFound error constructor"""

        super().__init__(
            "The start node could not be found."
        )


class EndNodeNotFound(PathfinderError):
    """EndNodeFound error"""

    def __init__(self) -> None:
        """EndNodeFound error constructor"""

        super().__init__(
            "The End node could not be found."
        )


class NodeNotFound(PathfinderError):
    """NodeNotFound error"""

    def __init__(self, id: str) -> None:
        """NodeNotFound error constructor"""

        super().__init__(
            f"The {id} node could not be found."
        )


class PathsNotFound(PathfinderError):
    """PathsNotFound error"""

    def __init__(self) -> None:
        """PathsNotFound error constructor"""

        super().__init__(
            "The paths have not been found"
        )


class NoPathFound(PathfinderError):
    """NoPathFound error"""

    def __init__(self) -> None:
        """NoPathFound error constructor"""

        super().__init__(
            "No path could be found to solve the map. "
            "ABORT THE MISSION."
        )


class Pathfinder:
    """Find the most optimized path for the drones"""

    def __init__(self, map_config: MapConfig) -> None:
        """Pathfinder constructor"""

        self.map_config = map_config
        self.start_node_id = ""
        self.end_node_id = ""
        self.drone_paths: dict[str, list[str]] = {}

    def __get_start_node_id(self) -> str:
        """
        Get the id of the start node.

        Returns:
            start_node_id (str): the id of the start node.
        """

        for node in self.map_config.nodes:
            if node.situation == NodeSituation.START:
                return node.id

        raise StartNodeNotFound()

    def __get_end_node_id(self) -> str:
        """
        Get the id of the end node.

        Returns:
            end_node_id (str): the id of the end node.
        """

        for node in self.map_config.nodes:
            if node.situation == NodeSituation.END:
                return node.id

        raise EndNodeNotFound()

    def init(self) -> None:
        """
        Init the pathfinder
        """

        self.start_node_id = self.__get_start_node_id()
        self.end_node_id = self.__get_end_node_id()
        self.output = ""

    def __bfs(self) -> list[list[str]]:
        """
        Find all paths for every drone.

        Returns:
            paths (list[list[str]]): All possible paths sorted by length.
        """

        paths: list[list[str]] = []
        nodes_dict = self.map_config.nodes_dict
        queue: list[list[str]] = []
        curr = 0
        queue = [[self.start_node_id]]

        while curr < len(queue):
            curr_path = queue[curr]
            curr_id = curr_path[len(curr_path) - 1]

            if curr_id == self.end_node_id:
                paths.append(curr_path)

            curr_node = nodes_dict[curr_id]

            if curr_node is None:
                raise NodeNotFound(curr_id)

            for connection in curr_node.connections:
                if connection.node_id in curr_path:
                    continue
                if nodes_dict[connection.node_id].max_drones < 1:
                    continue
                if connection.max_link_capacity < 1:
                    continue

                new_path = curr_path.copy()
                connected_node = nodes_dict[connection.node_id]
                cost = 1

                match connected_node.type:
                    case NodeType.BLOCKED:
                        continue
                    case NodeType.RESTRICTED:
                        cost = 2
                    case _:
                        pass

                if cost == 2:
                    if connection.max_link_capacity < 1:
                        continue
                    new_path.append(connection.node_id + "-t")
                new_path.append(connection.node_id)

                queue.append(new_path)

            curr += 1

        if (len(paths) == 0):
            raise NoPathFound()
        sorted_paths = sorted(paths, key=lambda p: len(p))
        return sorted_paths

    def find_shortest_path_with_priority(
        self,
        sorted_paths: list[list[str]]
    ) -> list[str]:
        """
        Filter the sorted paths to return either the shortest
        or the shortest that contains a priority node.

        Args:
            - sorted_paths (list[list[str]]): the possible paths
                sorted by length.

        Returns:
            - shortest_path (list[str]): the shortest path
        """

        try:
            shortest_path = sorted_paths[0]
            shortest_path_len = len(shortest_path)
            max_prio_count = 0
            for path in sorted_paths:
                if len(path) > shortest_path_len:
                    return shortest_path
                curr_prio_count = 0
                for step in path:
                    if not step.endswith("-t"):
                        node = self.map_config.nodes_dict[step]
                        if node is None:
                            raise NodeNotFound(step)
                        if node.type == NodeType.PRIORITY:
                            curr_prio_count += 1
                if curr_prio_count > max_prio_count:
                    max_prio_count = curr_prio_count
                    shortest_path = path

            return shortest_path

        except PathfinderError as e:
            raise e

        except Exception as e:
            raise PathfinderError(str(e))

    def format_output(self) -> None:
        """Format the output based on the paths"""

        try:
            drone_ids = list(self.drone_paths.keys())
            if len(drone_ids) == 0:
                raise PathsNotFound()

            output = ""
            max_turn = 0
            for drone_id in drone_ids:
                path_len = len(self.drone_paths[drone_id])
                if path_len > max_turn:
                    max_turn = path_len
            for i in range(1, max_turn):
                line = ""
                for drone_id in drone_ids:
                    curr_path = self.drone_paths[drone_id]
                    if i >= len(curr_path):
                        continue
                    if curr_path[i] == curr_path[i - 1]:
                        continue
                    curr_zone = curr_path[i]
                    if curr_zone.endswith("-t"):
                        curr_zone = curr_zone.replace("-t", "-connection")
                    line += f"{drone_id}-{curr_zone} "
                line = line.strip()
                line += "\n"
                output += line

            self.output = output.strip()

        except PathfinderError as e:
            raise e

        except Exception as e:
            raise PathfinderError(str(e))

    def find_paths(self) -> None:
        """
        Find the paths
        """

        try:
            paths = self.__bfs()
            shortest_path = self.find_shortest_path_with_priority(paths)
            for i in range(self.map_config.drones_count):
                curr_path = shortest_path.copy()
                for j in range(i):
                    curr_path.insert(0, self.start_node_id)
                self.drone_paths[f"D{str(i)}"] = curr_path
            self.format_output()

        except PathfinderError as e:
            raise e

        except Exception as e:
            raise PathfinderError(str(e))

    def get_paths(self) -> dict[str, list[str]]:
        """
        Returns:
            paths (dict[str, list[str]]):
                All the paths for all drones.
        """

        return self.drone_paths

    def get_output(self) -> str:
        """
        Returns:
            output (str): The formatted output.
        """

        return self.output
