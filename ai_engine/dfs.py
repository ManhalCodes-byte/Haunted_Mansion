"""Depth-First Search: a STACK, so one branch is followed as deep as possible.
It finds a path, but usually not the shortest one."""
import time

from ai_engine.search_problem import NODE_LIMIT, make_result, rebuild_path


def dfs(puzzle, start, limit=NODE_LIMIT):
    began = time.perf_counter()
    stack = [start]
    parent = {start: None}
    visited = set()
    explored = []
    while stack and len(explored) < limit:
        state = stack.pop()                # newest first (LIFO)
        if state in visited:
            continue
        visited.add(state)
        explored.append(state)
        if puzzle.is_goal(state):
            return make_result("DFS", rebuild_path(parent, state), explored, began)
        for nxt in puzzle.neighbors(state):
            if nxt not in visited:
                parent[nxt] = state
                stack.append(nxt)
    return make_result("DFS", [], explored, began)
