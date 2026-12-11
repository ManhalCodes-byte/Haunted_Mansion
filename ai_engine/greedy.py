"""Greedy Best-First Search: PRIORITY QUEUE ordered by h only
(the estimated distance to the goal). Fast, but not always shortest."""
import heapq
import time

from ai_engine.search_problem import NODE_LIMIT, make_result, rebuild_path


def greedy(puzzle, start, limit=NODE_LIMIT):
    began = time.perf_counter()
    count = 0                              # tie-breaker inside the heap
    heap = [(puzzle.heuristic(start), count, start)]
    parent = {start: None}
    explored = []
    while heap and len(explored) < limit:
        state = heapq.heappop(heap)[2]     # looks closest to the goal
        explored.append(state)
        if puzzle.is_goal(state):
            return make_result("Greedy", rebuild_path(parent, state), explored, began)
        for nxt in puzzle.neighbors(state):
            if nxt not in parent:
                parent[nxt] = state
                count += 1
                heapq.heappush(heap, (puzzle.heuristic(nxt), count, nxt))
    return make_result("Greedy", [], explored, began)
