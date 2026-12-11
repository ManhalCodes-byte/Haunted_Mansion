"""Room 3. The 8-puzzle."""
import random

from puzzles.puzzle_generator import DIRECTIONS, manhattan


class SlidingTiles:
    """State = tuple of 9 numbers, 0 is the blank. Moves slide the blank."""
    name = "Forgotten Tiles"
    GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)

    def __init__(self, scramble):
        # Scrambling with legal moves guarantees the puzzle is solvable.
        state, previous = self.GOAL, None
        for _ in range(scramble):
            nxt = random.choice([s for s in self.neighbors(state) if s != previous])
            previous, state = state, nxt
        self.start = state

    def neighbors(self, state):
        blank = state.index(0)
        r, c = divmod(blank, 3)
        result = []
        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < 3 and 0 <= nc < 3:
                tiles = list(state)
                other = nr * 3 + nc
                tiles[blank], tiles[other] = tiles[other], tiles[blank]
                result.append(tuple(tiles))
        return result

    def is_goal(self, state):
        return state == self.GOAL

    def heuristic(self, state):
        """Sum of each tile's Manhattan distance from its goal square."""
        return sum(manhattan(divmod(i, 3), divmod(tile - 1, 3))
                   for i, tile in enumerate(state) if tile)

    def move(self, state, direction):
        """An arrow key slides a tile that way, so the blank goes opposite."""
        r, c = divmod(state.index(0), 3)
        nr, nc = r - direction[0], c - direction[1]
        if not (0 <= nr < 3 and 0 <= nc < 3):
            return None
        tiles = list(state)
        tiles[r * 3 + c], tiles[nr * 3 + nc] = tiles[nr * 3 + nc], 0
        return tuple(tiles)
