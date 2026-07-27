"""
Maze generator module (reusable package).

Internally, the maze is generated on a "doubled" grid: a WIDTHxHEIGHT
logical maze of cells is represented as a (2*HEIGHT+1) x (2*WIDTH+1)
fine grid, where odd/odd positions are cells and the positions between
them are walls. This is a standard technique for grid-based maze
carving (it lets a plain DFS/Prim walk treat "carving a wall" as just
flipping one array cell to 0).

This module is only responsible for building that structure and
exposing it in the *logical* (per-cell, hex-encodable) format defined
by the project subject. Display and CLI orchestration live elsewhere.
"""

import random
from collections import deque
from typing import Any, Optional

# Bit layout required by the output file format (IV.5 of the subject):
# bit 0 = North, 1 = East, 2 = South, 3 = West. A set bit means closed.
_BIT = {"N": 0, "E": 1, "S": 2, "W": 3}
_DELTA = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
_OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}

# Compact 5-wide x 7-tall pixel glyphs for "4" and "2". A '1' means
# "this maze cell must stay fully closed" (the 42 pattern requirement:
# a shape drawn by several fully-closed, isolated cells).
_GLYPH_4 = [
    "10001",
    "10001",
    "10001",
    "11111",
    "00001",
    "00001",
    "00001",
]
_GLYPH_2 = [
    "11111",
    "00001",
    "00001",
    "11111",
    "10000",
    "10000",
    "11111",
]


