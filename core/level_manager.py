"""Game rules: rooms, move budget, lives, time and progressive hints."""
import math

from ai_engine.search_runner import search
from data.difficulty_settings import SETTINGS
from mansion import ghost as ghost_ai
from puzzles.final_challenge import AncientSeal
from puzzles.locked_room import LockedRoom
from puzzles.maze_puzzle import Maze
from puzzles.sliding_tiles import SlidingTiles

ROOM_NAMES = ["Maze Chamber", "Locked Room", "Forgotten Tiles", "The Ancient Seal"]
WORDS = {(-1, 0): "up", (1, 0): "down", (0, -1): "left", (0, 1): "right"}


def build_puzzle(number, cfg):
    if number == 2:
        return SlidingTiles(cfg["scramble"])
    kind = [Maze, LockedRoom, None, AncientSeal][number]
    return kind(cfg["size"], cfg["openings"])


class Room:
    def __init__(self, level, number):
        self.level, self.number = level, number
        self.cfg = SETTINGS[level]
        self.puzzle = build_puzzle(number, self.cfg)
        optimal = search(self.puzzle, self.puzzle.start, "BFS")["moves"]
        self.budget = math.ceil(optimal * self.cfg["budget"]) + 2
        self.lives = self.cfg["lives"]
        self.hints = self.cfg["hints"]
        self.hint_stage = 0
        self.tried = set()                # algorithms used to solve this puzzle
        self.cleared = False              # stays True once solved, so Continue stays
        self.message = "Find your way out..."
        self.reset()

    @property
    def is_grid(self):
        return self.number != 2

    @property
    def solved(self):
        return self.puzzle.is_goal(self.state)

    def reset(self):
        """Restart the same puzzle. Lives and hints are kept."""
        self.state = self.puzzle.start
        self.moves = 0
        self.time_left = self.cfg["seconds"]
        self.hint_path = []
        self.auto_path = []              # moves still to be played by the AI
        self.auto_stride, self.auto_name = 1, ""
        self.idle_time = 0.0
        size = getattr(self.puzzle, "size", 0)
        if not self.is_grid:
            self.ghost = None
        elif self.number == 3:
            self.ghost = (size - 1, size // 2)
        else:
            self.ghost = (0, size - 1)

    def lose_life(self, reason):
        self.lives -= 1
        self.reset()
        self.message = f"{reason} Lives left: {self.lives}"

    def player_move(self, direction):
        if self.solved or self.lives <= 0 or self.auto_path:
            return
        nxt = self.puzzle.move(self.state, direction)
        if nxt is None:
            return
        self.state = nxt
        self.moves += 1
        self.idle_time = 0.0
        self.hint_path = []
        if self.solved:
            self.cleared = True
            self.message = "The door creaks open!"
            return
        if self.ghost:
            if self.caught():
                return self.lose_life("The ghost caught you!")
            if self.moves % self.cfg["ghost_every"] == 0:
                self.move_ghost()
                if self.caught():
                    return self.lose_life("The ghost caught you!")
        if self.moves >= self.budget:
            self.lose_life("Out of moves!")

    def move_ghost(self):
        self.ghost = ghost_ai.next_step(
            self.puzzle, self.ghost,
            self.puzzle.position(self.state), self.cfg["ghost"])

    def caught(self):
        return self.ghost == self.puzzle.position(self.state)

    def tick(self, dt):
        if self.solved or self.auto_path:
            return
        if self.ghost and self.moves:        # the ghost waits for your first move
            self.idle_time += dt
            if self.idle_time >= self.cfg["idle"]:
                self.idle_time = 0.0
                self.move_ghost()
                if self.caught():
                    return self.lose_life("The ghost caught you!")
        if self.time_left is None:
            return
        self.time_left -= dt
        if self.time_left <= 0:
            self.lose_life("Time is up!")

    def start_ai_solve(self, algorithm="A*"):
        """The chosen algorithm solves from the CURRENT state.
        The ghost, clock and move limit pause."""
        if self.auto_path:
            return False
        if self.solved:
            self.reset()                  # replay the same puzzle
        result = search(self.puzzle, self.state, algorithm)
        if len(result["path"]) < 2:
            self.message = f"{algorithm} found no path within its search limit."
            return False
        self.auto_path = result["path"][1:]
        # very long paths (DFS on tiles) are played several moves per frame
        self.auto_stride = max(1, len(self.auto_path) // 150)
        self.auto_name = algorithm
        self.hint_path, self.ghost = [], None
        self.message = (f"{algorithm}: {len(self.auto_path)} moves, "
                        f"{len(result['explored'])} states explored.")
        return True

    def ai_step(self):
        """Play the next move (or batch of moves) of the AI solution."""
        if not self.auto_path:
            return
        count = min(self.auto_stride, len(self.auto_path))
        self.state = self.auto_path[count - 1]
        del self.auto_path[:count]
        self.moves += count
        if self.solved:
            self.tried.add(self.auto_name)
            self.cleared = True
            self.message = (f"Solved by {self.auto_name} in {self.moves} total moves. "
                            f"Tried {len(self.tried)} of 4.")

    def direction_word(self, a, b):
        if not self.is_grid:                       # which way the tile slides
            i, j = a.index(0), b.index(0)
            step = (i // 3 - j // 3, i % 3 - j % 3)
            return f"slide tile {a[j]} {WORDS[step]}"
        p, q = self.puzzle.position(a), self.puzzle.position(b)
        return f"go {WORDS[(q[0] - p[0], q[1] - p[1])]}"

    def hint(self, algorithm="A*"):
        """Progressive hints from the CURRENT state, using the chosen algorithm.
        1st: a direction. 2nd: marks the next move. 3rd: shows five moves."""
        if self.hints == 0:
            self.message = "I have no hints left for you."
            return
        path = search(self.puzzle, self.state, algorithm)["path"]
        if len(path) < 2:
            return
        self.hints -= 1
        self.hint_stage = min(3, self.hint_stage + 1)
        word = self.direction_word(path[0], path[1])
        self.hint_path = [] if self.hint_stage == 1 else path[1: 2 if self.hint_stage == 2 else 6]
        self.message = f"{algorithm} says: {word}. ({len(path) - 1} moves)"
