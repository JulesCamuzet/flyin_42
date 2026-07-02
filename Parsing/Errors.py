from typing import Optional


class ParserError(Exception):
    """Parser error"""

    def __init__(
        self,
        msg: str
    ) -> None:
        """Parser error constructor"""

        super().__init__(msg)


class ReadfileError(ParserError):
    """ReadfileError"""

    def __init__(self) -> None:
        """Readfile error constructor"""

        super().__init__("An error occured while reading the file.")


class RawInputNotFoundError(ParserError):
    """RawInputNotFoundError"""

    def __init__(self) -> None:
        """RawInputNotFound constructor"""

        super().__init__("The input has not been found.")


class NodesNotFoundError(ParserError):
    """NodesNotFoundError"""

    def __init__(self) -> None:
        """NodesNotFound constructor"""

        super().__init__("The nodes has not been found.")


class NbDronesNotFoundError(ParserError):
    """NbDronesNotFoundError"""

    def __init__(self) -> None:
        """NbDronesNotFound constructor"""

        super().__init__(
            "The number of drones has not been found."
        )


class DuplicatedConnectionError(ParserError):
    """DuplicatedConnectionError error"""

    def __init__(self, hub1: str, hub2: str) -> None:
        """DuplicatedConnectionError contructor"""

        super().__init__(
            f"Error: duplicated connection found.\n"
            f"Hub 1: {hub1}\n"
            f"Hub 2: {hub2}"
        )


class DronesNumberLineError(ParserError):
    """DronesNumberLineError"""

    def __init__(self) -> None:
        """DronesNumberLineError constructor"""

        super().__init__(
            "An error has occured while parsing the drones number line."
            "It should be the first line and respect the following format: "
            "nb_drones: <positive_integer>"
        )


class HubLineError(ParserError):
    """HubLineError error"""

    def __init__(self, information: Optional[str] = "") -> None:
        """HubLineError constructor"""

        super().__init__(
            "An error has occured while parsing a hub line.\n"
            "It should respect the following format: \n"
            "<hub / start / end>: "
            "<id> <x (valid int)> <y (valid int)> "
            "<metadata ([key=value ...])>\n"
            "Possible keys for metadata are:\n"
            "- 'color' (str)\n"
            "- 'zone' (normal, blocked, restricted, priority)\n"
            "- 'max_drones' (int))\n"
            "WARNING : hub id can not contains '-' or ' '\n\n"
            f"{
                f'Detailed error informations:\n{information}'
                if information is not None else ""
            }"
        )


class ConnectionLineError(ParserError):
    """ConnectionLineError error"""

    def __init__(self, information: Optional[str] = "") -> None:
        """ConnectionLineError constructor"""

        super().__init__(
            "An error has occured while parsing a connection line.\n"
            "It should respect the following format: \n"
            "connection: <hub_id>-<hub_id> <metadata ([key=value ...])>\n"
            "Metadata are optional."
            "Possible keys for metadata are:\n"
            "- 'max_link_capacity' (int)\n"
            f"{
                f'Detailed error informations:\n{information}'
                if information != "" else ""
            }"
        )


class HubNotFoundError(ParserError):
    """HubNotFoundError error"""

    def __init__(self, hub_id: str):
        """HubNotFoundError constructor"""

        super().__init__(
            f"A connection line contains an unknown hub id: {hub_id}."
        )


class UnknownLineError(ParserError):
    """UnknownLineError error"""

    def __init__(self, line: str) -> None:
        """UnknownLineError constructor"""

        super().__init__(
            f"An invalid line has been found in the input file:\n{line}"
        )
