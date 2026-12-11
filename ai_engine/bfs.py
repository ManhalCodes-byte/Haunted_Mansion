"""Breadth-First Search: a QUEUE, so states are explored level by level.
Finds the shortest path because every move costs 1."""
import time
from collections import deque

from ai_engine.search_problem import NODE_LIMIT, make_result, rebuild_path


def bfs(puzzle, start, limit=NODE_LIMIT):
    began = time.perf_counter()
    queue = deque([start])
    parent = {start: None}                 # also marks discovered states
    explored = []
    while queue and len(explored) < limit:
        state = queue.popleft()            # oldest first (FIFO)
        explored.append(state)
        if puzzle.is_goal(state):
            return make_result("BFS", rebuild_path(parent, state), explored, began)
        for nxt in puzzle.neighbors(state):
            if nxt not in parent:
                parent[nxt] = state
                queue.append(nxt)
    return make_result("BFS", [], explored, began)
