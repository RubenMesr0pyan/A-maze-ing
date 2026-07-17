"""
Maze generator module.
Handles the creation, storage, and solving of 2D mazes using various algorithms.
"""

import random
from collections import deque
from typing import List, Tuple, Any

class Maze:
    """
    Represents a 2D maze with walls and paths, supporting multiple 
    generation algorithms and pathfinding.
    """
    
    def __init__(self, config: Any) -> None:
        """
        Initializes the maze grid based on the provided configuration.
        
        Args:
            config: The MazeConfig object containing width, height, entry, and exit.
        """
        self.config = config
        # The grid size is 2 * size + 1 to accommodate walls between cells
        self.rows = 2 * config.height + 1
        self.cols = 2 * config.width + 1
        
        # Grid representation: 1 = Wall, 0 = Path
        self.grid = [[1 for _ in range(self.cols)] for _ in range(self.rows)]
        
        # Grid coordinates for entry and exit (calculated later)
        self.entry_pos = (0, 0)
        self.exit_pos = (0, 0)

    def generate(self, algo):
        self.grid = [[1 for _ in range(self.cols)] for _ in range(self.rows)]

        if algo == "prim":
            self._generate_prim()
        elif algo == "backtracker":
            self._generate_backtracker()

        self._set_entry_exit()

    def _generate_prim(self) -> None:
        """
        Generates a perfect maze using Prim's Algorithm.
        Expands the maze organically from a random starting point.
        """
        start_x, start_y = 1, 1
        self.grid[start_y][start_x] = 0
        walls = self._get_walls_around(start_x, start_y)
        
        while walls:
            idx = random.randint(0, len(walls) - 1)
            wx, wy, px, py = walls.pop(idx)
            
            # Calculate the cell on the opposite side of the wall
            nx = wx + (wx - px)
            ny = wy + (wy - py)
            
            # If the cell on the other side is unvisited (is a wall)
            if 0 < nx < self.cols - 1 and 0 < ny < self.rows - 1 and self.grid[ny][nx] == 1:
                self.grid[wy][wx] = 0  # Knock down the wall
                self.grid[ny][nx] = 0  # Mark cell as path
                
                walls.extend(self._get_walls_around(nx, ny))

    def _get_walls_around(self, x: int, y: int) -> List[Tuple[int, int, int, int]]:
        """
        Finds all valid walls surrounding a given path cell.
        
        Returns:
            A list of tuples (wall_x, wall_y, parent_x, parent_y).
        """
        walls = []
        directions = [(0, 2), (0, -2), (2, 0), (-2, 0)]
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 < nx < self.cols - 1 and 0 < ny < self.rows - 1 and self.grid[ny][nx] == 1:
                # The wall is located exactly halfway between the current cell and neighbor
                walls.append((x + dx // 2, y + dy // 2, x, y))
        return walls

    def _generate_backtracker(self) -> None:
        """
        Generates a perfect maze using the Recursive Backtracker algorithm.
        Creates long, winding corridors using a depth-first search approach (stack).
        """
        stack = []
        start_x, start_y = 1, 1
        self.grid[start_y][start_x] = 0
        stack.append((start_x, start_y))
        
        while stack:
            cx, cy = stack[-1]  # Peek at the top of the stack
            neighbors = self._get_unvisited_neighbors(cx, cy)
            
            if neighbors:
                # Pick a random unvisited neighbor
                nx, ny, wx, wy = random.choice(neighbors)
                
                self.grid[wy][wx] = 0  # Knock down the wall
                self.grid[ny][nx] = 0  # Mark cell as path
                stack.append((nx, ny))
            else:
                # Reached a dead end, backtrack
                stack.pop()

    def _get_unvisited_neighbors(self, x: int, y: int) -> List[Tuple[int, int, int, int]]:
        """
        Finds all unvisited neighbor cells 2 steps away.
        
        Returns:
            A list of tuples (neighbor_x, neighbor_y, wall_x, wall_y).
        """
        neighbors = []
        directions = [(0, 2), (0, -2), (2, 0), (-2, 0)]
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 < nx < self.cols - 1 and 0 < ny < self.rows - 1 and self.grid[ny][nx] == 1:
                neighbors.append((nx, ny, x + dx // 2, y + dy // 2))
        return neighbors

    def solve(self, start: Tuple[int, int], end: Tuple[int, int]) -> List[Tuple[int, int]]:
        """
        Finds the shortest path from start to end using Breadth-First Search (BFS).
        
        Args:
            start: Grid coordinates of the starting point (x, y).
            end: Grid coordinates of the destination point (x, y).
            
        Returns:
            A list of (x, y) coordinates representing the path, or an empty list if no path exists.
        """
        queue = deque([start])
        # Dictionary to track the path: {current_cell: parent_cell}
        came_from = {start: None}
        
        while queue:
            current = queue.popleft()
            
            if current == end:
                break
            
            x, y = current
            # Check 4 adjacent directions (step size 1, moving through paths)
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                nx, ny = x + dx, y + dy
                
                # If neighbor is within bounds, is a path (0), and hasn't been visited
                if 0 <= nx < self.cols and 0 <= ny < self.rows and \
                   self.grid[ny][nx] == 0 and (nx, ny) not in came_from:
                    queue.append((nx, ny))
                    came_from[(nx, ny)] = current
        
        # Reconstruct path from end to start
        path = []
        curr = end
        if curr not in came_from:
            return []  # No path found
        
        while curr is not None:
            path.append(curr)
            curr = came_from[curr]
            
        return path[::-1]  # Reverse to get start-to-end order

    def _set_entry_exit(self) -> None:
        """
        Translates the config cell coordinates into grid matrix coordinates
        and stores them. Ensures the entry and exit points are open paths.
        """
        # Read from config (e.g., config coordinates 0,0)
        ex, ey = self.config.entry
        sx, sy = self.config.exit
        
        # Translate to grid coordinates (math: config_val * 2 + 1)
        self.entry_pos = (ex * 2 + 1, ey * 2 + 1)
        self.exit_pos = (sx * 2 + 1, sy * 2 + 1)
        
        # Ensure they are marked as paths just in case
        self.grid[self.entry_pos[1]][self.entry_pos[0]] = 0
        self.grid[self.exit_pos[1]][self.exit_pos[0]] = 0