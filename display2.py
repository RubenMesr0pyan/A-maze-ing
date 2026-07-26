"""ASCII terminal rendering and interactive menu for A-Maze-ing."""

from typing import Any

# A small rotation of ANSI colour codes for wall rendering.
_WALL_COLOURS = ["\033[97m", "\033[92m", "\033[96m", "\033[95m", "\033[93m"]
_RESET = "\033[0m"
_ENTRY_COLOUR = "\033[95m"
_EXIT_COLOUR = "\033[91m"
_PATH_COLOUR = "\033[94m"
_PATTERN_COLOUR = "\033[90m"

# Box-drawing character for a wall junction, indexed by a 4-bit mask
# of which segments touch it: bit 0=North, 1=East, 2=South, 3=West.
# A junction with 0 or 1 active segments still needs a glyph (a stub
# end), 2 opposite segments needs a straight line, 2 adjacent needs a
# corner, 3 needs a T-piece, and 4 needs a full cross.
_JUNCTION_CHAR = {
    0b0000: " ",
    0b0001: "\u2575",  # ╵ stub up
    0b0010: "\u2576",  # ╶ stub right
    0b0011: "\u2514",  # └
    0b0100: "\u2577",  # ╷ stub down
    0b0101: "\u2502",  # │
    0b0110: "\u250c",  # ┌
    0b0111: "\u251c",  # ├
    0b1000: "\u2574",  # ╴ stub left
    0b1001: "\u2518",  # ┘
    0b1010: "\u2500",  # ─
    0b1011: "\u2534",  # ┴
    0b1100: "\u2510",  # ┐
    0b1101: "\u2524",  # ┤
    0b1110: "\u252c",  # ┬
    0b1111: "\u253c",  # ┼
}


def _wall(grid: list, x: int, y: int) -> bool:
    """Check whether the fine-grid position (x, y) is a closed wall.

    Out-of-bounds positions count as "no wall segment" (nothing to
    draw past the edge of the grid), not as a wall.

    Args:
        grid: The maze's fine (doubled) grid.
        x: Fine-grid column.
        y: Fine-grid row.

    Returns:
        True if in bounds and the cell holds a wall (1).
    """
    rows, cols = len(grid), len(grid[0])
    if not (0 <= x < cols and 0 <= y < rows):
        return False
    return bool(grid[y][x])


def _junction_glyph(grid: list, jx: int, jy: int) -> str:
    """Pick the box-drawing character for a wall junction.

    Args:
        grid: The maze's fine (doubled) grid.
        jx: Fine-grid column of the junction (even).
        jy: Fine-grid row of the junction (even).

    Returns:
        A single Unicode box-drawing character.
    """
    mask = 0
    if _wall(grid, jx, jy - 1):
        mask |= 0b0001  # North
    if _wall(grid, jx + 1, jy):
        mask |= 0b0010  # East
    if _wall(grid, jx, jy + 1):
        mask |= 0b0100  # South
    if _wall(grid, jx - 1, jy):
        mask |= 0b1000  # West
    return _JUNCTION_CHAR[mask]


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
                if fx % 2 == 0 and fy % 2 == 0:
                    glyph = _junction_glyph(maze.grid, fx, fy)
                elif fx % 2 == 1:
                    # Horizontal segment (a North/South wall).
                    glyph = "\u2500" if maze.grid[fy][fx] == 1 else " "
                else:
                    # Vertical segment (an East/West wall).
                    glyph = "\u2502" if maze.grid[fy][fx] == 1 else " "

                if glyph == " ":
                    row_chars.append(" ")
                else:
                    row_chars.append(f"{wall_colour}{glyph}{_RESET}")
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
    current_algo = algo

    while True:
        print(render(maze, show_path, colour_index))
        print()
        print("=== A-Maze-ing ===")
        print("1. Re-generate a new maze")
        print("2. Show / Hide the shortest path")
        print("3. Rotate the wall colours")
        print(f"4. Switch algorithm (Current: {current_algo})")
        print("5. Quit")
        try:
            choice = input("Choice? (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            return

        if choice == "1":
            maze.generate(current_algo)
            maze.save_output()
        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            colour_index += 1
        elif choice == "4":
            # Переключаем алгоритм между backtracker и prim
            current_algo = "prim" if current_algo == "backtracker" else "backtracker"
            maze.generate(current_algo)
            maze.save_output()
        elif choice == "5":
            return
        else:
            print("Please choose a number between 1 and 5.")