import sys
from Parsing import Parser
from Parsing.Errors import ParserError
from Process.MapConfig import MapConfigError
from Process.Pathfinder import PathfinderError
from Graphics import Visualizer
from Process.Pathfinder import Pathfinder


def main() -> None:
    try:
        if len(sys.argv) < 2:
            raise Exception(
                "You must pass the input file path."
            )
        input_file = sys.argv[len(sys.argv) - 1]
        flags = sys.argv[1:len(sys.argv) - 1] if len(sys.argv) > 2 else None
        gui = True if flags is not None and "--gui" in flags else False
        capacity_info = (True if flags is not None and
                         "--capacity-info" in flags else False)
        parser = Parser.Parser(input_file)
        parser.init()
        parser.generate_map_config()

        map_config = parser.get_map_config()
        if map_config is None:
            raise Exception("The map configuration generation has failed.")

        map_config.init()
        pathfinder = Pathfinder(map_config)
        pathfinder.init()
        pathfinder.find_paths()
        paths = pathfinder.get_paths()
        output = pathfinder.get_output()

        with open("output.txt", "w") as f:
            f.write(output)

        if gui is True:
            visualizer = Visualizer.Visualizer(
                map_config.nodes_dict,
                paths,
                capacity_info=(capacity_info if capacity_info
                               is not None else False)
            )
            visualizer.init()
            visualizer.start()

    except ParserError as e:
        print(
            f"Parsing error:\n{str(e)}"
        )

    except MapConfigError as e:
        print(
            f"Map configuration error:\n{str(e)}"
        )

    except PathfinderError as e:
        print(
            f"Pathfinding error:\n{str(e)}"
        )

    except Exception as e:
        print(
            f"Unexpected unknown error:\n{str(e)}"
        )


if __name__ == "__main__":
    main()
