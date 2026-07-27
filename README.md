*This project has been created as part of the 42 curriculum by rmesropy and gogalsty.*

# A-Maze-ing

## Description
A-Maze-ing is a Python-based application that generates, visualizes, and solves 2D mazes using advanced algorithmic approaches. The core goal of the project is to build a robust, modular, and configurable maze generator and solver that applies graph theory principles to pathfinding and procedural generation. 

The application supports multiple generation algorithms (Prim's algorithm and the Recursive Backtracker), embeds a distinctive "42" pattern into the center of the grid, incorporates strict schema validation via Pydantic, and features an interactive terminal interface alongside robust file output generation.

---

## Features & Advanced Implementation
- **Multiple Generation Algorithms**: Switch dynamically between Prim's algorithm and Recursive Backtracker.
- **Pathfinding**: Computes optimal paths using Breadth-First Search (BFS).
- **Custom Pattern Injection**: Embeds a visible "42" pattern into the center of the grid.
- **Configuration Validation**: Uses Pydantic for strict schema validation of maze parameters and coordinates.
- **Interactive CLI**: Real-time terminal menu to toggle paths, regenerate grids, and switch algorithms.

---

## Maze Generation Algorithms & Technical Choices

### Chosen Algorithms
Our project implements two primary maze generation algorithms:
1. **Randomized Prim's Algorithm**: Works by starting with a grid full of walls and iteratively expanding passages by choosing random neighboring walls. It results in a labyrinth with a low branching factor and many dead ends, creating a classic, highly winding maze structure.
2. **Recursive Backtracker (DFS)**: Explores paths by moving forward through unvisited cells and backtracking when stuck. It yields mazes characterized by long, winding corridors with fewer branches.

### Why We Chose These Algorithms
We chose Prim's algorithm because its maze topology provides an engaging challenge for pathfinding agents, featuring organic, branching paths that look visually striking. We paired it with the Recursive Backtracker to offer users a contrasting structural aesthetic (longer corridors versus dense branching), highlighting how different graph-traversal philosophies affect procedural level generation.

---

## Configuration File Structure & Format
The application reads maze parameters from a structured configuration file (e.g., `config.txt`). Below is the complete structure and format supported by our Pydantic validation schema:

```ini
[maze]
width = 41
height = 31
entry = 0,0
exit = 40,30
seed = 42                 # Optional pseudo-random seed
```

### Configuration Parameters:
- **`width`**: Integer representing the horizontal cell count (must be odd/properly aligned for pattern integration).
- **`height`**: Integer representing the vertical cell count.
- **`algorithm`**: The generator type (`prim` or `recursive_backtracker`).
- **`entry`**: Coordinates `(x, y)` for the maze starting point.
- **`exit`**: Coordinates `(x, y)` for the maze finish line.
- **`seed`**: Optional integer for reproducible random generation.

---

## Code Reusability
Our codebase is architected following modular design principles, making several core components fully reusable for other grid-based or graph-processing projects:
- **`Grid` & Matrix Handlers**: The underlying 2D grid representation and coordinate management logic can be directly reused for board games, cellular automata, or grid-based pathfinding simulations.
- **Pydantic Validation Modules**: The configuration parsing and strict coordinate/bound validation mixins can be adapted for any CLI tool requiring robust file input verification.
- **BFS Solver Module**: The standalone pathfinding engine operates independently of the maze generator, making it plug-and-play for any graph or grid routing problem.

---

## Team & Project Management

### Team Roles & Contributions
- **rmesropy**: Focused on core algorithmic generation (Prim's & Recursive Backtracker), graph traversal (BFS), configuration validation schema (Pydantic), and Makefile tooling.
- **gogalsty**: Focused on the interactive terminal interface, custom "42" pattern injection logic, visualization formatting, and documentation/testing.

### Anticipated Planning & Evolution
- **Phase 1 (Days 1–3)**: Researching maze generation algorithms, designing core data structures for grid representation, and setting up repository skeleton.
- **Phase 2 (Days 4–7)**: Implementing Prim's generator and BFS solver, followed by integration of Pydantic configuration validation.
- **Phase 3 (Days 8–10)**: Implementing the Recursive Backtracker algorithm, custom "42" pattern stamping, and the interactive terminal UI.
- **Phase 4 (Days 11–12)**: Refinement, static analysis compliance (`flake8`, `mypy`), edge-case debugging, and README finalization.

### What Worked Well & What Could Be Improved
- **What worked well**: Division of labor played to our strengths. Pydantic integration made debugging configuration errors seamless, preventing runtime crashes from malformed files.
- **What could be improved**: Early visualization in the terminal was tricky before locking down consistent cell aspect ratios; future iterations could include graphical export options (such as PNG/SVG).

### Specific Tools Used
- **Python 3.10+**: Core programming language.
- **Pydantic**: Data validation and settings management.
- **Flake8 & MyPy**: Static type checking and PEP 8 style linting.
- **Git / GitHub**: Version control and collaborative workflow.
- **Make**: Build automation and task runner.

---

## Installation & Setup

To install the project locally in editable mode, run:

```bash
pip install --editable .
```

Alternatively, use the provided Makefile commands.

---

## Usage

You can run the project using the Makefile or directly via Python:

```bash
make run
```

Or:

```bash
python3 a_maze_ing.py config.txt
```

---

## Makefile Targets

* `make` or `make all`: Installs the package in editable mode.
* `make run`: Executes the program using `config.txt`.
* `make lint`: Runs static code analysis checks (`flake8` and `mypy`).
* `make clean`: Removes temporary cache and build artifacts.
* `make fclean`: Cleans artifacts, removes output files, and uninstalls the package.
* `make re`: Performs a full clean and rebuild.

---

## Resources & AI Usage

### Classic References
- [Python Documentation: Data Structures & Algorithms](https://docs.python.org/3/)
- [Blobby's Guide to Generating Mazes (Jamis Buck)](https://journal.stuffwithstuff.com/2011/12/09/maze-generation-algorithms/)
- [Graph Theory and Breadth-First Search - GeeksforGeeks](https://www.geeksforgeeks.org/breadth-first-search-or-bfs-for-graph/)

### AI Usage Disclosure
In accordance with 42 policy, Artificial Intelligence (AI) tools were utilized during the development of this project for specific tasks:
- **Debugging & Syntax Review**: Assisting with identifying and fixing complex Python typing annotations (`mypy`), Pydantic model validators, and PEP 8 style infractions (`flake8`).
- **Documentation Structuring**: Helping outline and format the comprehensive README sections required by the 42 curriculum guidelines.
- *All core algorithmic logic, architecture decisions, and code implementation were written, tested, and verified by the team members.*