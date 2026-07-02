class VisualizerError(Exception):
    """
    Error relative to the visualizer.
    """

    def __init__(self, msg: str):
        """VisualizerError constructor"""

        super().__init__(msg)


class InitFailed(VisualizerError):
    """
    InitFailed error
    """

    def __init__(self) -> None:
        """InitFailed constructor"""

        super().__init__(
            "The visualizer init has failed."
        )


class ScreenNotFound(VisualizerError):
    """
    ScreenNotFound error
    """

    def __init__(self) -> None:
        """ScreenNotFound constructor"""

        super().__init__(
            "The pygame screen has not been found."
        )


class ClockNotFound(VisualizerError):
    """
    ClockNotFound error
    """

    def __init__(self) -> None:
        """ClockNotFound constructor"""

        super().__init__(
            "The pygame clock has not been found."
        )


class VirtualPosNotFound(VisualizerError):
    """
    VirtualPosNotFound error
    """

    def __init__(self, id: str) -> None:
        """VirtualPosNotFound constructor"""

        super().__init__(
            f"The {id} node virtual position has not been found."
        )


class NodeNotFound(VisualizerError):
    """
    NodeNotFound error
    """

    def __init__(self, node_id: str) -> None:
        super().__init__(
            f"The {node_id} node has not been found in the node dictionnary."
        )


class PathNotFound(VisualizerError):
    """
    PathNotFound error
    """

    def __init__(self) -> None:
        super().__init__(
            "A drone path has not been found in the dictionnary."
        )


class FailedToComputeCoords(VisualizerError):
    """
    FailedToComputeCoords error
    """

    def __init__(self) -> None:
        super().__init__(
            "The program failed to compute a drone's coordinates."
        )
