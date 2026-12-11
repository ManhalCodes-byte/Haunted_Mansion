"""Runs the algorithms on identical puzzle states."""
from ai_engine.astar import astar
from ai_engine.bfs import bfs
from ai_engine.dfs import dfs
from ai_engine.greedy import greedy

SOLVERS = {"BFS": bfs, "DFS": dfs, "Greedy": greedy, "A*": astar}
ALGORITHMS = list(SOLVERS)


def search(puzzle, start, name):
    return SOLVERS[name](puzzle, start)


def compare(puzzle, start, repeats=3):
    """All four from the same state. Time is averaged over `repeats` runs."""
    results = []
    for name in ALGORITHMS:
        runs = [search(puzzle, start, name) for _ in range(repeats)]
        result = runs[0]
        result["time_ms"] = sum(r["time_ms"] for r in runs) / repeats
        results.append(result)
    return results
