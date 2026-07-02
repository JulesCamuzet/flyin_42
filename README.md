*This project has been created as part of the 42 curriculum by jcamuzet.*

# Fly-in 🚁

> Design an efficient drone routing system that navigates multiple drones through connected zones while minimizing simulation turns and handling movement constraints.

---

## Description

**Fly-in** is a drone routing simulation written in Python. Given a network of connected zones (a graph), the program routes a fleet of drones from a central start hub to a target end hub in as few simulation turns as possible.

The simulation respects a strict set of movement constraints:

- Zone **capacity limits** (`max_drones`) — how many drones can occupy a zone at once.
- Connection **capacity limits** (`max_link_capacity`) — how many drones can traverse a connection simultaneously.
- Zone **types** that affect movement cost: `normal` (1 turn), `restricted` (2 turns), `priority` (1 turn, preferred), `blocked` (inaccessible).
- Drones move **simultaneously** each turn; only valid, non-conflicting movements are scheduled.

The program outputs a step-by-step log of drone movements to both the terminal and an `output.txt` file, and optionally launches a **graphical visualizer** built with Pygame.

---

## Instructions

### Requirements

- Python 3.10 or later
- Dependencies: `pygame` (for the graphical visualizer)

### Installation

```bash
make install
```

### Running the simulation

```bash
make run INPUT="path/to/map.txt" FLAGS="--gui"
# or directly:
venv/bin/python fly_in.py path/to/map.txt
```

To launch the graphical visualizer alongside the simulation:

```bash
make run INPUT="path/to/map.txt" FLAGS="--gui"
# or directly:
venv/bin/python fly_in.py path/to/map.txt --gui
```

### Other Makefile targets

```bash
make lint      # Run flake8 and mypy static checks
make debug     # Run in debug mode with pdb
make clean     # Remove __pycache__, .mypy_cache, etc.
```

### Input file format

```
nb_drones: 5

start_hub: hub 0 0 [color=green]
end_hub: goal 10 10 [color=yellow]
hub: roof1 3 4 [zone=restricted color=red]
hub: corridorA 4 3 [zone=priority color=green max_drones=2]
hub: obstacleX 5 5 [zone=blocked color=gray]

connection: hub-roof1
connection: hub-corridorA
connection: corridorA-goal [max_link_capacity=2]
```

### Output format

Each line of the output represents one simulation turn, listing all drone movements as `D<ID>-<zone>`:

```
D0-roof1 D1-corridorA
D0-goal D1-goal
```

Drones that do not move are omitted. Drones that reach the end zone are no longer tracked.

---

## Algorithm explanation

### Pathfinding — BFS with priority scoring

The core algorithm is a **Breadth-First Search (BFS)** that explores all possible paths from start to end. Key implementation details:

1. **BFS** explores the graph and collects all valid paths, sorted by length (in turns). Blocked zones are skipped. Restricted zones insert an intermediate `-t` transit node, making them cost 2 turns.

2. **Priority selection** — among paths of equal length, the algorithm prefers paths passing through `priority`-type zones. This is handled by `find_shortest_path_with_priority`, which scores each path of minimum length by the count of priority nodes it crosses.

3. **Drone staggering** — once the optimal path is selected, each drone is assigned a copy of that path with a staggered start (drone `i` waits `i` turns at the start hub before moving). This prevents zone capacity conflicts on the shared path for maps with a single route.

The algorithm runs once and caches the result — no recalculation per turn. Complexity is O(V + E) for the BFS traversal, where V is the number of nodes and E is the number of edges.


### Zone and connection capacity

The parser captures `max_drones` and `max_link_capacity` metadata. These values are stored in `Node` and `NodeConnection` objects and made available to any scheduling logic.

---

## Visual Representation

### Graphical interface (Pygame)

Launched with the `--gui` flag, the visualizer provides an animated, interactive view of the simulation:

- **Nodes** are drawn as colored circles (respecting the `color` metadata from the map file).
- **Connections** are rendered as grey lines between nodes.
- **Drones** are shown as white outlined circles that animate smoothly between nodes using linear interpolation.
- The current **turn counter** is displayed in the top-left corner.

**Controls:**

| Key | Action |
|-----|--------|
| `→` | Advance to next turn (animated) |
| `←` | Go back to previous turn (animated) |
| `R` | Reset to turn 0 |
| Close window | Quit |

The visualizer enhances understanding by letting users step through the simulation turn by turn, observing how drones spread across the network and respect zone constraints.

---

## Project Structure

```
.
├── fly_in.py              # Entry point
├── Parsing/
│   ├── Parser.py          # Input file parser
│   └── Errors.py          # Parser-specific exceptions
├── Process/
│   ├── MapConfig.py       # Graph data model (Node, Drone, MapConfig)
│   └── Pathfinder.py      # BFS pathfinding and output formatting
├── Graphics/
│   ├── Visualizer.py      # Pygame graphical visualizer
│   └── Errors.py          # Visualizer-specific exceptions
├── Makefile
└── README.md
```

---

## Resources

### References

- [Pygame documentation](https://www.pygame.org/docs/)
- [PEP 257 — Docstring conventions](https://peps.python.org/pep-0257/)

### AI usage

Claude (Anthropic) was used during this project for the following tasks:

- **README generation** — the present file was drafted with AI assistance based on the project subject and source code, then reviewed and validated manually.