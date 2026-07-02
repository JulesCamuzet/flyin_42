from Process.MapConfig import (
    MapConfig,
    Node,
    NodeSituation,
    NodeType,
    NodeConnection
)
from Parsing.Errors import (
    ReadfileError,
    RawInputNotFoundError,
    DronesNumberLineError,
    HubLineError,
    UnknownLineError,
    ConnectionLineError,
    NodesNotFoundError,
    HubNotFoundError,
    DuplicatedConnectionError,
    ParserError,
    NbDronesNotFoundError
)


class Parser:
    """Parse the input file"""

    def __init__(self, input_file: str) -> None:
        """Parser constructor"""

        self.__input_file = input_file
        self.__map_config: MapConfig | None = None
        self.__raw_input: str | None = None
        self.__nb_drones: int | None = None
        self.__nodes: list[Node] = []

    def init(self) -> None:
        """Read the file and save the raw input"""

        try:
            with open(self.__input_file, 'r') as f:
                self.__raw_input = f.read()

        except Exception:
            raise ReadfileError

    def __process_first_line(self, line: str) -> None:
        """
        Process the first configuration line (should be the drones number)

        Args:
            line (str): the line to process
        """

        try:
            splitted_line = line.strip().split(":")
            if len(splitted_line) != 2:
                raise DronesNumberLineError

            [capacity_info, nb_drones] = splitted_line

            if capacity_info.strip() != "nb_drones":
                raise DronesNumberLineError

            self.__nb_drones = int(nb_drones)

            if self.__nb_drones < 0:
                raise DronesNumberLineError()

        except Exception:
            raise DronesNumberLineError()

    def __process_hub_line(self, line: str) -> None:
        """
        Process a hub configuration line

        Args:
            line (str): the line to process
        """

        def process_mandatory_data(data: str) -> tuple[str, int, int]:
            """
            Process the mandatory data of a hub configuration line

            Args:
                data (str): the data to process
            """

            try:
                splitted_data = data.strip().split(" ")
                if len(splitted_data) != 3:
                    raise HubLineError(
                        "Wrong mandatory data words count."
                    )

                [hub_id, x, y] = splitted_data
                return (hub_id, int(x), int(y))

            except ValueError:
                raise ParserError(
                    "Invalid coordinate. Only valid integer are accepted."
                )

            except ParserError as e:
                raise e

            except Exception as e:
                raise ParserError(str(e))

        def process_metadata(data: str) -> tuple[
            str | None,
            NodeType | None,
            int
        ]:
            """
            Process the metadata of a hub configuration line

            Args:
                data (str): the data to process
            """

            try:
                if not data.strip().endswith("]"):
                    raise HubLineError("Metadata does not ends with ]")

                splitted_data = data.strip().split("]")[0].strip().split(" ")
                color: str | None = None
                zone: NodeType | None = None
                max_drones: int | None = None
                for item in splitted_data:
                    splitted_item = item.strip().split("=")
                    if (len(splitted_item) != 2):
                        raise HubLineError("Invalid metadata syntax")
                    [key, value] = splitted_item
                    match key:
                        case "color":
                            if color is not None:
                                raise HubLineError(
                                    "Color metadata duplicated."
                                )

                            color = value

                        case "zone":
                            if zone is not None:
                                raise HubLineError(
                                    "Zone metadata duplicated."
                                )

                            if value not in [
                                "normal",
                                "blocked",
                                "restricted",
                                "priority"
                            ]:
                                raise HubLineError(
                                    f"Invalid zone type: {value}."
                                )

                            zone = NodeType(value)

                        case "max_drones":
                            if max_drones is not None:
                                raise HubLineError(
                                    "Max drones metadata duplicated."
                                )

                            try:
                                max_drones = int(value)
                            except ValueError:
                                raise HubLineError(
                                    "Invalid drones capacity integer."
                                )

                            if max_drones < 0:
                                raise HubLineError(
                                    "Drones capacity should "
                                    "be a positive integer."
                                )

                        case _:
                            raise HubLineError(f"Unknown metadata: {key}.")

                if max_drones is None:
                    max_drones = 1

                return (color, zone, max_drones)

            except ParserError as e:
                raise e

            except Exception as e:
                raise HubLineError(str(e))

        try:
            if line.startswith("hub:"):
                line = line.strip().split("hub:")[1]
                situation = NodeSituation.REGULAR
            elif line.startswith("start_hub:"):
                for node in self.__nodes:
                    if node.situation == NodeSituation.START:
                        raise HubLineError("Only one start hub is accepted.")
                line = line.strip().split("start_hub:")[1]
                situation = NodeSituation.START
            elif line.startswith("end_hub:"):
                for node in self.__nodes:
                    if node.situation == NodeSituation.END:
                        raise HubLineError("Only one end hub is accepted.")
                line = line.strip().split("end_hub:")[1]
                situation = NodeSituation.END
            else:
                raise HubLineError("Unknown line header.")

            splitted_line = line.strip().split("[")
            mandatory_data = splitted_line[0]
            metadata: str | None = None
            (hub_id, x, y) = process_mandatory_data(mandatory_data)
            if '-' in hub_id or ' ' in hub_id:
                raise HubLineError("Hub id can not contains '-' or ' '")
            for node in self.__nodes:
                if node.id == hub_id:
                    raise ParserError(f"Duplicated hub id: {hub_id}")
            color, zone, max_drones = (None, None, 1)
            if len(splitted_line) == 2:
                metadata = splitted_line[1]
                (color, zone, max_drones) = process_metadata(metadata)
            if zone is None:
                zone = NodeType.NORMAL
            node = Node(
                id=hub_id,
                position=(x, y),
                situation=situation,
                connections=[],
                color=color,
                max_drones=max_drones,
                n_type=zone
            )
            self.__nodes.append(node)

        except ParserError as e:
            raise e

        except Exception as e:
            raise HubLineError(str(e))

    def __process_connection_line(self, line: str) -> None:
        """
        Process a connection line

        Args:
            line (str): the line to process
        """

        def process_metadata(data: str) -> int:
            """
            Process the metadata of a hub configuration line

            Args:
                data (str): the data to process
            """

            try:
                if not data.strip().endswith("]"):
                    raise ConnectionLineError(
                        "Line does not ends with ]."
                    )
                splitted_data = data.strip().split("]")[0].strip().split(" ")
                max_link_capacity: int | None = None
                for item in splitted_data:
                    splitted_item = item.strip().split("=")
                    if len(splitted_item) != 2:
                        raise ConnectionLineError("Invalid metadata syntax.")
                    [key, value] = splitted_item
                    match key:
                        case "max_link_capacity":
                            if max_link_capacity is not None:
                                raise HubLineError(
                                    "max_link_capacity "
                                    "specified too many times"
                                )

                            try:
                                max_link_capacity = int(value)
                            except ValueError:
                                raise HubLineError(
                                    "Invalid connection capacity integer."
                                )

                            if max_link_capacity < 0:
                                raise HubLineError(
                                    "Connection capacity should "
                                    "be a positive integer."
                                )

                        case _:
                            raise ConnectionLineError("Unknown metadata.")

                if max_link_capacity is None:
                    return 1

                return max_link_capacity

            except ParserError as e:
                raise e

            except Exception as e:
                raise ConnectionLineError(str(e))

        try:
            if self.__nodes is None:
                raise NodesNotFoundError

            splitted_line = line.strip().split("[")
            if len(splitted_line) != 1 and len(splitted_line) != 2:
                raise ConnectionLineError(
                    "Invalid syntax. Found too many '['"
                )

            mandatory = splitted_line[0]
            splitted_mandatory = mandatory.strip().split(': ')
            if len(splitted_mandatory) != 2:
                raise ConnectionLineError(
                    "Line header missing or duplicated."
                )

            if splitted_mandatory[0] != "connection":
                raise ConnectionLineError("Wrong line header.")

            hub_ids = splitted_mandatory[1]
            splitted_hub_ids = hub_ids.strip().split("-")

            max_link_capacity = (
                process_metadata(splitted_line[1]) if len(splitted_line) == 2
                else 1
            )

            linked = [False, False]

            for node in self.__nodes:
                if node.id == splitted_hub_ids[0]:
                    for connection in node.connections:
                        if connection.node_id == splitted_hub_ids[1]:
                            raise DuplicatedConnectionError(
                                splitted_hub_ids[0],
                                splitted_hub_ids[1]
                            )
                    node.connections.append(NodeConnection(
                        node_id=splitted_hub_ids[1],
                        max_link_capacity=max_link_capacity
                    ))
                    linked[0] = True
                elif node.id == splitted_hub_ids[1]:
                    for connection in node.connections:
                        if connection.node_id == splitted_hub_ids[0]:
                            raise DuplicatedConnectionError(
                                splitted_hub_ids[0],
                                splitted_hub_ids[1]
                            )
                    node.connections.append(NodeConnection(
                        node_id=splitted_hub_ids[0],
                        max_link_capacity=max_link_capacity
                    ))
                    linked[1] = True

            if linked[0] is False:
                raise HubNotFoundError(splitted_hub_ids[0])
            if linked[1] is False:
                raise HubNotFoundError(splitted_hub_ids[1])

        except ParserError as e:
            raise e

        except Exception as e:
            raise ConnectionLineError(str(e))

    def __process_line(self, line: str, index: int) -> None:
        """
        Process an input line

        Args:
            line (str): the line to process
            index (int): the index of the line to process
        """

        if line.startswith("#"):
            return
        elif index == 0:
            self.__process_first_line(line)
        elif (
            line.startswith("hub:")
            or line.startswith("start_hub:")
            or line.startswith("end_hub:")
        ):
            self.__process_hub_line(line)
        else:
            raise UnknownLineError(line)

    def generate_map_config(self) -> None:
        """Parse the input and generate the map configuration"""

        if self.__raw_input is None:
            raise RawInputNotFoundError

        connection_lines: list[dict[str, str | int]] = []
        lines = self.__raw_input.splitlines()
        index = 0
        line_count = 0

        try:
            for line in lines:
                line_count += 1
                line = line.strip()
                if line.startswith("#") or len(line) == 0:
                    continue
                elif line.startswith("connection:"):
                    connection_lines.append({
                        "line_count": line_count,
                        "line": line
                    })
                    index += 1
                else:
                    self.__process_line(line, index)
                    index += 1
        except Exception as e:
            raise ParserError(
                f"Error at line {line_count}:\n{str(e)}"
            )

        start = list(filter(
            lambda node: node.situation == NodeSituation.START,
            self.__nodes
        ))
        if len(start) == 0:
            raise ParserError("Start hub missing.")

        end = list(filter(
            lambda node: node.situation == NodeSituation.END,
            self.__nodes
        ))
        if len(end) == 0:
            raise ParserError("End hub missing.")

        for connection_line in connection_lines:
            try:
                self.__process_connection_line(str(connection_line["line"]))
            except Exception as e:
                raise ParserError(
                    f"Error at line "
                    f"{connection_line["line_count"]}:\n{str(e)}"
                )

        if self.__nb_drones is None:
            raise NbDronesNotFoundError
        if self.__nodes is None:
            raise NodesNotFoundError

        self.__map_config = MapConfig(
            drones_count=self.__nb_drones,
            nodes=self.__nodes
        )

    def get_map_config(self) -> MapConfig | None:
        """Get the map configuration"""

        return self.__map_config
