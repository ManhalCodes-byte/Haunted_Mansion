"""Shared pieces used by all four algorithms."""
import time

NODE_LIMIT = 200000   # same safety limit for every algorithm


def rebuild_path(parent, state):
    """Follow parent links from the goal back to the start."""
    path = [state]
    while parent[state] is not None:
        state = parent[state]
        path.append(state)
    return path[::-1]


def make_result(name, path, explored, began):
    """Common result format, so the dashboard treats all algorithms alike."""
    return {"algorithm": name,
            "success": bool(path),
            "path": path,
            "moves": len(path) - 1 if path else None,
            "explored": explored,            # order of expansion
            "time_ms": (time.perf_counter() - began) * 1000}
