"""ASCII terminal rendering and interactive menu for A-Maze-ing."""

from typing import Any

# A small rotation of ANSI colour codes for wall rendering.
_WALL_COLOURS = ["\033[97m", "\033[92m", "\033[96m", "\033[95m", "\033[93m"]
_RESET = "\033[0m"
_ENTRY_COLOUR = "\033[95m"
_EXIT_COLOUR = "\033[91m"
_PATH_COLOUR = "\033[94m"
_PATTERN_COLOUR = "\033[90m"


def render(maze: Any, show_path: bool, colour_index: int) -> str:
    """Render the maze as an ASCII string using the fine (doubled) grid.

    Args:
        maze: A generated Maze instance.
        show_path: Whether to overlay the shortest path.
        colour_index: Index into the wall-colour rotation.

    Returns:
        A multi-line string ready to print.
    """
    wall_colour = _WALL_COLOURS[colour_index % len(_WALL_COLOURS)]
    path_cells: set[tuple[int, int]] = set()
    if show_path:
        x, y = maze.config.entry
        path_cells.add((x, y))
        deltas = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
        for direction in maze.solve():
            dx, dy = deltas[direction]
            x, y = x + dx, y + dy
            path_cells.add((x, y))

    lines = []
    for fy in range(maze.rows):
        row_chars = []
        for fx in range(maze.cols):
            if fx % 2 == 1 and fy % 2 == 1:
                cx, cy = fx // 2, fy // 2
                if (cx, cy) == tuple(maze.config.entry):
                    row_chars.append(f"{_ENTRY_COLOUR}S{_RESET}")
                elif (cx, cy) == tuple(maze.config.exit):
                    row_chars.append(f"{_EXIT_COLOUR}X{_RESET}")
                elif (cx, cy) in maze.pattern_cells:
                    row_chars.append(f"{_PATTERN_COLOUR}#{_RESET}")
                elif show_path and (cx, cy) in path_cells:
                    row_chars.append(f"{_PATH_COLOUR}.{_RESET}")
                else:
                    row_chars.append(" ")
            else:
                is_wall = maze.grid[fy][fx] == 1
                if is_wall:
                    row_chars.append(f"{wall_colour}#{_RESET}")
                else:
                    row_chars.append(" ")
        lines.append("".join(row_chars))
    return "\n".join(lines)


def run_interactive(maze: Any, algo: str) -> None:
    """Run the mandatory interactive terminal menu.

    Args:
        maze: A generated Maze instance (already generated once).
        algo: Which generation algorithm to use on regeneration.
    """
    show_path = False
    colour_index = 0

    while True:
        print(render(maze, show_path, colour_index))
        print()
        print("=== A-Maze-ing ===")
        print("1. Re-generate a new maze")
        print("2. Show / Hide the shortest path")
        print("3. Rotate the wall colours")
        print("4. Quit")
        try:
            choice = input("Choice? (1-4): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            return

        if choice == "1":
            maze.generate(algo)
            maze.save_output()
        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            colour_index += 1
        elif choice == "4":
            return
        else:
            print("Please choose a number between 1 and 4.")
