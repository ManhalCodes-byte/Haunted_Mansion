"""The hunting ghost. Its brain changes with the difficulty."""
import random

from ai_engine.search_runner import search
from puzzles.puzzle_generator import manhattan


class Chase:
    """The ghost's own search problem: reach the player's cell."""

    def __init__(self, maze, target):
        self.maze, self.target = maze, target

    def neighbors(self, state):
        return list(self.maze.open_cells(state))

    def is_goal(self, state):
        return state == self.target

    def heuristic(self, state):
        return manhattan(state, self.target)


def next_step(maze, ghost, player, brain):
    """Random on Easy, Greedy on Medium, A* on Hard."""
    if brain == "Random":
        return random.choice(list(maze.open_cells(ghost)))
    path = search(Chase(maze, player), ghost, brain)["path"]
    return path[1] if len(path) > 1 else ghost
