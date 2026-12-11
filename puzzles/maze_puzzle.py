"""Room 1. State = (row, col)."""
from puzzles.puzzle_generator import DIRECTIONS, make_grid, manhattan


class Maze:
    """State = (row, col)."""
    name = "Maze Chamber"

    def __init__(self, size, openings):
        self.size = size
        self.grid = make_grid(size, openings)
        self.start = (0, 0)
        self.exit = (size - 1, size - 1)

    def open_cells(self, pos):
        for dr, dc in DIRECTIONS:
            r, c = pos[0] + dr, pos[1] + dc
            if 0 <= r < self.size and 0 <= c < self.size and not self.grid[r][c]:
                yield (r, c)

    def neighbors(self, state):
        return list(self.open_cells(state))

    def is_goal(self, state):
        return state == self.exit

    def heuristic(self, state):
        return manhattan(state, self.exit)

    def position(self, state):
        return state

    def move(self, state, direction):
        """State after a key press, or None if a wall blocks the way."""
        target = (state[0] + direction[0], state[1] + direction[1])
        for nxt in self.neighbors(state):
            if self.position(nxt) == target:
                return nxt
        return None
