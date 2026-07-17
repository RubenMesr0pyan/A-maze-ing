import sys
import os
import argparse
from typing import NoReturn
from config import parse_config
from maze_generator import Maze

def fatal_error(message: str) -> NoReturn:
    print(f"Error: {message}", file=sys.stderr)
    sys.exit(1)

def apply_42_pattern(maze):
    if maze.cols < 7 or maze.rows < 7:
        return 

    cx, cy = maze.cols // 2, maze.rows // 2
    pattern = [
        [0, 1, 0, 1, 1],
        [0, 0, 0, 1, 0],
        [1, 1, 0, 0, 0],
        [0, 0, 0, 1, 0],
        [0, 1, 0, 1, 0]
    ]
    for dy, row in enumerate(pattern):
        for dx, cell in enumerate(row):
            ny, nx = cy + dy - 2, cx + dx - 2
            if 0 <= ny < maze.rows and 0 <= nx < maze.cols:
                maze.grid[ny][nx] = cell 
    
    maze.grid[maze.entry_pos[1]][maze.entry_pos[0]] = 0
    maze.grid[maze.exit_pos[1]][maze.exit_pos[0]] = 0

def render_maze(maze, show_path=False, path=None):
    """Отрисовка лабиринта."""
    path_set = set(path) if path else set()
    for y in range(maze.rows):
        line = ""
        for x in range(maze.cols):
            if show_path and (x, y) in path_set: 
                line += "."
            elif (x, y) == maze.entry_pos: line += "S"
            elif (x, y) == maze.exit_pos: line += "E"
            else: line += "█" if maze.grid[y][x] == 1 else " "
        print(line)

def main() -> None:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("config_file", type=str)
    args, unknown = parser.parse_known_args()
    if unknown: fatal_error(f"Unexpected arguments: {unknown}")

    try:
        config = parse_config(args.config_file)
        maze = Maze(config)
        current_algo = "prim"  
        maze.generate(current_algo)
        apply_42_pattern(maze)
    except Exception as e:
        fatal_error(str(e))

    show_path = False
    while True:
        # os.system('cls' if os.name == 'nt' else 'clear')
        render_maze(maze, show_path, maze.solve(maze.entry_pos, maze.exit_pos) if show_path else None)
        
        print(f"\n=== A-Maze-ing ===")
        print(f"Current Algorithm: {current_algo}")
        print("1. Re-generate a new maze")
        print("2. Show / Hide the shortest path")
        print("3. Switch Algorithm (Prim <-> Backtracker)")
        print("4. Quit")
        
        choice = input("Choice (1-4): ").strip()
        
        if choice == '1':
            maze.generate(current_algo)
            apply_42_pattern(maze)
        elif choice == '2':
            show_path = not show_path
        elif choice == '3':
            current_algo = "backtracker" if current_algo == "prim" else "prim"
            maze.generate(current_algo)
            apply_42_pattern(maze)
            print(f"Algorithm switched to {current_algo}")
        elif choice == '4':
            print("Goodbye!")
            break

if __name__ == "__main__":
    main()