class Maze:
    """A generated maze, exposing both a solver and the hex output format."""

    def __init__(self, config: Any) -> None:
        """Initialize an empty (all-walled) maze from a validated config.

        Args:
            config: A MazeConfig with width, height, entry, exit,
                perfect, and optionally seed.
        """
        self.config = config
        self.rows = 2 * config.height + 1
        self.cols = 2 * config.width + 1
        self.grid = [[1 for _ in range(self.cols)] for _ in range(self.rows)]
        self.entry_pos = (0, 0)
        self.exit_pos = (0, 0)
        # Seeded RNG kept as an instance, never touching the global
        # `random` module, so reproducibility doesn't leak into (or
        # get broken by) any other code that also uses `random`.
        self._rng = random.Random(getattr(config, "seed", None))
        self.pattern_cells: set[tuple[int, int]] = set()

    # ------------------------------------------------------------------
    # Generation
    # ------------------------------------------------------------------

    def generate(self, algo: str = "backtracker") -> None:
        """Generate a full maze: pattern, tree, and (if needed) loops.

        Args:
            algo: Either "prim" or "backtracker".
        """
        self.grid = [[1 for _ in range(self.cols)] for _ in range(self.rows)]
        self.pattern_cells = self._compute_pattern_cells()
        self._reserve_pattern_cells()

        start = self._first_non_pattern_cell()
        if algo == "prim":
            self._generate_prim(start)
        else:
            self._generate_backtracker(start)

        self._set_entry_exit()

        if not self.config.perfect:
            self._add_loops()

    def _compute_pattern_cells(self) -> set[tuple[int, int]]:
        """Return the set of (x, y) logical cells that form the "42" pattern.

        The pattern is centred in the grid. If the maze is too small
        to fit it, an empty set is returned and a console message is
        printed, per the subject's explicit exception for small mazes.

        Returns:
            A set of logical (x, y) coordinates to keep fully closed.
        """
        glyph_w = len(_GLYPH_4[0]) + 1 + len(_GLYPH_2[0])
        glyph_h = len(_GLYPH_4)
        margin = 2
        if (
            self.config.width < glyph_w + margin
            or self.config.height < glyph_h + margin
        ):
            print(
                "Warning: maze is too small to fit the '42' pattern; "
                "skipping it."
            )
            return set()

        offset_x = (self.config.width // 2) - 5
        if offset_x < 1:
            offset_x = 1

        offset_y = (self.config.height - glyph_h) // 2
        if offset_y < 1:
            offset_y = 1

        cells: set[tuple[int, int]] = set()
        for row_index, row in enumerate(_GLYPH_4):
            for col_index, char in enumerate(row):
                if char == "1":
                    cells.add((offset_x + col_index, offset_y + row_index))
        gap = len(_GLYPH_4[0]) + 1
        for row_index, row in enumerate(_GLYPH_2):
            for col_index, char in enumerate(row):
                if char == "1":
                    cells.add(
                        (offset_x + gap + col_index, offset_y + row_index)
                    )

        # Never let the pattern swallow the entry/exit, the four
        # corners, or the centre cell — the subject requires the
        # corners+centre to remain open corridors (used as ghost/
        # player spawn points in Pac-Man mode), so the "42" pattern
        # must be routed around them.
        w, h = self.config.width, self.config.height
        protected = {
            tuple(self.config.entry),
            tuple(self.config.exit),
        }
        if not self.config.perfect:
            protected.update({
                (0, 0),
                (w - 1, 0),
                (0, h - 1),
                (w - 1, h - 1),
                (w // 2, h // 2),
            })
        cells -= protected
        return cells

    def _reserve_pattern_cells(self) -> None:
        """Pre-mark pattern cells as visited so carving skips them."""
        for x, y in self.pattern_cells:
            self.grid[2 * y + 1][2 * x + 1] = 0

    def _first_non_pattern_cell(self) -> tuple[int, int]:
        """Pick a fine-grid start position for the spanning-tree walk.

        Returns:
            (fine_x, fine_y) of a logical cell not in the 42 pattern.
        """
        for y in range(self.config.height):
            for x in range(self.config.width):
                if (x, y) not in self.pattern_cells:
                    return (2 * x + 1, 2 * y + 1)
        # Unreachable in practice: pattern-fit check already guarantees
        # plenty of free cells remain.
        return (1, 1)

    def _generate_prim(self, start: tuple[int, int]) -> None:
        """Generate a perfect tree using randomized Prim's algorithm."""
        start_x, start_y = start
        self.grid[start_y][start_x] = 0
        walls = self._get_walls_around(start_x, start_y)

        while walls:
            idx = self._rng.randint(0, len(walls) - 1)
            wx, wy, px, py = walls.pop(idx)
            nx = wx + (wx - px)
            ny = wy + (wy - py)
            if (
                0 < nx < self.cols - 1
                and 0 < ny < self.rows - 1
                and self.grid[ny][nx] == 1
            ):
                self.grid[wy][wx] = 0
                self.grid[ny][nx] = 0
                walls.extend(self._get_walls_around(nx, ny))

    def _get_walls_around(
        self, x: int, y: int
    ) -> list[tuple[int, int, int, int]]:
        """Find candidate walls surrounding a fine-grid path cell."""
        walls = []
        for dx, dy in ((0, 2), (0, -2), (2, 0), (-2, 0)):
            nx, ny = x + dx, y + dy
            if (
                0 < nx < self.cols - 1
                and 0 < ny < self.rows - 1
                and self.grid[ny][nx] == 1
            ):
                walls.append((x + dx // 2, y + dy // 2, x, y))
        return walls

    def _generate_backtracker(self, start: tuple[int, int]) -> None:
        """Generate a perfect tree via randomized recursive backtracker."""
        stack = [start]
        start_x, start_y = start
        self.grid[start_y][start_x] = 0

        while stack:
            cx, cy = stack[-1]
            neighbours = self._get_unvisited_neighbours(cx, cy)
            if neighbours:
                nx, ny, wx, wy = self._rng.choice(neighbours)
                self.grid[wy][wx] = 0
                self.grid[ny][nx] = 0
                stack.append((nx, ny))
            else:
                stack.pop()

    def _get_unvisited_neighbours(
        self, x: int, y: int
    ) -> list[tuple[int, int, int, int]]:
        """Find unvisited fine-grid neighbours two steps away."""
        neighbours = []
        for dx, dy in ((0, 2), (0, -2), (2, 0), (-2, 0)):
            nx, ny = x + dx, y + dy
            if (
                0 < nx < self.cols - 1
                and 0 < ny < self.rows - 1
                and self.grid[ny][nx] == 1
            ):
                neighbours.append((nx, ny, x + dx // 2, y + dy // 2))
        return neighbours

    def _set_entry_exit(self) -> None:
        """Translate config cell coordinates into fine-grid positions."""
        ex, ey = self.config.entry
        xx, xy = self.config.exit
        self.entry_pos = (2 * ex + 1, 2 * ey + 1)
        self.exit_pos = (2 * xx + 1, 2 * xy + 1)
        self.grid[self.entry_pos[1]][self.entry_pos[0]] = 0
        self.grid[self.exit_pos[1]][self.exit_pos[0]] = 0

    # ------------------------------------------------------------------
    # Logical (per-cell) wall access — the bridge to the output format
    # ------------------------------------------------------------------

    def wall_closed(self, x: int, y: int, direction: str) -> bool:
        """Check whether a logical cell's wall in a given direction is closed.

        Args:
            x: Logical column.
            y: Logical row.
            direction: One of "N", "E", "S", "W".

        Returns:
            True if that wall is closed (or is the maze border).
        """
        fx, fy = 2 * x + 1, 2 * y + 1
        dx, dy = _DELTA[direction]
        wx, wy = fx + dx, fy + dy
        if not (0 <= wx < self.cols and 0 <= wy < self.rows):
            return True
        return self.grid[wy][wx] == 1

    def _open_wall_logical(self, x: int, y: int, direction: str) -> None:
        """Open a logical wall both sides, keeping the fine grid coherent."""
        fx, fy = 2 * x + 1, 2 * y + 1
        dx, dy = _DELTA[direction]
        self.grid[fy + dy][fx + dx] = 0

    def cell_hex(self, x: int, y: int) -> str:
        """Encode one logical cell's closed walls as a hex digit (IV.5).

        Args:
            x: Logical column.
            y: Logical row.

        Returns:
            A single hex character.
        """
        value = 0
        for direction, bit in _BIT.items():
            if self.wall_closed(x, y, direction):
                value |= 1 << bit
        return format(value, "x")

    # ------------------------------------------------------------------
    # Non-perfect ("Pac-Man board") mode: add loops, reduce dead-ends
    # ------------------------------------------------------------------

    def _degree(self, x: int, y: int) -> int:
        """Count how many open walls (neighbour connections) a cell has."""
        return sum(
            1 for d in ("N", "E", "S", "W") if not self.wall_closed(x, y, d)
        )

    def _would_open_3x3(self, x: int, y: int, direction: str) -> bool:
        """Check whether opening this wall creates a forbidden 3x3 area.

        A 3x3 open area exists if there is a 3x3 block of cells where
        every internal connection between adjacent cells is open. We
        check every 3x3 window that would include the newly-opened
        pair of cells.

        Args:
            x: Logical column of the first cell.
            y: Logical row of the first cell.
            direction: Direction of the wall being tentatively opened.

        Returns:
            True if opening this wall would create a 3x3 open block.
        """
        dx, dy = _DELTA[direction]
        nx, ny = x + dx, y + dy
        self._open_wall_logical(x, y, direction)
        found = False
        for top in range(min(y, ny) - 2, min(y, ny) + 1):
            for left in range(min(x, nx) - 2, min(x, nx) + 1):
                if self._block_fully_open(left, top):
                    found = True
                    break
            if found:
                break
        # Revert: put the wall back exactly as it was.
        self.grid[(2 * y + 1) + dy][(2 * x + 1) + dx] = 1
        return found

    def _block_fully_open(self, left: int, top: int) -> bool:
        """Check whether the 3x3 block at (left, top) is fully open."""
        for yy in range(top, top + 3):
            for xx in range(left, left + 3):
                if not (
                    0 <= xx < self.config.width
                    and 0 <= yy < self.config.height
                ):
                    return False
                if (xx, yy) in self.pattern_cells:
                    return False
                if xx + 1 < left + 3 and self.wall_closed(xx, yy, "E"):
                    return False
                if yy + 1 < top + 3 and self.wall_closed(xx, yy, "S"):
                    return False
        return True

    def _add_loops(self) -> None:
        """Turn the perfect spanning tree into a playable, looped board.

        Randomly opens extra interior walls (creating loops / alternate
        routes) while forbidding any 3x3 fully-open area, then makes a
        second pass to reduce dead-ends, especially at the four corners
        and the centre cell.
        """
        candidates = []
        for y in range(self.config.height):
            for x in range(self.config.width):
                if (x, y) in self.pattern_cells:
                    continue
                for direction in ("E", "S"):
                    dx, dy = _DELTA[direction]
                    nx, ny = x + dx, y + dy
                    if not (
                        0 <= nx < self.config.width
                        and 0 <= ny < self.config.height
                    ):
                        continue
                    if (nx, ny) in self.pattern_cells:
                        continue
                    if self.wall_closed(x, y, direction):
                        candidates.append((x, y, direction))
        self._rng.shuffle(candidates)

        target_extra_walls = max(
            2, (self.config.width * self.config.height) // 8
        )
        opened = 0
        for x, y, direction in candidates:
            if opened >= target_extra_walls:
                break
            if not self._would_open_3x3(x, y, direction):
                self._open_wall_logical(x, y, direction)
                opened += 1

        self._reduce_dead_ends()
        self._ensure_key_cells_open()

    def _reduce_dead_ends(self, max_tolerated: int = 2) -> None:
        """Open extra walls on dead-ends until few remain, if possible."""
        for _pass in range(3):
            dead_ends = [
                (x, y)
                for y in range(self.config.height)
                for x in range(self.config.width)
                if (x, y) not in self.pattern_cells and self._degree(x, y) == 1
            ]
            if len(dead_ends) <= max_tolerated:
                break
            for x, y in dead_ends:
                opened_here = False
                for direction in ("N", "E", "S", "W"):
                    dx, dy = _DELTA[direction]
                    nx, ny = x + dx, y + dy
                    if not (
                        0 <= nx < self.config.width
                        and 0 <= ny < self.config.height
                    ):
                        continue
                    if (nx, ny) in self.pattern_cells:
                        continue
                    if not self.wall_closed(x, y, direction):
                        continue
                    if not self._would_open_3x3(x, y, direction):
                        self._open_wall_logical(x, y, direction)
                        opened_here = True
                        break
                if not opened_here:
                    continue

    def _ensure_key_cells_open(self) -> None:
        """Bump the four corners and centre cell to degree >= 2."""
        w, h = self.config.width, self.config.height
        key_cells = [
            (0, 0),
            (w - 1, 0),
            (0, h - 1),
            (w - 1, h - 1),
            (w // 2, h // 2),
        ]
        for x, y in key_cells:
            if (x, y) in self.pattern_cells or self._degree(x, y) >= 2:
                continue
            for direction in ("N", "E", "S", "W"):
                dx, dy = _DELTA[direction]
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h):
                    continue
                if (nx, ny) in self.pattern_cells:
                    continue
                if self.wall_closed(
                    x, y, direction
                ) and not self._would_open_3x3(x, y, direction):
                    self._open_wall_logical(x, y, direction)
                    break

    # ------------------------------------------------------------------
    # Solving (on the logical cell graph, not the fine grid)
    # ------------------------------------------------------------------

    def solve(self) -> list[str]:
        """Compute shortest path from entry to exit as directions.

        Returns:
            A list of single-character directions ("N"/"E"/"S"/"W"),
            one per logical cell-to-cell move. Empty if unreachable.
        """
        start = tuple(self.config.entry)
        goal = tuple(self.config.exit)
        queue: deque[tuple[int, int]] = deque([start])
        came_from: dict[tuple[int, int], Optional[tuple[int, int, str]]] = {
            start: None
        }

        while queue:
            cx, cy = queue.popleft()
            if (cx, cy) == goal:
                break
            for direction in ("N", "E", "S", "W"):
                if self.wall_closed(cx, cy, direction):
                    continue
                dx, dy = _DELTA[direction]
                nxt = (cx + dx, cy + dy)
                if nxt not in came_from:
                    came_from[nxt] = (cx, cy, direction)
                    queue.append(nxt)

        if goal not in came_from:
            return []

        directions: list[str] = []
        node: tuple[int, int] = goal
        while node != start:
            prev = came_from[node]
            if prev is None:
                break
            px, py, direction = prev
            directions.append(direction)
            node = (px, py)
        directions.reverse()
        return directions

    # ------------------------------------------------------------------
    # Output
    # ------------------------------------------------------------------

    def save_output(self) -> None:
        """Write the maze to the output file (subject format IV.5)."""
        path = self.solve()
        with open(self.config.output_file, "w", encoding="utf-8") as handle:
            for y in range(self.config.height):
                row = "".join(
                    self.cell_hex(x, y) for x in range(self.config.width)
                )
                handle.write(row + "\n")
            handle.write("\n")
            handle.write(f"{self.config.entry[0]},{self.config.entry[1]}\n")
            handle.write(f"{self.config.exit[0]},{self.config.exit[1]}\n")
            handle.write("".join(path) + "\n")
