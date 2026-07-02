import pygame

from Process import MapConfig
from Graphics.Errors import (
    VisualizerError,
    ScreenNotFound,
    ClockNotFound,
    VirtualPosNotFound,
    NodeNotFound,
    PathNotFound,
    FailedToComputeCoords
)


WIDTH = 1280
HEIGHT = 720
BACKGROUND = "lightblue"
LINES = "darkgrey"
DRONE = "white"
ANIMATION_SPEED = 0.04


class Visualizer:
    """
    Allow to start a visualization of the program's output.
    """
    def __init__(
        self,
        nodes_dict: dict[str, MapConfig.Node],
        drones_paths: dict[str, list[str]],
        capacity_info: bool
    ) -> None:
        """
        Visualizer contructor.
        """

        self.nodes_dict = nodes_dict
        self.screen: pygame.Surface | None = None
        self.clock: pygame.time.Clock | None = None
        self.running = False
        self.box_size = (0, 0)
        self.virtual_node_positions: dict[str, tuple[int, int]] = {}
        self.current_turn = 0
        self.max_turn = 0
        self.drones_paths = drones_paths
        self.transition: float | None = None
        self.capacity_info = capacity_info

    def init(self) -> None:
        """
        Init the visualizer.
        """

        try:
            pygame.init()
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
            self.clock = pygame.time.Clock()
            nodes = list(self.nodes_dict.values())
            min_x = min(nodes, key=lambda n: n.position[0]).position[0]
            min_y = min(nodes, key=lambda n: n.position[1]).position[1]
            max_x = max(nodes, key=lambda n: n.position[0]).position[0]
            max_y = max(nodes, key=lambda n: n.position[1]).position[1]
            for node in nodes:
                (x, y) = node.position
                self.virtual_node_positions[node.id] = (x - min_x, y - min_y)
            box_width = round(WIDTH / (max_x - min_x + 1))
            box_height = round(HEIGHT / (max_y - min_y + 1))
            self.box_size = (box_width, box_height)
            for path in list(self.drones_paths.values()):
                if len(path) > self.max_turn:
                    self.max_turn = len(path) - 1

        except VisualizerError as e:
            raise e

        except Exception as e:
            raise VisualizerError(str(e))

    def __get_node_center(
        self, node: MapConfig.Node
    ) -> tuple[int, int]:
        """
        Get the node center.

        Args:
            node (MapConfig.Node): The node

        Returns:
            position (tuple[int, int]): The position
        """

        pos = self.virtual_node_positions.get(node.id)
        if pos is None:
            raise VirtualPosNotFound(node.id)
        (x, y) = pos
        (box_width, box_height) = self.box_size
        x_center = round(x * box_width
                         + box_width / 2)
        y_center = round(y * box_height
                         + box_height / 2)
        return (x_center, y_center)

    def __get_node_transition_center(
        self,
        node_start: MapConfig.Node,
        node_end: MapConfig.Node
    ) -> tuple[int, int]:
        """
        Get the center of a transition between two nodes

        Args:
            node_start (MapConfig.Node): The start node
            node_end (MapConfig.Node): The end node

        Returns:
            position (tuple[int, int]): The position
        """

        center_start = self.__get_node_center(node_start)
        center_end = self.__get_node_center(node_end)

        x = round((center_start[0] + center_end[0]) / 2)
        y = round((center_start[1] + center_end[1]) / 2)

        return (x, y)

    def __get_connection_drones_count(self, node_id: str) -> int:
        """
        Get the current drones count on a connection.

        Args:
            - node_id (str): the id of the connection.

        Returns:
            - count (int): the drones count
        """

        count = 0
        for drone_id in self.drones_paths.keys():
            path = self.drones_paths[drone_id]
            if (self.current_turn < len(path)
                    and path[self.current_turn].endswith('-t')):
                cleaned_id = path[self.current_turn].split("-t")[0]
                if cleaned_id == node_id:
                    count += 1
        return count

    def __draw_connections(self) -> None:
        """
        Draw the connections on the window
        """

        try:
            if self.screen is None:
                raise ScreenNotFound()

            drew_connections = set()
            for node in list(self.nodes_dict.values()):
                for connection in node.connections:
                    if ((connection.node_id, node.id) in drew_connections
                            or (node.id, connection.node_id)
                            in drew_connections):
                        continue
                    drew_connections.add((node.id, connection.node_id))
                    connected_node = self.nodes_dict.get(connection.node_id)
                    if connected_node is None:
                        raise NodeNotFound(connection.node_id)

                    pygame.draw.line(
                        self.screen,
                        LINES,
                        self.__get_node_center(node),
                        self.__get_node_center(connected_node),
                        1
                    )
                    if self.capacity_info is True:
                        bigfont = pygame.font.SysFont("arial", 10)
                        label_str = (
                            f"{self.__get_connection_drones_count(
                                connected_node.id
                            )} "
                            f"/ {connection.max_link_capacity}"
                        )
                        text = bigfont.render(label_str, True, "red")
                        (x, y) = self.__get_transition_position(
                            0.5,
                            self.__get_node_center(node),
                            self.__get_node_center(connected_node)
                        )
                        self.screen.blit(
                            text,
                            text.get_rect(center=(
                                x,
                                y + self.box_size[1] / 5
                            ))
                        )

        except VisualizerError as e:
            raise e

        except Exception as e:
            raise VisualizerError(str(e))

    def __get_node_drones_count(self, node_id: str) -> int:
        """
        Get the current drones count on a node.

        Args:
            - node_id (str): the id of the node

        Returns:
            - count (int): the drones count
        """

        count = 0
        for drone_id in self.drones_paths.keys():
            path = self.drones_paths[drone_id]
            if (self.current_turn < len(path)
                    and path[self.current_turn] == node_id):
                count += 1
        return count

    def __draw_nodes(self) -> None:
        """
        Draw the nodes on the window
        """

        try:
            if self.screen is None:
                raise ScreenNotFound()

            for node in list(self.nodes_dict.values()):
                (x_center, y_center) = self.__get_node_center(node)
                (box_width, box_height) = self.box_size
                radius = (box_width / 3
                          if box_width < box_height
                          else box_height / 3)
                pygame.draw.circle(
                    self.screen,
                    ("black" if node.color is None
                     else "fuchsia" if node.color == "rainbow"
                     else node.color),
                    (x_center, y_center),
                    radius
                )
                if self.capacity_info is True:
                    bigfont = pygame.font.SysFont("arial", 10)
                    label_str = (
                        f"{self.__get_node_drones_count(node.id)} "
                        f"/ {"∞" if node.max_drones
                             is None else node.max_drones}"
                    )
                    text = bigfont.render(label_str, True, "black")
                    self.screen.blit(
                        text,
                        text.get_rect(center=(
                            x_center,
                            y_center + self.box_size[1] / 4
                        ))
                    )

        except VisualizerError as e:
            raise e

        except Exception as e:
            raise VisualizerError(str(e))

    def __get_transition_position(
        self,
        factor: float,
        start_position: tuple[int, int],
        end_position: tuple[int, int]
    ) -> tuple[int, int]:
        """
        Get the transition position of a drone

        Args:
            factor (float): the factor of the transition
            start_node_id (str): the id of the starting node
            end_node_id (str): the id of the destination node

        Returns:
            The position (x, y)
        """

        (x_start, y_start) = start_position
        (x_end, y_end) = end_position

        x_factor = 1 if x_start < x_end else -1
        y_factor = 1 if y_start < y_end else -1

        x = x_start + (int(abs(x_start - x_end) * abs(factor))) * x_factor
        y = y_start + (int(abs(y_start - y_end) * abs(factor))) * y_factor

        return (x, y)

    def __get_coords_from_path_id(
        self,
        path: list[str],
        index: int
    ) -> tuple[int, int]:
        """   """  # TODO

        try:
            node_id = path[index]
            trans_between = False
            if node_id.endswith("-t"):
                trans_between = True
                node_id = node_id.split("-t")[0]

            node = self.nodes_dict[node_id]
            if node is None:
                raise NodeNotFound(node_id)

            if trans_between is False:
                coords = self.__get_node_center(node)
            else:
                prev_node_id = path[index - 1]
                prev_node = self.nodes_dict[prev_node_id]
                if prev_node is None:
                    raise NodeNotFound(prev_node_id)
                coords = self.__get_node_transition_center(
                    prev_node,
                    node
                )

            return coords

        except VisualizerError as e:
            raise e

        except Exception as e:
            raise VisualizerError(str(e))

    def __get_drone_coords(
        self,
        drone_id: str
    ) -> tuple[int, int]:
        try:
            if self.transition is None:
                next_turn = 0
            elif self.transition < 0:
                next_turn = self.current_turn - 1
            else:
                next_turn = self.current_turn + 1

            path = self.drones_paths.get(drone_id)
            if path is None:
                raise PathNotFound()

            coords: tuple[int, int] | None = None

            turn_index = (
                0 if self.current_turn < 0
                else len(path) - 1 if self.current_turn >= len(path)
                else self.current_turn
            )

            if (
                self.transition is None
                or next_turn < 0
                or next_turn >= len(path)
                or self.current_turn >= len(path)
            ):
                coords = self.__get_coords_from_path_id(
                    path, turn_index
                )
            else:
                start_pos = self.__get_coords_from_path_id(
                    path, turn_index
                )
                if self.transition < 0:
                    next_node_index = self.current_turn - 1
                else:
                    next_node_index = self.current_turn + 1

                if next_node_index < 0:
                    next_node_index = 0
                elif next_node_index >= len(path):
                    next_node_index = len(path) - 1

                end_pos = self.__get_coords_from_path_id(
                    path, next_node_index
                )
                coords = self.__get_transition_position(
                    self.transition,
                    start_pos,
                    end_pos
                )

            return coords

        except VisualizerError as e:
            raise e

        except Exception as e:
            raise VisualizerError(str(e))

    def __draw_drones(self) -> None:
        """
        Draw the drones on the window
        """

        try:
            for drone_id in self.drones_paths.keys():
                coords = self.__get_drone_coords(drone_id)

                if self.screen is None:
                    raise ScreenNotFound()

                (box_width, box_height) = self.box_size
                radius = (box_width / 3
                          if box_width < box_height
                          else box_height / 3) * 0.5

                if coords is None:
                    raise FailedToComputeCoords()

                pygame.draw.circle(
                    self.screen,
                    DRONE,
                    coords,
                    radius,
                    10
                )

            if self.transition is None:
                pass
            elif self.transition <= -1:
                self.transition = None
                self.current_turn -= 1
            elif self.transition >= 1:
                self.transition = None
                self.current_turn += 1
            elif self.transition < 0:
                self.transition -= ANIMATION_SPEED
            elif self.transition > 0:
                self.transition += ANIMATION_SPEED

        except VisualizerError as e:
            raise e

        except Exception as e:
            raise VisualizerError(str(e))

    def __write_turn(self, font: pygame.font.Font) -> None:
        """
        Write the turn count at the bottom right of the window.

        Args:
            font (pygame.font.Font): The pygame font
        """

        try:
            if self.screen is None:
                raise ScreenNotFound()
            if self.clock is None:
                raise ClockNotFound()

            text = f"Turn {self.current_turn} / {self.max_turn}"
            text_surface = font.render(text, False, (0, 0, 0))
            self.screen.blit(text_surface, (1, 1))

        except VisualizerError as e:
            raise e

        except Exception as e:
            raise VisualizerError(str(e))

    def __loop(self) -> None:
        """
        The visualizer graphic loop
        """

        try:
            if self.screen is None:
                raise ScreenNotFound()
            if self.clock is None:
                raise ClockNotFound()

            pygame.font.init()
            font = pygame.font.SysFont('Comic Sans MS', 30)

            while self.running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                    elif event.type == pygame.KEYDOWN:
                        if (event.key == pygame.K_RIGHT
                                and self.transition is None
                                and self.current_turn < self.max_turn):
                            self.transition = ANIMATION_SPEED
                        elif (event.key == pygame.K_LEFT
                                and self.transition is None
                                and self.current_turn > 0):
                            self.transition = -ANIMATION_SPEED
                        elif (event.key == pygame.K_r
                              and self.transition is None):
                            self.current_turn = 0

                self.screen.fill(BACKGROUND)
                self.__draw_connections()
                self.__draw_nodes()
                self.__draw_drones()
                self.__write_turn(font)
                pygame.display.flip()
                self.clock.tick(60)

        except VisualizerError as e:
            raise e

        except Exception as e:
            raise VisualizerError(str(e))

    def start(self) -> None:
        """
        Start the visualizer
        """

        if self.running is False:
            self.running = True
            self.__loop()

    def stop(self) -> None:
        """
        Stop the visualizer
        """

        if self.running is True:
            self.running = False
