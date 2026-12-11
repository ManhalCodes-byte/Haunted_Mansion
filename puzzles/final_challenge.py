"""Room 4, the Ancient Seal: collect three runes, then reach the exit.
State = (row, col, runes) where `runes` is a 3-bit number: 7 = all collected."""
from puzzles.maze_puzzle import Maze
from puzzles.puzzle_generator import manhattan

ALL_RUNES = 0b111


class AncientSeal(Maze):
    name = "The Ancient Seal"

    def __init__(self, size, openings):
        super().__init__(size, openings)
        middle = size // 2
        self.runes = [(size - 1, 0), (0, size - 1), (middle, middle)]
        self.start = (0, 0, 0)

    def collect(self, cell, mask):
        if cell in self.runes:
            mask |= 1 << self.runes.index(cell)
        return mask

    def neighbors(self, state):
        return [(r, c, self.collect((r, c), state[2]))
                for r, c in self.open_cells(state[:2])]

    def is_goal(self, state):
        return state[:2] == self.exit and state[2] == ALL_RUNES

    def heuristic(self, state):
        """The most expensive remaining rune-then-exit trip (never overestimates)."""
        pos = state[:2]
        trips = [manhattan(pos, rune) + manhattan(rune, self.exit)
                 for i, rune in enumerate(self.runes) if not state[2] & (1 << i)]
        return max(trips, default=manhattan(pos, self.exit))

    def position(self, state):
        return state[:2]
