"""A* Search: PRIORITY QUEUE ordered by f = g + h.
g = moves made so far, h = estimate of moves left.
With a heuristic that never overestimates (and is consistent), the path is shortest."""
import heapq
import time

from ai_engine.search_problem import NODE_LIMIT, make_result, rebuild_path


def astar(puzzle, start, limit=NODE_LIMIT):
    began = time.perf_counter()
    count = 0
    heap = [(puzzle.heuristic(start), count, start)]
    parent = {start: None}
    g = {start: 0}
    closed = set()
    explored = []
    while heap and len(explored) < limit:
        state = heapq.heappop(heap)[2]     # smallest g + h
        if state in closed:
            continue
        closed.add(state)
        explored.append(state)
        if puzzle.is_goal(state):
            return make_result("A*", rebuild_path(parent, state), explored, began)
        for nxt in puzzle.neighbors(state):
            cost = g[state] + 1
            if nxt not in closed and cost < g.get(nxt, float("inf")):
                g[nxt] = cost              # found a cheaper route
                parent[nxt] = state
                count += 1
                heapq.heappush(heap, (cost + puzzle.heuristic(nxt), count, nxt))
    return make_result("A*", [], explored, began)
