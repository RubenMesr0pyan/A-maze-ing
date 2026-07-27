#!/usr/bin/env python3
"""A-Maze-ing: command-line entry point.

Usage:
    python3 a_maze_ing.py config.txt
"""

import sys

from pydantic import ValidationError

from config import parse_config
from maze_generator import Maze
from display2 import run_interactive


def main() -> int:
    """Parse arguments, generate a maze, write it, and launch the display.

    Returns:
        Process exit code (0 on success, 1 on any handled error).
    """
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>", file=sys.stderr)
        return 1

    config_path = sys.argv[1]

    try:
        config = parse_config(config_path)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except ValidationError as exc:
        print(
            f"Error: invalid configuration in {config_path}:",
            file=sys.stderr,
        )
        print(exc, file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    algo = "backtracker"

    try:
        maze = Maze(config)
        maze.generate(algo)
        maze.save_output()
    except Exception as exc:  # noqa: BLE001 - must never crash per subject
        print(f"Error while generating the maze: {exc}", file=sys.stderr)
        return 1

    print(f"Maze written to {config.output_file}")

    try:
        run_interactive(maze, algo)
    except Exception as exc:  # noqa: BLE001 - display must not crash either
        print(f"Error in the display: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
