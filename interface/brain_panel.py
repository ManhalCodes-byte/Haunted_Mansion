"""AI Brain Panel: shows what the algorithm is doing while you watch it."""
from interface.ui_components import CYAN, GOLD, GREEN, GREY, TEXT, panel, text

BRAINS = {
    "BFS": ("Queue (first in, first out)", "Take the oldest state."),
    "DFS": ("Stack (last in, first out)", "Take the newest state."),
    "Greedy": ("Priority queue on h", "Take the smallest estimate h."),
    "A*": ("Priority queue on g + h", "Take the smallest cost + estimate."),
}


def draw(screen, room, result, shown, paused, fast):
    x = 630
    panel(screen, (x, 70, 440, 580), CYAN)
    name = result["algorithm"]
    text(screen, "AI BRAIN PANEL", (x + 24, 90), 18, GREY, True)
    text(screen, name, (x + 24, 116), 36, GOLD, True)
    structure, rule = BRAINS[name]
    text(screen, structure, (x + 24, 170), 19, CYAN)
    text(screen, rule, (x + 24, 200), 18)
    total = len(result["explored"])
    count = min(shown, total)
    current = result["explored"][max(0, count - 1)]
    where = current if not room.is_grid else room.puzzle.position(current)
    rows = [("States expanded", f"{count} / {total}"),
            ("Current state", "".join(map(str, current)) if not room.is_grid else str(where)),
            ("h (estimate left)", room.puzzle.heuristic(current)),
            ("Used by this search", "yes" if name in ("Greedy", "A*") else "no (shown only)")]
    if room.number == 1:
        rows.append(("Has key", "yes" if current[2] else "no"))
    if room.number == 3:
        rows.append(("Runes collected", f"{bin(current[2]).count('1')} / 3"))
    done = shown >= total
    rows.append(("Path length", result["moves"] if done and result["success"] else "searching..."))
    for i, (label, value) in enumerate(rows):
        text(screen, label, (x + 24, 250 + i * 34), 18, GREY)
        text(screen, value, (x + 230, 250 + i * 34), 18, TEXT, True)
    state = "paused" if paused else "fast" if fast else "playing"
    status = ("Walking the path" if done and result["success"]
              else "Search limit reached" if done else "Exploring")
    text(screen, f"{status} ({state})", (x + 24, 470), 19, GREEN, True)
    text(screen, "Space: pause    F: fast forward", (x + 24, 600), 16, GREY)
