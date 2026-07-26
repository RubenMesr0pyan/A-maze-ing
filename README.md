*This project has been created as part of the 42 curriculum by rmesropy and gogalsty.*

# A-Maze-ing

## Description
A-Maze-ing is a Python-based application that generates, visualizes, and solves 2D mazes using advanced algorithmic approaches. It supports both Prim's algorithm and the Recursive Backtracker algorithm to create perfect mazes, incorporates a distinctive center pattern, and features an interactive terminal interface alongside robust file output generation[cite: 1, 3, 5].

## Features
- **Multiple Generation Algorithms**: Switch dynamically between Prim's algorithm and Recursive Backtracker[cite: 1, 5].
- **Pathfinding**: Computes the shortest path using Breadth-First Search (BFS)[cite: 1, 5].
- **Custom Pattern Injection**: Embeds a visible "42" pattern into the center of the grid[cite: 1].
- **Configuration Validation**: Uses Pydantic for strict schema validation of maze parameters[cite: 2].
- **Interactive CLI**: Real-time terminal menu to toggle paths, regenerate grids, and switch algorithms[cite: 1].

## Installation & Setup

To install the project locally in editable mode, run[cite: 1]:

```bash
pip install --editable .

```

Alternatively, use the provided Makefile commands.

## Usage

You can run the project using the Makefile or directly via Python:

```bash
make run

```

Or:

```bash
python3 a_maze_ing.py config.txt

```

## Makefile Targets

* `make` or `make all`: Installs the package in editable mode.


* `make run`: Executes the program using `config.txt`.


* `make lint`: Runs static code analysis checks (`flake8` and `mypy`).


* `make clean`: Removes temporary cache and build artifacts.


* `make fclean`: Cleans artifacts, removes output files, and uninstalls the package.


* `make re`: Performs a full clean and rebuild.



```

```