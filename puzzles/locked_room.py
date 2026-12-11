"""Room 2. State = (row, col, has_key)."""
from puzzles.maze_puzzle import Maze
from puzzles.puzzle_generator import manhattan


class LockedRoom(Maze):
    """State = (row, col, has_key). The exit only counts with the key."""
    name = "Locked Room"

    def __init__(self, size, openings):
        super().__init__(size, openings)
        self.key = (size - 1, 0)
        self.start = (0, 0, False)

    def neighbors(self, state):
        has_key = state[2]
        return [(r, c, has_key or (r, c) == self.key)
                for r, c in self.open_cells(state[:2])]

    def is_goal(self, state):
        return state[:2] == self.exit and state[2]

    def heuristic(self, state):
        if state[2]:
            return manhattan(state[:2], self.exit)
        return manhattan(state[:2], self.key) + manhattan(self.key, self.exit)

    def position(self, state):
        return state[:2]
