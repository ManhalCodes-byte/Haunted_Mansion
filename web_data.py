"""Builds the data for the browser game.
Python generates every puzzle and runs BFS, DFS, Greedy and A* on it.
The page (web_game.html) plays the game using that data."""
import random

from ai_engine.search_runner import ALGORITHMS, compare
from core.level_manager import ROOM_NAMES, Room
from data.difficulty_settings import SETTINGS

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]          # up, down, left, right
THEMES = {"Easy": ["#241632", "#7e3c6c", "#b05f8f", "#3b4072", "#434a7e"],
          "Medium": ["#0c1230", "#3650a0", "#5a7fd6", "#1c2a58", "#223166"],
          "Hard": ["#1c0812", "#a24454", "#d9777f", "#5c1a2b", "#68202f"]}
GOALS = ["Reach the glowing door.", "Take the key, then reach the door.",
         "Order 1-8, blank bottom right.", "Collect 3 runes, then reach the door."]


def mask_of(state):
    return int(state[2]) if len(state) > 2 else 0


def sample(path, limit=120):
    """Very long paths (DFS on the tiles) are thinned out for the animation."""
    if len(path) <= limit:
        return path
    step = len(path) / limit
    picked = [path[int(i * step)] for i in range(limit)]
    return picked + [path[-1]]


def stats(result):
    return {"algorithm": result["algorithm"], "success": result["success"],
            "moves": result["moves"], "explored": len(result["explored"]),
            "time_ms": round(result["time_ms"], 3)}


def grid_room(room):
    p = room.puzzle
    index, order = {p.start: 0}, [p.start]
    for state in order:                                  # every reachable state
        for nxt in p.neighbors(state):
            if nxt not in index:
                index[nxt] = len(order)
                order.append(nxt)
    reverse = [[] for _ in order]
    for state in order:
        for nxt in p.neighbors(state):
            reverse[index[nxt]].append(index[state])
    dist = [-1] * len(order)                             # exact moves to the goal
    queue = [i for i, s in enumerate(order) if p.is_goal(s)]
    for i in queue:
        dist[i] = 0
    for i in queue:
        for j in reverse[i]:
            if dist[j] < 0:
                dist[j] = dist[i] + 1
                queue.append(j)
    trans = []
    for state in order:
        row = []
        for d in DIRS:
            nxt = p.move(state, d)
            row.append(index[nxt] if nxt is not None else -1)
        trans.append(row)
    results = []
    for r in compare(p, p.start, 2):
        results.append({**stats(r),
                        "path": [index[s] for s in sample(r["path"], 150)],
                        "order": [index[s] for s in r["explored"][:6000]]})
    return {"type": "grid", "size": p.size, "grid": p.grid, "exit": list(p.exit),
            "key": list(p.key) if room.number == 1 else None,
            "runes": [list(x) for x in p.runes] if room.number == 3 else [],
            "states": [[*p.position(s), mask_of(s)] for s in order],
            "trans": trans, "dist": dist, "start": 0,
            "goal": [bool(p.is_goal(s)) for s in order],
            "ghost": list(room.ghost), "results": results}


def tiles_room(room):
    p = room.puzzle
    results = [{**stats(r), "path": [list(s) for s in sample(r["path"])]}
               for r in compare(p, p.start, 1)]
    return {"type": "tiles", "start": list(p.start), "results": results}


def build_level(level, seed):
    random.seed(seed)
    cfg = SETTINGS[level]
    rooms = []
    for number in range(4):
        room = Room(level, number)
        data = tiles_room(room) if number == 2 else grid_room(room)
        data.update(name=ROOM_NAMES[number], goal_text=GOALS[number], budget=room.budget)
        rooms.append(data)
    return {"level": level, "theme": THEMES[level], "algorithms": ALGORITHMS,
            "cfg": {k: cfg[k] for k in ("lives", "hints", "seconds", "ghost",
                                        "ghost_every", "idle")},
            "rooms": rooms}
